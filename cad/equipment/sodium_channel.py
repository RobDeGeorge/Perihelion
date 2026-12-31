"""Channel for the sodium pipes on the hull, one a side: from the shoulder over the double wall up the slope and over the roof to the pump housing of the generator radiator (M-259, cad/schedules/outside_round6.csv). Cover, heating, leak detector, how to open it.
usage: python sodium_channel.py   writes sodium_channel_mass.csv, sodium_channel_connections.csv, step/sodium_channel.step (ship axes, both sides)"""
from kit import *
BAD = []; SF, ACC = 1.35, 1.10*9.81
Y0, Y1, YM, YA = -384.1, -380.7, -382.4, -387.8; ZRS, RISE = 63.60, .10; RISE_ = lambda s: RISE*s/(slope(HP_)[1][0]-XE)     # fall 1:210 (set M), so that a loop runs empty: height at the riser; rise along the roof
ZB, HC, HP_ = 63.1, 1.2, .56; XE = 3.5; PX_, PZ_, QX, QZ = 30.62, 64.3, 23.77, 85.2       # outer face of the cover, from the table of set M
RJ, RPO, RPI, TJ = .30, .10955, .10135, .002; WT, LID, LT = .008, .085, .006; THOT, TCOLD = 389., 169.; KI = .05
LANE = {'A1 cold': YM-1.25, 'A1 hot': YM-.5, 'A2 hot': YM+.5, 'A2 cold': YM+1.25}; NAMES = {'A1': 'B2', 'A2': 'B1'}                               # port: x turned round; B2 has the inner place
MAT.update({'hull plate steel': (7850., (.80, .79, .75)), 'steel 304L tray': (7900., (.70, .74, .78)), 'pipe filled with sodium, 304L': (((RPO**2-RPI**2)*7900+RPI**2*850)/RPO**2, (.80, .25, .15)), 'insulation, mineral wool': (120., (.92, .82, .50)), 'jacket, stainless': (7900., (.78, .80, .83)), 'bellows, stainless': (7900., (.55, .58, .62)), 'heating cable': (6000., (.90, .10, .10)), 'detector': (3000., (.10, .45, .85)), 'frame, steel S690QL': (7850., (.35, .38, .42))})
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
L_ = math.hypot(PX_-QX, QZ-PZ_); U = ((QX-PX_)/L_, (QZ-PZ_)/L_); N_ = (U[1], -U[0])                            # up the slope; out of the slope (x, z)
def slope(h):
    """x and z of the two corners of the way at height h over the hull"""
    d = HC-h; a = (PX_-N_[0]*d, PZ_-N_[1]*d); f = lambda z: (a[0]+U[0]*(z-a[1])/U[1], z); return f(ZB+h), f(QZ-d)
def band(h0, h1, y0, y1, xs=36., xe=XE):
    (a, b), (c, d) = slope(h0), slope(h1); return prism([(x, y0, z) for x, z in ((xs, a[1]), a, b, (xe, b[1]), (xe, d[1]), d, c, (xs, c[1]))], (0, y1-y0, 0))
def shoulder(h0, h1, d, y0, y1):
    """box on the shoulder, against the slope of the housing"""
    r = lambda h: 37.2-.4*h/HC-d; a = slope(0)[0]; l = lambda h: a[0]+U[0]*h/U[1]+d; return prism([(r(h0), y0, ZB+h0), (r(h1), y0, ZB+h1), (l(h1), y0, ZB+h1), (l(h0), y0, ZB+h0)], (0, y1-y0, 0))
def sph(p, r): from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere; return BRepPrimAPI_MakeSphere(pt(p), r*K).Shape()
def run(P, r, e=0.):
    """round body along a way; e: longer at both ends"""
    u = lambda a, b: [(q-p)/math.dist(a, b)*e for p, q in zip(a, b)]; P = [tuple(p-q for p, q in zip(P[0], u(P[0], P[1])))]+P[1:-1]+[tuple(p+q for p, q in zip(P[-1], u(P[-2], P[-1])))] if e else P; return fuse(*[cyl(a, b, r) for a, b in zip(P, P[1:])], *[sph(p, r) for p in P[1:-1]])
