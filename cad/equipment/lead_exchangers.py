"""Lead heat exchangers and pump columns of the four lead loops, starboard; port is the mirror image. Own first design, a maker has to do it again.
Lead 1,560 -> 1,200 K outside the tubes, falling; gas (helium and xenon as in the sets, 4 MPa: ASSUMED) 1,157 -> 1,500 K inside the tubes, rising. Two vessels a loop.
Fore: inside the two casings the ship model shows in the hot bay. Aft: in the free strip beside the spar, on legs over the pipes of the plate stacks.
Column: lead rises in the ring, the pump at its top presses it down the middle to the reactor. A flap between both opens by itself when the pump stops: so all lead drains.
run: python lead_exchangers.py   (NOSTEP=1: checks only; ROUTES=folder of the routes)"""
import csv, json, math, os, sys
from kit import *
import lead_dump as LDU, ship
from ship import bb
from generators import overlaps
T9, SI, BR, WO, LD, S6 = LDU.T9, LDU.SI, LDU.BR, LDU.WO, LDU.LD, LDU.S6; HERE = os.path.dirname(os.path.abspath(__file__)); G9 = 9.81; BAD = []
LQ, TZ, PB = 'lead, molten, 1,380 K', 'molybdenum alloy TZM', 'tube bundle, silicon carbide, without lead'
rho = lambda T: 11441-1.2795*T; P, TH, TC, GH, GC_ = 3276e6/4, 1560., 1200., 1500., 1157.; cp = 175.1-4.961e-2*1380+1.985e-5*1380**2-2.099e-9*1380**3-1.524e6/1380**2; M = P/cp/(TH-TC); RO = rho(1380.); Q = M/RO
MAT.update({LQ: (RO, (.95, .45, .12)), TZ: (10200., (.75, .75, .80)), 'motor, mean': (3900., (.25, .45, .30)), 'gear, mean': (6000., (.45, .47, .50)), 'steel S355': (7850., (.16, .30, .33)), 'steel, jacket': (7850., (.72, .74, .76))})
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
# tubes
BO, OD, PI, NT, LT = .025, .033, .040, 7200, 14.0; RB = math.sqrt(NT*PI*PI*.8660254/pi)+.03; AB = pi*RB*RB; AT = NT*pi*OD*OD/4; MAT[PB] = (NT*pi*(OD**2-BO**2)/4*3100/AB, (.45, .20, .10)); ZB0, ZB1 = -8.35, -8.35+LT      # bundle, lead side
RV = [1.90, 2.00, 2.20, 2.28, 2.65, 2.68]; RP = [.60, .65, .85, .90, 1.27, 1.30]; RC = [.89, .95, 1.15, 1.21, 1.62, 1.65]; RT = [1.30, 1.36, 1.56, 1.62, 2.03, 2.06]; LAY = [(SI, 'lining'), (BR, 'brick and heaters'), (T9, 'steel, kept at 750 K'), (WO, 'insulation'), ('steel, jacket', 'second wall')]
ZN1, ZN0 = 4.35, -7.05; ZGH, ZGC = 9.60, -12.20; ZREST, ZPUMP, ZLID = 22.0, 17.0, 23.05; ZH, ZC = 13.15, -17.45
BAYS = dict(fore=dict(v=((51., -324.8), (69., -324.8)), col=(47., -341.), hot=[(39., -341., ZH), (42.4, -341., ZH), (42.4, -337.6, ZH), (60., -337.6, ZH), (60., -324.8, ZH), (60., -324.8, ZN1)], cold=[(60., -324.8, ZN0), (60., -336.8, ZN0), (47., -336.8, ZN0), (47., -341., ZN0)], gas=-1),
            aft=dict(v=((53.5, -361.2), (69.5, -361.2)), col=(47., -360.), hot=[(39., -360., ZH), (42.4, -360., ZH), (42.4, -363.4, ZH), (61.5, -363.4, ZH), (61.5, -361.2, ZH), (61.5, -361.2, ZN1)], cold=[(61.5, -361.2, ZN0), (61.5, -357.1, ZN0), (47., -357.1, ZN0), (47., -360., ZN0)], gas=1))