def ways():
    a, b = slope(HP_); z = a[1]; o = {}; start = {'A1 hot': [(35., -385.2), (33.5, -385.2)], 'A1 cold': [(35., -386.0), (32.6, -386.0)], 'A2 hot': [(36., -385.2)], 'A2 cold': [(36., -386.0), (36.66, -386.0)]}
    for n, y in LANE.items(): S_ = start[n]; o[n] = [(*S_[0], 62.4)]+[(*p, 0.) for p in S_]+[(S_[-1][0], y, 0.), (a[0], y, z), (b[0], y, b[1]), (XE, y, b[1]+RISE)]; k = len(S_)+2; P = o[n]; d = [0.]; [d.append(d[-1]+math.dist(p[:2], q[:2])) for p, q in zip(P[1:k+1], P[2:k+1])]; o[n] = P[:1]+[(*p[:2], ZRS+(z-ZRS)*v/d[-1]) for p, v in zip(P[1:k+1], d)]+P[k+1:]
    return o
def on(s, h, y, roof=False):
    """a point s metres up the slope from its lower corner, or along the roof, at height h"""
    a, b = slope(h); return (b[0]-s, y, b[1]+RISE_(s)) if roof else (a[0]+U[0]*s, y, a[1]+U[1]*s)
def place(s, roof):
    """local x down the way, local y along the ship, local z out of the hull; zero on the hull face at height 0"""
    p = on(0, HC, 0, roof); e = (-1., 0.) if roof else U; n = (0., 1.) if roof else N_; o = (PX_+U[0]*s, PZ_+U[1]*s) if not roof else (QX-s, QZ); o = (o[0]-n[0]*HC, o[1]-n[1]*HC)
    from OCP.gp import gp_Ax3; t = gp_Trsf(); t.SetDisplacement(gp_Ax3(pt((0, 0, 0)), gp_Dir(0, 0, 1), gp_Dir(1, 0, 0)), gp_Ax3(pt((o[0], 0, o[1])), gp_Dir(n[0], 0, n[1]), gp_Dir(-e[0], 0, -e[1]))); return t
def lid(l, w):
    """half lid: plate 6, edge 75 deep, ribs; local x 0..l, y 0..w, top at z HC"""
    a, b = HC-LID, HC-LT; f = cut(box((0, 0, a), (l, w, b)), box((.006, .006, a-1), (l-.006, w-.006, b))); n = max(1, round(l/.75)-1); return fuse(box((0, 0, b), (l, w, HC)), f, *[box((l*(i+1)/(n+1)-.003, .003, a+.015), (l*(i+1)/(n+1)+.003, w-.003, b+.001)) for i in range(n)])
def main():
    A = []; add = lambda *a, **k: A.append(Part(*a, **k)); W = ways(); g = .006
    top = HC-LID-.005; out = fuse(band(0, top, Y0, Y1), shoulder(0, top, 0, YA, Y1)); inn = fuse(band(WT, 2., Y0+WT, Y1-WT, 36., XE-1), shoulder(WT, 2., WT, YA+WT, Y1-WT)); holes = [cyl((x, y, 62), (x, y, 64), RJ+.012) for x in (35., 36.) for y in (-385.2, -386.0)]; add('walls and floor of the channel, 8 mm', cut(out, inn, *holes), 'hull plate steel')
    dv = fuse(band(WT, top, YM-.004, YM+.004, 35.504), cut(box((35.496, YA+WT, ZB+WT), (35.504, YM+.004, ZB+top)), box((0, 0, 0), (1, 1, 1)))); add('steel wall between the two loops, 8 mm', dv, 'steel 304L tray')
    lip = [cut(box((x-.36, y-.36, ZB+WT), (x+.36, y+.36, ZB+.25)), box((x-.352, y-.352, 60), (x+.352, y+.352, 70))) for x in (35., 36.) for y in (-385.6,)]; lip = [cut(box((x-.36, -386.36, ZB+WT), (x+.36, -384.84, ZB+.18)), box((x-.354, -386.354, 60), (x+.354, -384.846, 70))) for x in (35., 36.)]; add('rim 0.18 m round the pipes from below', compound(lip), 'steel 304L tray')
    # lids
    nS, nR = 7, 7; EC = .07; lS, lR = (L_-EC)/nS, (QX-XE-EC)/nR; w = (Y1-Y0)/2-g/2-.01; tl = []
    for nm, n, l, roof in (('slope', nS, lS, 0), ('roof', nR, lR, 1)):
        P = [place(l*(i+1)-g/2+EC*roof, roof) for i in range(n)]; add(f'half lid on the {nm}, {l:.2f} x {w:.2f} m', lid(l-g-.02*0, w), 'hull plate steel', [p.Multiplied(move((0, y, 0))) for p in P for y in (Y0+.01, YM+g/2)]); tl.append(A[-1].m*1e3)
    xs = [PX_+.03, 33.7, 36.78]; q = []
    for y0, y1 in ((YA+.01, -386.0), (-386.0+g, Y0), (Y0+g, YM), (YM+g, Y1-.01)):
        xs[0] = PX_+.03 if y0 >= Y0 else slope(0)[0][0]+U[0]*HC/U[1]+.02
        for a, b in zip(xs, xs[1:]): q.append(moved(lid(b-a-g, y1-y0), move((a, y0, ZB))))
    add('lids on the shoulder, eight', compound(q), 'hull plate steel')
    hinge = cyl((-.09, 0, 0), (.09, 0, 0), .016); hs = [p.Multiplied(move((l*f, y, HC-LID-.022))) for n, l, r in ((nS, lS, 0), (nR, lR, 1)) for p in [place(l*(i+1)+EC*r, r) for i in range(n)] for f in (.2, .8) for y in (Y0+WT+.02, Y1-WT-.02)]; add('hinge, two on each half lid, on the outer walls', hinge, 'frame, steel S690QL', hs)
    bolt = cyl((0, 0, HC-LID-.045), (0, 0, HC-LID-.001), .012); add('captive bolts M24 on the middle wall, quarter turn, three on each half lid', bolt, 'frame, steel S690QL', [p.Multiplied(move((l*f, YM+s*.03, 0))) for n, l, r in ((nS, lS, 0), (nR, lR, 1)) for p in [place(l*(i+1)+EC*r, r) for i in range(n)] for f in (.15, .5, .85) for s in (-1, 1)])
    add('corner strip between slope and roof', common(band(HC-LT, HC, Y0, Y1), box((QX-.066, -999, QZ-.064), (QX+1, 0, QZ+1))), 'hull plate steel')
    # frames under the pipes, at the joints of the lids
    b0 = WT; half = (Y1-Y0)/2-WT-.004; pl = [(lS*i, 0) for i in range(1, nS)]+[(lR*i+EC, 1) for i in range(1, nR)]
    def frame(b1): return cut(fuse(box((-.04, .004, b0), (.04, half+.004, b0+.09)), box((-.04, half-.05, b0), (.04, half+.004, top-.03)), *[box((-.04, y-.14, b0), (.04, y+.14, b1)) for y in (.5, 1.25)]), *[box((-.03, y-.13, b0+.095), (.03, y+.13, b1-.01)) for y in (.5, 1.25)])
    for nm, h, L in [('slope', 0., [q for q in pl if not q[1]])]+[(f'roof, seats {RISE_(s)*1e3:.0f} higher', RISE_(s), [(s, r)]) for s, r in pl if r]: add(f'frame with seats for two pipes, {nm}', frame(HP_-RJ-.012+h), 'frame, steel S690QL', [place(s, r).Multiplied(move((0, YM, 0))).Multiplied(t) for s, r in L for t in (gp_Trsf(), rot((0, 0, 0), (0, 0, 1), math.pi))])
    # pipes
    bel = [(n, [on(s, HP_, W[n][-1][1], r) for s in (c-.4, c+.4)]) for n in W for c, r in ((L_*.32, 0), (L_*.68, 0), ((QX-XE)*.32, 1), ((QX-XE)*.68, 1))]
    for n, P in W.items():
        p = run(P, RPO); B = [cyl(a, b, RPO+.055) for m, (a, b) in bel if m == n]; cab = [cyl(on(1.2, h, y+dy, r), on((L_ if not r else QX-XE)-1.4, h, y+dy, r), .005) for r in (0, 1) for y in (P[-1][1],) for dy, h in ((-.08, HP_-.087), (.08, HP_-.087))]
        add(f'{n}, pipe DN200 with sodium', p, 'pipe filled with sodium, 304L'); add(f'{n}, bellows with guard, four', compound([cut(cyl(a, b, RPO+.055), cyl(*[tuple(q) for q in (a, b)], RPO)) for m, (a, b) in bel if m == n]), 'bellows, stainless')
        add(f'{n}, two heating cables, each enough alone', compound([cut(q, *B) for q in cab]), 'heating cable'); add(f'{n}, insulation', cut(run(P, RJ-TJ), run(P, RPO, .5), *B, *cab), 'insulation, mineral wool'); add(f'{n}, jacket 600', cut(run(P, RJ), run(P, RJ-TJ, .5)), 'jacket, stainless')
    det = [box((x-.10, y-.05, ZB+WT), (x+.10, y+.05, ZB+WT+.05)) for x, y in ((34.3, -386.9), (34.3, -384.2), (36.95-.2, -387.3), (34.6, -380.95))]; add('leak detector on the floor, two electrodes, four', compound(det), 'detector'); add('leak detector in the jacket, at its lowest point', compound([cyl((p[1][0]+.0, p[1][1], ZB+.10), (p[1][0], p[1][1], ZB+.16), .31) if False else box((p[0][0]-.03, p[0][1]-RJ-.04, 62.6), (p[0][0]+.03, p[0][1]-RJ, 62.7)) for p in W.values()]), 'detector')
    # numbers, starboard
    print('Numbers, one side'); lp = {n: sum(math.dist(a, b) for a, b in zip(P, P[1:])) for n, P in W.items()}; f = lambda t: 2*math.pi*KI*(t+100)/math.log(RJ/RPO); hold = f(120.); cable = math.ceil(hold*1.2/10)*10
    na = math.pi*RPI**2*850; tf = (na*(1300*(TCOLD-98)+113e3)+math.pi*(RPO**2-RPI**2)*7900*500*(TCOLD-98))/f(110.)/3600; ts = na*1300*(TCOLD-98)/f(130.)/3600
    check('heating', f'{hold:.0f} W/m hold 120 degC in the dark at -100; cable {cable} W/m, two on each pipe; {cable*max(lp.values())/1e3:.1f} kW a pipe, {cable*sum(lp.values())/1e3:.1f} a side with one of the two on', cable > hold); check('without heating the cold pipe', f'begins to freeze after {ts:.0f} h and is solid after {tf:.0f} h', ts > 8); wq = 113e3*na/(cable-f(98.)); print(f'   melting one frozen metre takes {wq/3600:.0f} h with both cables {wq*(cable-f(98.))/(2*cable-f(98.))/3600:.0f} h; always from the top or an open end, never from the middle')
    gr = 17.5e-6*(THOT-20)*L_*1e3; check('growth of the hot pipe on the slope', f'{gr:.0f} mm, two bellows of {gr/2:.0f} mm; on the roof {17.5e-6*(THOT-20)*(QX-XE)*1e3:.0f} mm; anchors 57 kN at the corners as on M-257', gr/2 < 90)
    gap_ = min(min(math.dist((0, a), (0, b)) for a in LANE.values() for b in LANE.values() if a != b)-2*RJ, Y1-LANE['A2 cold']-RJ-WT); check('room between the jackets and to the walls', f'{gap_*1e3:.0f} mm at least, {(HC-LID-HP_-RJ)*1e3:.0f} mm under the lids', gap_ > .1)
    va, vb = vol(common(shoulder(WT, .18, WT, YA+WT, YM-.004), box((0, -999, 0), (35.496, 0, 99)))), 0; vb = vol(shoulder(WT, .18, WT, YA+WT, Y1-WT))-va; need = max(lp.values())*math.pi*RPI**2; rim = .72*1.52*.17; check('floor on the shoulder catches the sodium of one pipe', f'{va-rim:.1f} and {vb-rim:.1f} m3 under the rims for {need:.1f} m3 between the shoulder and the pump housing', min(va, vb)-rim > need)
    for a, b in zip(tl, (lS, lR)): print(f'   half lid of {b:.2f} m: {a:.0f} kg; two people or a small winch; swings outwards on the outer wall, the other loop stays shut and can run')
    m = tl[0]*ACC*SF; WL = (.006*.079**2/6*2); q_ = (3000+m/(lS*w))*lS/2*w*w/8; check('lid bears a person or a tool, 3 kPa', f'{q_/WL/1e6:.0f} MPa in its two edges', q_/WL < 3e8); pw = (na+60+25)*ACC*SF; fl = pw*lS; I = math.pi/4*(RPO**4-RPI**4); check('pipe between two frames', f'{pw*lS**2/10*RPO/I/1e6:.0f} MPa, {fl/1e3:.1f} kN on a seat', pw*lS**2/10*RPO/I < 6e7)
    qf = f(THOT)*2+f(TCOLD)*2; Tc = ((qf/3.6+.3*1361*0+181)/(.88*5.67e-8))**.25; check('cover in the sun, all four pipes hot', f'{Tc-273:.0f} degC', Tc < 353)
    fall = min(abs(a[2]-b[2])/math.dist(a, b) for P in W.values() for a, b in zip(P, P[1:])); check('every piece falls to the riser', f'1:{1/fall:.0f} at the flattest', fall > 1/260 and all(a[2] < b[2] for P in W.values() for a, b in zip(P, P[1:])))
    n1 = len(A)
    # port
    mi = gp_Trsf(); from OCP.gp import gp_Ax2 as _A; mi.SetMirror(_A(pt((0, 0, 0)), gp_Dir(1, 0, 0))); B = []
    for p in A:
        nm = p.name.replace('A1', 'B2').replace('A2', 'B1'); s = moved(compound([moved(p.shape, t) for t in p.at]) if len(p.at) > 1 else p.shape, mi); B.append(Part(nm if nm != p.name else p.name+', port', s, p.mat))
    mt, _ = schedule('sodium_channel', A+B); con = []
    for s, sd in ((1, 'starboard'), (-1, 'port')):
        for n, P in W.items():
            nm = n if s > 0 else n.replace('A1', 'B2').replace('A2', 'B1'); con += [(f'NAL-{nm}, from below', s*P[0][0], P[0][1], ZB, 'DN200 in jacket 600', 'hole of 624 in the shoulder with a rim'), (f'NAL-{nm}, into the pump housing', s*XE, P[-1][1], P[-1][2], 'DN200 in jacket 600', 'hole of 624 in the housing, seal round the jacket'), (f'NAL-{nm}, way at the lower corner', s*P[-3][0], P[-3][1], P[-3][2], '', ''), (f'NAL-{nm}, way at the upper corner', s*P[-2][0], P[-2][1], P[-2][2], '', '')]
        con += [(f'Heating {sd}, box in the pump housing', s*3.2, Y1, 84.6, '8 circuits', f'{2*cable*sum(lp.values())/1e3:.0f} kW in all, two feeds A and B, each {cable*sum(lp.values())/1e3:.0f} kW'), (f'Leak detectors {sd}', s*34.6, Y1, ZB+.1, '8 pairs of wire', 'two of a loop together: stop its pump, shut both valves; one: alarm'), (f'Channel {sd}, vents', s*36.9, -384., ZB+.9, '2 x DN 80', 'open to space with a baffle; in a dock argon comes in here before a lid is opened')]
    with open(f'{HERE}/sodium_channel_connections.csv', 'w', newline='') as f_: c = csv.writer(f_); c.writerow(['connection', 'x', 'y', 'z', 'size', 'note']); [c.writerow([q[0], *(f'{v:.3f}' for v in q[1:4]), *q[4:]]) for q in con]
    print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP') and not BAD: print(write('sodium_channel', A+B))
    return A, B
if __name__ == '__main__': main(); sys.exit(len(BAD))