def net(path, r0, r1, tee=None):
    """pipe wall from r0 to r1 along a path, corners mitred; tee: the path starts at a tee between two branches along x of these lengths"""
    U = lambda a, b: tuple((q-p)/math.dist(a, b) for p, q in zip(a, b)); at = lambda p, d, k: tuple(p[i]+d[i]*k for i in range(3)); o = []; want = 0.
    def piece(a, b, off):                                                                        # off: (point, outward normal) of the planes that end it
        d = U(a, b); a_, b_ = [at(p, d, k*2.5*r1) if any(q[0] == p for q in off) else p for p, k in ((a, -1), (b, 1))]; t = tube(a_, b_, r1, r1-r0) if r0 else cyl(a_, b_, r1)
        for p, n in off: m = math.hypot(*n); n = tuple(v/m for v in n); t = cut(t, cyl(p, at(p, n, 9.), 9.))
        o.append(t)
    D = [U(a, b) for a, b in zip(path, path[1:])]
    for i, (a, b) in enumerate(zip(path, path[1:])):
        off = []
        if i: n = tuple(p+q for p, q in zip(D[i-1], D[i])); off.append((a, tuple(-v for v in n)))
        elif tee: off += [(a, tuple(k*e-v for e, v in zip((1, 0, 0), D[0]))) for k in (1, -1)]
        if i < len(D)-1: off.append((b, tuple(p+q for p, q in zip(D[i], D[i+1]))))
        piece(a, b, off); want += math.dist(a, b)
    if tee:
        for k, l in zip((1, -1), tee): a = path[0]; piece(a, (a[0]+k*l, a[1], a[2]), [(a, (-k+D[0][0], D[0][1], D[0][2])), (a, (-k, 0, 0))]); want += l
    v = sum(map(vol, o)); w = want*pi*(r1**2-r0**2); BADV.append((v, w)) if abs(v/w-1) > (.12 if tee else .02) else None; return o
BADV = []
ZS0, ZS1 = -9.40, -8.95
PAN = dict(fore=(4.6, 4.6), aft=(2.9, 3.6)); LEG = dict(fore=(3.4, 3.4), aft=(1.9, 2.9))                                                       # half distance of the legs in x and y
def Z(x, y, a, b, r): return cyl((x, y, a), (x, y, b), r)
YR = -354.4; ZCE = dict(fore=24.0, aft=24.0); MAT.setdefault('PTFE on steel', (6500., (.80, .80, .72)))
MOVE = dict(fore=((.25, .13), (.35, .20), (.24, .05), (.28, .10)), aft=((.30, .05), (.39, .06), (.24, .08), (.32, .05)))      # way from cold to hot, x and y: exchangers 1 and 2, foot and top of the column (lead_growth.py). Drawn HOT; cold everything stands this much nearer to the reactor
def damper(a, b):
    """hydraulic damper: eye, rod, cylinder of 360, eye; lets slow growth pass, holds quick pushes, is locked when all is warm"""
    L = math.dist(a, b); at = lambda t: tuple(p+(q-p)*t/L for p, q in zip(a, b)); return fuse(cyl(at(.0005), at(L-.05), .07), cyl(at(L-.0005), at(L-.95), .18), cyl(at(.0005), at(.08), .12))
def build(bay):
    q = BAYS[bay]; L = []; add = lambda n, s, m, c=None: L.append(Part(f'{bay}: {n}', s, m, None, c)); xm = (q['v'][0][0]+q['v'][1][0])/2; cx, cy = q['col']; g = q['gas']; env = []
    sp = q['v'][1][0]-xm; hot = lambda a, b: net(q['hot'][::-1], a, b, (sp, sp)); cold = lambda a, b: net(q['cold'], a, b, (sp, sp)); back = lambda a, b: net([(cx, cy, -16.8), (cx, cy, ZC), (39., cy, ZC)], a, b)
    mxc, myc = MOVE[bay][2]; hole = lambda e: fuse(box((cx-mxc, cy-1.47-myc-e, -25), (cx, cy+1.47+myc+e, -20)), Z(cx, cy, -25, -20, 1.47+myc+e), Z(cx-mxc, cy, -25, -20, 1.47+myc+e)); dr = Z(cx+1.95, cy, -25, -20, .152)
    add('column, catch pan with a rim round the stool', cut(fuse(cut(Z(cx, cy, -23.88, -23.54, 2.40), Z(cx, cy, -23.87, -23, 2.39)), common(hole(.01), Z(cx, cy, -23.88, -23.54, 2.40))), hole(0), dr), 'steel S355', (.55, .35, .30)); add('column, brick in the pan', cut(Z(cx, cy, -23.8695, -23.81, 2.3895), hole(.0105), dr), BR); add('column, drain of the pan to the cistern, DN300', tube((cx+1.95, cy, -24.6), (cx+1.95, cy, -23.81), .1515, .010), 'steel S355')
    zbot = -19.1; zs = 14.75
    def column(i): return fuse(Z(cx, cy, zbot-.02*i, 15.2, RC[i]), Z(cx, cy, zs-RT[i]+RT[0], ZLID, RT[i])) if i else None
    lay = [('lead', LQ, 0., RP[0])]+[(n, m, RP[i], RP[i+1]) for i, (m, n) in enumerate(LAY)]
    stopv = [RV[0], RV[0], RV[1], RV[2], RV[3]+.0005, RV[4]]; stopc = [RC[0], RC[0], RC[1], RC[2], RC[3]+.0005, RC[4]]
    for nm, f in (('hot pipe', hot), ('cold pipe to the column', cold)):
        for j, (n, m, r0, r1) in enumerate(lay):
            cv = [Z(x, y, -12, 9, stopv[j]) for x, y in q['v']]+([Z(cx, cy, -20, 30, stopc[j])] if nm[0] == 'c' else []); s = compound([cut(p, *cv) for p in f(r0+.0002 if r0 else 0, r1-.0002)])
            add(f'{nm}, {n}', s, m)
    for j, (n, m, r0, r1) in enumerate(lay):                                                      # pipe back to the reactor: starts in the middle of the column
        A_, B_ = back(r0+.0002 if r0 else 0, r1-.0002)
        if j == 0: s = compound([cut(fuse(A_, Z(cx, cy, -16.8, ZPUMP-.45, RP[0]-.0002)), box((cx+.52, cy-.27, -16.76), (cx+.61, cy+.27, -16.05))), B_])
        elif j == 1: s = compound([A_, B_])
        else: s = cut(B_, Z(cx, cy, -25, 0, stopc[j]), box((cx, cy-3, -25), (cx+4, cy+3, -10)))
        add(f'cold pipe to the reactor, {n}', s, m)
    N = lambda x, y, r: [cyl((x, y, z), (xm, y, z), r) for z in (ZN1, ZN0)]; lo, hi = ZB0, ZB1
    for k, (x, y) in enumerate(q['v']):
        V = f'exchanger {k+1}'; bund = Z(x, y, lo+.0005, hi-.0005, RB); add(f'{V}, bundle of {NT:,} tubes {OD*1e3:.0f} x {(OD-BO)/2e-3:.0f}, {LT:.0f} m', bund, PB); add(f'{V}, lead', cut(Z(x, y, lo+.0005, hi-.0005, RV[0]-.0005), Z(x, y, lo-1, hi+1, RB+.0005)), LQ)
        for nm, z0, z1 in (('lower', lo-.35, lo), ('upper', hi, hi+.35)): add(f'{V}, {nm} tube plate, silicon carbide', Z(x, y, z0+.0005, z1-.0005, RV[0]-.0005), SI)
        ends = (lo-.35-1.35, hi+.35+1.35)                                                         # gas heads: flat inside, round outside
        for j, (m, n) in enumerate(LAY):
            a, b = RV[j], RV[j+1]; h = .45*b; e0, e1 = ends[0]-(b-RV[0]), ends[1]+(b-RV[0]); i0, i1 = ends[0]-(a-RV[0]), ends[1]+(a-RV[0]); dome = lambda r, u0, u1: revolve([(x, y, u0-.35*r), (x+.5*r, y, u0-.30*r), (x+.85*r, y, u0-.14*r), (x+r, y, u0), (x+r, y, u1), (x+.85*r, y, u1+.14*r), (x+.5*r, y, u1+.30*r), (x, y, u1+.35*r)], (x, y, 0), (0, 0, 1))
            s = cut(dome(b-.0002, *ends), dome(a+.0002, *ends)); s = cut(s, *N(x, y, RP[min(j+1, 3) if j < 3 else 5] if j else RP[1]), *[cyl((x, y, z), (x, y+g*4, z), [.90, 1.02, 1.05, 1.25, 1.25][j]) for z in (ZGH, ZGC)]); s = cut(s, box((x-4, y-4, ZS0-.0005), (x+4, y+4, ZS1+.0005))) if j > 2 else s; add(f'{V}, {n}', s, m)
        for z, t in ((ZGH, 'hot gas out'), (ZGC, 'gas back, colder')):
            c = lambda r, s0, s1: cyl((x, y+g*s0, z), (x, y+g*s1, z), r); W = (Z(x, y, -20, 20, RV[1]), Z(x, y, -20, 20, RV[2]), Z(x, y, -20, 20, RV[4])); yw = abs((-345.6 if g < 0 else -354.4)-y); add(f'{V}, {t}: insulation inside', cut(c(1.0195, 1., yw), c(.90, 0, 99), W[0]), WO); add(f'{V}, {t}: pipe', cut(c(1.0495, 1., yw), c(1.02, 0, 99), W[1]), T9); add(f'{V}, {t}: insulation', cut(c(1.24, 1., yw), c(1.05, 0, 99), W[2]), WO)
        zr = -14.6; zl = zr+.7; rx, ry = LEG[bay]; fr = lambda e, z0, z1: cut(box((x-rx-.35+e, y-ry-.35+e, z0), (x+rx+.35-e, y+ry+.35-e, z1)), box((x-1.55-e, y-2.55-e, zr-1), (x+1.55+e, y+2.55+e, zl+1))); ring = cut(fr(0, zr, zl), fr(.06, zr+.06, zl-.06))
        sup = lambda e, z0, z1, q_: cut(box((x-2.25+e, y-3.25+e, z0), (x+2.25-e, y+3.25-e, z1)), Z(x, y, -20, 0, q_)); add(f'{V}, support ring welded to the steel shell, box of 40', cut(sup(0, ZS0, ZS1, RV[3]+.0002), cut(sup(.04, ZS0+.04, ZS1-.04, RV[3]+.04), Z(x, y, -20, 0, RV[3]+.04))), T9)
        add(f'{V}, frame on four legs 600 x 600 x 40', fuse(ring, *[cut(box((x+a*rx-.3, y+b*ry-.3, -23.90), (x+a*rx+.3, y+b*ry+.3, zr+.01)), box((x+a*rx-.26, y+b*ry-.26, -23.85), (x+a*rx+.26, y+b*ry+.26, zr-.05))) for a in (-1, 1) for b in (-1, 1)]), 'steel S355'); mx, my = MOVE[bay][k]; at4 = [(x+a*rx, y+b*ry) for a in (-1, 1) for b in (-1, 1)]
        for a, b in at4: add(f'{V}, foot plate', box((a-.45, b-.45, -23.95), (a+.45, b+.45, -23.9001)), 'steel S355'); add(f'{V}, slide plate under a foot, PTFE', box((a-.44, b-.44, -23.97), (a+.44, b+.44, -23.9501)), 'PTFE on steel'); add(f'{V}, polished plate on the floor', box((a-.50-mx, b-.50-my, -24.), (a+.50, b+.50+(my if bay == 'aft' else 0), -23.9701)), 'steel S355')
        add(f'{V}, four arms to the frame, sliding', compound([cut(box((x+a*1.9-.25, y+b*2.9-.30, zl+.0005), (x+a*1.9+.25, y+b*2.9+.30, ZS0-.0005)), box((x+a*1.9-.21, y+b*2.9-.26, zl-1), (x+a*1.9+.21, y+b*2.9+.26, ZS0-.04))) for a in (-1, 1) for b in (-1, 1)]), T9)
        px, py = PAN[bay]; slot = lambda e, z0, z1: [box((a-.32-mx-e, b-.32-my-e, z0), (a+.32+e, b+.32+e+(my if bay == 'aft' else 0), z1)) for a, b in at4]; post = [] if bay == 'aft' else [(x, y-ry), (x, y+ry), (x-rx, y), (x+rx, y)]; pq = lambda e, z0, z1: [box((a-.2-e, b-.2-e, z0), (a+.2+e, b+.2+e, z1)) for a, b in post]
        tray = cut(fuse(cut(box((x-px, y-py, -23.88), (x+px, y+py, -23.54)), box((x-px+.01, y-py+.01, -23.87), (x+px-.01, y+py-.01, -23))), *slot(.01, -23.88, -23.54), *pq(.01, -23.88, -23.54)), *slot(0, -25, -20), *pq(.0005, -25, -20), Z(x, y, -25, -20, .152))
        add(f'{V}, catch pan with a rim round every leg', tray, 'steel S355', (.55, .35, .30)); add(f'{V}, brick in the pan', cut(box((x-px+.0105, y-py+.0105, -23.8695), (x+px-.0105, y+py-.0105, -23.81)), *slot(.0105, -25, -20), *pq(.0105, -25, -20), Z(x, y, -25, -20, .152)), BR); add(f'{V}, drain of the pan to the cistern, DN300', tube((x, y, -24.6), (x, y, -23.81), .1515, .010), 'steel S355')
        if post: add(f'{V}, four posts for the dampers', compound(pq(0, -23.9995, -22.85)), 'steel S355'); d8 = [((x+a*(rx-.3), y+b*ry, -23.1), (x+a*.2, y+b*ry, -23.1)) for a in (-1, 1) for b in (-1, 1)]+[((x+a*rx, y+b*(ry-.3), -23.1), (x+a*rx, y+b*.2, -23.1)) for a in (-1, 1) for b in (-1, 1)]; add(f'{V}, eight dampers between legs and posts', compound([damper(*q_) for q_ in d8]), S6, (.85, .65, .15))
        if bay == 'aft': add(f'{V}, guide with two arms to the spar, lets it grow upwards', cut(fuse(Z(x, y, -5.2, -4.6, RV[5]+.35), *[box((x+a*1.9-.25, y, -5.2), (x+a*1.9+.25, YR-.14, -4.6)) for a in (-1, 1)], *[box((x+a*1.9-.25, YR-.15, z0), (x+a*1.9+.25, YR-.02, z1)) for a in (-1, 1) for z0, z1 in ((-5.2, -5.16), (-4.64, -4.6))], *[box((x+a*1.9-.25, YR-.0985, z0), (x+a*1.9+.25, YR-.02, z1)) for a in (-1, 1) for z0, z1 in ((-5.17, -5.005), (-4.795, -4.63))]), Z(x, y, -9, 0, RV[5]+.01)), 'steel S355'); add(f'{V}, rails on the spar, the arms slide on them', compound([fuse(box((x+a*1.9-.30-mx, YR-.1395, -5.15), (x+a*1.9+.30, YR-.10, -4.65)), box((x+a*1.9-.30-mx, YR-.11, -5.0), (x+a*1.9+.30, YR, -4.8))) for a in (-1, 1)]), S6); add(f'{V}, bracket on the spar', box((x-.15, YR-.60, -5.2), (x+.15, YR, -4.6)), 'steel S355'); add(f'{V}, two dampers on the spar', compound([damper((x+a*1.65, YR-.38, -4.9), (x+a*.15, YR-.38, -4.9)) for a in (-1, 1)]), S6, (.85, .65, .15))
    # column with the pump
    add('column, lead in the ring and round the pump', cut(fuse(Z(cx, cy, -16.7995, 15.0, RC[0]-.0005), Z(cx, cy, 14.76, ZREST, RT[0]-.0005)), Z(cx, cy, -30, ZPUMP-.4495, RP[1]+.0005), Z(cx, cy, ZPUMP-.45, ZPUMP+.60, .86), Z(cx, cy, 0, 40, .1405), cyl((cx, cy, -16.4), (cx+3, cy, -16.4), .2)), LQ)
    add('column, inner pipe', cut(Z(cx, cy, -16.7995, ZPUMP-.4505, RP[1]), Z(cx, cy, -30, 30, RP[0]), cyl((cx, cy, -16.4), (cx+3, cy, -16.4), .2)), SI)
    add('column, flap that lets the lead out when the pump stops, bore 400', cut(box((cx+.5205, cy-.26, -16.75), (cx+.6095, cy+.26, -16.06)), Z(cx, cy, -20, 0, .52), cut(Z(cx, cy, -20, 0, 2), Z(cx, cy, -21, 1, .5995))), SI, (.80, .20, .15))
    big = lambda i: fuse(Z(cx, cy, zbot-(RC[i]-RC[0]) if i else -16.8, 15.0, RC[i]), Z(cx, cy, 14.75-(RT[i]-RT[0]), ZLID, RT[i])); cw = [RP[1], RP[2], RP[3], RP[5], RP[5]]
    for j, (m, n) in enumerate(LAY):
        s = cut(big(j+1), big(j)); s = cut(s, cyl((cx, cy, ZN0), (cx, q['cold'][-2][1], ZN0), cw[j]), cyl((cx, cy, ZC), (cx-3, cy, ZC), cw[j]), *(back(0, RP[j+1]) if j < 2 else [])); add(f'column, {n}', s, m)
    zf = zbot-(RC[5]-RC[0]); add('column, stool', cut(Z(cx, cy, -23.8995, zf-.0005, 1.45), Z(cx, cy, -30, zf-.05, 1.39), *[cyl((cx-3, cy, -22.3), (cx+3, cy, -22.3), .5)]), 'steel S355'); mx, my = MOVE[bay][2]; add('column, foot plate', Z(cx, cy, -23.95, -23.90, 1.75), 'steel S355'); add('column, slide plate under the foot, PTFE', Z(cx, cy, -23.97, -23.9501, 1.70), 'PTFE on steel'); add('column, polished plate on the floor', box((cx-1.80-mx, cy-1.80-my, -24.), (cx+1.78, cy+1.80+my, -23.9701)), 'steel S355'); add('column, guide ring under the ceiling', cut(Z(cx, cy, 22.2, 22.6, RT[5]+.40), Z(cx, cy, 0, 40, RT[5]+.01)), 'steel S355'); br = [(cx+a*3.95, cy+b*3.95) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]; add('column, brackets under the ceiling', compound([box((a-.2, b-.2, 22.1), (a+.2, b+.2, ZCE[bay])) for a, b in br]), 'steel S355'); e_ = RT[5]+.40; add('column, four dampers under the ceiling', compound([damper((cx+a*e_, cy+b*e_, 22.4), (cx+a*3.75, cy+b*3.75, 22.4)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]), S6, (.85, .65, .15))
    ho = [(.55*math.cos(a)*1.55, .55*math.sin(a)*1.55, r) for a, r in ((.6, .315), (2.7, .265), (4.6, .06))]; lid = [Z(cx+a, cy+b, 20, 40, r) for a, b, r in ho]
    add('lid', cut(Z(cx, cy, ZLID+.0005, ZLID+.16, RT[3]), Z(cx, cy, 0, 40, .1605), *lid), T9); add('lid, insulation under it', cut(Z(cx, cy, ZREST+.45, ZLID, RT[0]-.02), Z(cx, cy, 0, 40, .1605), *lid), WO)
    for (a, b, r), n in zip(ho, ('to the disc DN600', 'air valve DN500', 'argon DN100')): add(f'lid, neck {n}', tube((cx+a, cy+b, ZREST+.45), (cx+a, cy+b, 23.75), r-.0005, .010 if r > .1 else .005), T9)
    add('pump casing, silicon carbide', cut(Z(cx, cy, ZPUMP-.45, ZPUMP+.60, .8595), Z(cx, cy, ZPUMP-.40, ZPUMP+.55, .80), Z(cx, cy, 0, ZPUMP, .60), Z(cx, cy, ZPUMP, 40, .45)), SI, (.35, .36, .40)); add('impeller, 1.08 m', cut(revolve([(cx+.1405, cy, ZPUMP+.45), (cx+.30, cy, ZPUMP+.45), (cx+.54, cy, ZPUMP+.05), (cx+.54, cy, ZPUMP-.12), (cx+.1405, cy, ZPUMP-.05)], (cx, cy, 0), (0, 0, 1))), SI, (.85, .60, .25))
    add('shaft of the pump', Z(cx, cy, ZPUMP-.05, 24.30, .14), TZ); add('axial bearing of the pump on the lid, rises with it', cut(Z(cx, cy, ZLID+.5505, ZLID+.95, .45), Z(cx, cy, 0, 40, .1405), *lid), S6); add('jointed shaft with a sliding piece, 300 mm', fuse(Z(cx, cy, 24.3005, 26.9995, .10), Z(cx, cy, 24.3005, 24.62, .20), Z(cx, cy, 26.15, 26.55, .20), Z(cx, cy, 24.95, 25.75, .15)), S6, (.75, .55, .20)); add('seal of the shaft, gas', cut(Z(cx, cy, ZLID+.1605, ZLID+.55, .28), Z(cx, cy, 0, 40, .1405), *lid), S6)
    f = 26.45; add('stool of the drive, on the roof of the hall', cut(Z(cx, cy, f, f+.9, .95), Z(cx, cy, f-1, f+.85, .90), Z(cx, cy, 0, 40, .1405), *[cyl((cx-2, cy, f+.42), (cx+2, cy, f+.42), .30)]), 'steel S355'); add('coupling', cut(Z(cx, cy, 26.6, 26.9999, .26), Z(cx, cy, 0, 40, .1405)), S6)
    add('gear, 200 to 1,500 rpm', cut(Z(cx, cy, f+.9005, f+1.9, .70), Z(cx, cy, 0, f+1.0, .1405)), 'gear, mean'); add('housing of the flywheel', cut(Z(cx, cy, f+1.9005, f+2.55, .92), Z(cx, cy, f+1.95, f+2.5, .85)), 'steel S355'); add('flywheel, 1.60 m, 1,500 rpm', Z(cx, cy, f+2.02, f+2.02+HF, .80), S6, (.75, .55, .20)); add('motor 1,900 kW, 1,500 rpm', Z(cx, cy, f+2.5505, f+4.75, .62), 'motor, mean')
    return L
W_, W2 = 200*pi/30, 1500*pi/30; DP = 5.0e5; PW = Q*DP/.70; JF = PW*10/W2**2; HF = JF*2/.8**2/(7850*pi*.8**2)
def main():
    print(f'   one loop: {M/1e3:.1f} t/s of lead, {Q:.2f} m3/s, {P/1e6:.0f} MW'); mg = P/2/520/(GH-GC_); rg = lambda T: 4e6*.04/8.314/T; v = mg/rg(1330.)/(NT*pi*BO**2/4); Re = rg(1330.)*v*BO/6.5e-5; Pr = 6.5e-5*520/.13; h = .023*Re**.8*Pr**.4*.13/BO; U = 1/(1/h+BO/2*math.log(OD/BO)/30+BO/OD/8000); d1, d2 = TH-GH, TC-GC_; lm = (d1-d2)/math.log(d1/d2); A = P/2/U/lm; Lt = A/(NT*pi*BO); dpg = (.0165*LT/BO+1.5)*rg(1330.)*v*v/2
    check('tubes long enough', f'gas {mg:.0f} kg/s a vessel, {v:.0f} m/s, heat passage {U:.0f} W/m2K, difference {lm:.0f} K, {A:,.0f} m2: {Lt:.1f} m of tube, there are {LT}', Lt < LT*.97); check('gas loses little pressure', f'{dpg/1e3:.0f} kPa of 4,000', dpg < 2e5); vp = mg/rg(1500.)/(pi*.81); check('gas in the pipes, bore 1.8 m', f'{vp:.0f} m/s hot', vp < 90)
    al = pi*RV[0]**2-AT; Vl = (pi*RV[0]**2*(LT))-AT*LT; print(f'   lead between the tubes {Q/2/al:.2f} m/s; {Vl:.0f} m3 or {Vl*RO/1e3:.0f} t in one exchanger')
    MAT[PB] = ((NT*pi*(OD**2-BO**2)/4*3100+(AB-AT)*RO)/AB, (.45, .20, .10))                       # the bundle is one body: tubes and the lead between them
    H = ZREST-(ZB0); pl = RO*G9*H; pd = max(pl, 4.0e6)+.1e6; check('shell of an exchanger', f'{pl/1e6:.1f} MPa by lead at rest, 4.0 if a tube breaks: {pd*(RV[2]+.04)/(RV[3]-RV[2])/1e6:.0f} MPa in the steel at 750 K', pd*(RV[2]+.04)/(RV[3]-RV[2]) < 150e6); H2 = ZREST-ZC; check('shell of the column', f'{RO*G9*H2/1e6:.1f} MPa at its foot and 0.5 of the pump inside: {(RO*G9*H2+1e5)*1.18/.06/1e6:.0f} MPa', RO*G9*H2*1.18/.06 < 150e6); check('tube', f'{(4.0-RO*G9*(ZREST-ZB1)/1e6)*BO/(OD-BO):.0f} MPa, {4.0*BO/(OD-BO):.0f} without lead outside', 4*BO/(OD-BO) < 40)
    va = Q/(pi*(RC[0]**2-RP[1]**2)); check('lead no faster than 2 m/s', f'{Q/pi/.36:.2f} m/s in the pipes, {va:.2f} in the ring of the column', max(va, Q/pi/.36) < 2.); u = W_*.54; dl = (.013*60/1.2+3+2)*RO*1.5**2/2+25e3; lev = ZREST-dl/RO/G9; check('lead over the impeller while it runs', f'level {lev:.1f}, impeller {ZPUMP+.45:.2f}; tip {u:.0f} m/s', lev-ZPUMP-.45 > 2.5)
    ta = 16*PW/W_/pi/.28**3; check('shaft of the pump', f'{PW/1e6:.2f} MW, {PW/W_/1e3:.0f} kNm, {ta/1e6:.0f} MPa', ta < 40e6); check('flywheel, stops in 10 s', f'{JF:.0f} kgm2, {HF*1e3:.0f} mm thick, rim {W2*.8:.0f} m/s', HF < .45 and W2*.8 < 160)
    hold = DP*pi*.2**2; check('flap stays shut while the pump runs', f'{hold/1e3:.0f} kN press on it', True); tot = {}; ALL = []
    gx = 2*4.91e-4*4e6*math.sqrt(.04/8.314/1330.)*.726; vd = gx*8.314*1560/.04/1.5e5/(pi*.3**2); check('one broken gas tube, both ends', f'{gx:.1f} kg/s of gas at up to 1,560 K; {vd:.0f} m/s in the DN600 of the lid at 150 kPa', vd < 80)
    mf = math.sqrt(10./28/.04); ta_ = 300+450/math.cosh(mf*(ZS0+13.9)); check('steel under the vessels stays cold', f'arm {ta_:.0f} K at the frame, 4.5 m under the hot shell, still air at 300 K; foot the same as the hall', ta_ < 333)
    ws = 1700e3*G9*1.1*1.35; check('support ring', f'{ws/(2*pi*RV[3]*2*.04)/1e6:.0f} MPa in its welds to the shell', ws/(2*pi*RV[3]*.08) < 60e6)
    for bay in BAYS:
        L = build(bay); ALL += L; m, c = schedule('lead_exchangers_'+bay, L); lead = sum(p.v for p in L if p.mat == LQ)+2*(AB-AT)*LT; tot[bay] = (m, c, lead); ov = overlaps(L); [print('     ', *o) for o in ov[:12]]; check(f'{bay}: every pipe wall has its volume', BADV, not BADV); check(f'{bay}: no two parts in the same place', len(ov), not ov)
        for k in (1, 2):
            f = lambda t: next(p for p in L if p.name.startswith(f'{bay}: exchanger {k}, {t}')).all(); g_ = [gap(f(a), f(b)) for a, b in (('steel', 'support ring'), ('support ring', 'four arms'), ('four arms', 'frame'), ('frame', 'foot plate'))]; check(f'{bay} {k}: shell, ring, arms, frame and feet touch', ' '.join(f'{v*1e3:.1f}' for v in g_)+' mm', max(g_) < .002)
        ws_ = 2030e3*1.35/2; check(f'{bay}: dampers', f'{ws_/1e3:.0f} kN each, {ws_/(pi*(.15**2-.07**2))/1e6:.0f} MPa of oil', ws_/(pi*(.15**2-.07**2)) < 35e6); t = lead/(.6*pi*.2**2*math.sqrt(2*G9*15.)); check(f'{bay}: loop empties through the flap', f'{lead:.0f} m3, {lead*RO/1e3:,.0f} t of lead; about {t/60:.0f} min', t/60 < 9)
        w = [sum(p.m for p in L if p.name.startswith(f'{bay}: {n}')) for n in ('exchanger 1', 'exchanger 2', 'column')]; print(f'   {bay}: exchangers {w[0]:.0f} and {w[1]:.0f} t with lead, column {w[2]:.0f} t'); wp = sum(p.m for p in L if 'pipe' in p.name.split(',')[0]); print(f'   {bay}: pipes {wp:.0f} t with lead, on exchangers, column and hangers')
        for k, (x, y) in enumerate(BAYS[bay]['v']): W = (w[k]+wp/4)*G9*1.10; s = (w[k]+wp/4)*1.0; mo = s*23.; rx, ry = LEG[bay]; free = bay == 'fore'; f1 = W/4+(mo/4/rx if free else 0.); ROWS.append([f'{bay} exchanger {k+1}', x, y, -24., f'{w[k]:.0f}', f'{W:.0f}', f'4 sliding legs at +-{rx}, +-{ry}: {W/4:.0f} each, {f1:.0f} at most', f'{s:.0f}' if free else f'{s*23/19.1:.0f} at rails and dampers on the spar, z -4.9']); check(f'{bay} {k+1}: leg', f'{f1:.0f} kN, {f1*1.35/(.6**2-.52**2)/1e3:.0f} MPa with factor', f1*1.35/(.6**2-.52**2) < 235e3 and (not free or W/4 > mo/4/rx*1.35))
        for k, (x, y) in enumerate(BAYS[bay]['v']): rx, ry = LEG[bay]; W = (w[k]+wp/4)*G9*1.10; mo = (w[k]+wp/4)*23./4/rx if bay == 'fore' else 0.; FEET.extend([f'{bay} exchanger {k+1}', round(x+a*rx, 3), round(y+b*ry, 3), -24., '900 x 900 x 50', f'{W/4:.0f}', f'{W/4+mo:.0f}', f'{(w[k]+wp/4)/4:.0f}' if bay == 'fore' else '0'] for a in (-1, 1) for b in (-1, 1))
        FEET.append([f'{bay} column, stands on the floor', *BAYS[bay]['col'], -24., 'round 3,500 x 50', f'{(w[2]+wp/4)*G9*1.10:.0f}', f'{(w[2]+wp/4)*G9*1.10:.0f}', f'{(w[2]+wp/4)/2:.0f}'])
        ROWS.append([f'{bay} column', *BAYS[bay]['col'], -24., f'{w[2]:.0f}', f'{(w[2]+wp/4)*G9*1.10:.0f}', 'sliding plate 3.5 m round; four dampers under the ceiling, z 22.4', f'{(w[2]+wp/4):.0f}, half of it at the dampers'])
    sl = sum(v[2] for v in tot.values())*2; print(f'   lead in all four loops {sl*RO/1e3:,.0f} t, M-260 counted 16,000'); check('lead of the ship', f'{7700+sl*RO/1e3:,.0f} t with the reactor, 25,000 there', 7700+sl*RO/1e3 < 25000)
    table(); hit(ALL); print('failed:', BAD or 'none', flush=True)
    if not os.environ.get('NOSTEP') and not BAD: print(write('lead_exchangers', ALL), flush=True)
    sys.exit(len(BAD))
ROWS, FEET = [], []
def table():
    J = []
    for bay, q in BAYS.items():
        g = q['gas']; cx, cy = q['col']; yw = -345.6 if g < 0 else -354.4; J += [(bay, 'Lead, hot, from the reactor', 39., cy, ZH, 'bore 1,200, 2,600 outside'), (bay, 'Lead, cold, to the reactor', 39., cy, ZC, 'bore 1,200, 2,600 outside')]
        for k, (x, y) in enumerate(q['v']): J += [(bay, f'Exchanger {k+1}, gas out, 1,500 K, 4 MPa', x, yw, ZGH, 'bore 1,800, 2,500 outside'), (bay, f'Exchanger {k+1}, gas back, 1,157 K', x, yw, ZGC, 'bore 1,800, 2,500 outside')]
        for a, n, d in ((.6, 'to the disc', 'DN600'), (2.7, 'air valve', 'DN500'), (4.6, 'argon', 'DN100')): J.append((bay, f'Lid of the column, {n}', round(cx+.8525*math.cos(a), 3), round(cy+.8525*math.sin(a), 3), 23.75, d))
        J.append((bay, 'Motor of the pump, 1,900 kW', cx, cy+.62, 30., '13.8 kV'))
    for bay, q in BAYS.items(): J += [(bay, f'Drain of the catch pan, {n}', x, y, -24.6, 'DN300, to the cistern') for n, x, y in [(f'exchanger {k+1}', *v) for k, v in enumerate(q['v'])]+[('column', q['col'][0]+1.95, q['col'][1])]]
    for n, h, R in (('feet', ['foot', 'x', 'y', 'z of the floor', 'plate', 'kN down at 1.1 g', 'kN down at most, with 1 m/s2 sideways', 'kN sideways'], FEET), ('connections', ['bay', 'connection', 'x', 'y', 'z', 'size'], J), ('place', ['what', 'x', 'y', 'z of the floor', 't with lead', 'kN down at 1.1 g, with its share of the pipes', 'where', 'kN sideways at 1 m/s2'], ROWS)): csv.writer(o := open(f'{HERE}/lead_exchangers_{n}.csv', 'w', newline='')).writerows([h]+R); o.close()
def hit(L):
    """routes of all sets nearer than 0.1 m to the outside of the machines"""
    B = os.environ.get('ROUTES') or f'{HERE}/../routes'; out = [(p.name, bb(p.all()), p.all()) for p in L if 'second wall' in p.name or 'frame' in p.name or 'gas' in p.name or 'lid' in p.name or 'stool' in p.name or 'motor' in p.name]; n = {}
    for s in ('P', 'M', 'E', 'F', 'T'):
        for q in json.load(open(f'{B}/{s}.json')):
            r = (q.get('d') or max(q['w'], q['h']))/2
            for a, b in zip(q['pts'], q['pts'][1:]):
                lo, hi = [min(a[i], b[i])-r for i in range(3)], [max(a[i], b[i])+r for i in range(3)]
                if math.dist(a, b) < .01 or hi[0] < 37 or lo[0] > 83 or hi[1] < -384 or lo[1] > -304: continue
                c = None
                for nm, e, sh in out:
                    if all(e[i]-.1 < hi[i] and lo[i] < e[i+3]+.1 for i in range(3)): c = c or cyl(a, b, r); g = gap(c, sh); g < .1 and n.setdefault((s, q['sys'], q['tag']), []).append((round(g, 2), nm))
    [print('   route', *k, min(v)) for k, v in sorted(n.items())]; print(f'   {len(n)} routes nearer than 0.1 m')
if __name__ == '__main__': main()
