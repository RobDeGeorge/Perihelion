"""The five fixed bells behind the ship as shrouds round the rear engines: skin with ribs and rings in the drawn outline, liner inside, plate against the heat, and where every engine stands.
Axes as in engine.py: y 0 at the aft face of the engineering block (y -468), axis of the bell on x 0, z 0. Outline: bell() in source/flight.py, not changed.   usage: python bells.py      writes step/bell_{main,lower,upper}.step, tables"""
from kit import *; import engine as EN, engine_calc as Q, engine_lip as EL, numpy as np; from generators import overlaps
BAD = []; YA, LB, Y0 = -464., 36., -468.; Y = (0, 1, 0); NR = 96
BELLS = dict(main=dict(r=29., frame='main', at=[(-36, 5), (36, 5)], last=1.008), lower=dict(r=11., frame='small', at=[(-17, -33), (17, -33)], last=1.008), upper=dict(r=11.5, frame='small', at=[(0, 38)], last=1.025))      # x, z of the axes
OUT = [((YA-Y0)/LB, .79), (.24, .80), (.30, .96), (.45, .90), (.62, .89), (.80, .945), (.92, 1.), (1., 1.05)]; INN = [(.45, .50), (.70, .72), (.84, .82), (1., 1.05)]
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
yy = lambda t: YA-Y0-LB*t; tt = lambda y: (YA-Y0-y)/LB; ro = lambda t: float(np.interp(t, *zip(*OUT))); ri = lambda t: float(np.interp(t, *zip(*INN))); turn = lambda p: revolve([(r, y, 0) for y, r in p], (0, 0, 0), Y)
def bell(nm):
    b = BELLS[nm]; r = b['r']; L = []; add = lambda n, s, m, at=None, col=None: L.append(Part(n, s, m, at, col)); big = r > 20; dr, tr, tf = (.25, .008, .30) if big else (.12, .006, .15); nr = NR if big else NR//2; ts = .008
    c = [(yy(t), a*r) for t, a in OUT]; add(f'Skin {ts*1e3:.0f} mm', turn(c+[(y, q-ts) for y, q in reversed(c)]), 'steel S355'); e = .955; cr = [(yy(t), a*r-ts-.001) for t, a in OUT if t < e]+[(yy(e), ro(e)*r-ts-.001)]; cr[0] = (-.021, cr[0][1])
    rib = prism([(q, y, -tr/2) for y, q in cr]+[(q-dr, y, -tr/2) for y, q in reversed(cr)], (0, 0, tr)); add(f'Rib {dr*1e3:.0f} x {tr*1e3:.0f}', rib, 'steel S355', [rot((0, 0, 0), Y, 2*pi*i/nr) for i in range(nr)])
    add('Foot, ring 20 mm on the block', turn([(-.0005, OUT[0][1]*r-ts-.001), (-.02, OUT[0][1]*r-ts-.001), (-.02, OUT[0][1]*r-dr-.15), (-.0005, OUT[0][1]*r-dr-.15)]), 'steel S355')
    T = [.17, .325, .39, .45, .53, .62, .71, .80, .87, .94] if big else [.18, .33, .45, .62, .80, .92]; w = tf
    add(f'Ring {tf*1e3:.0f} deep, {len(T)} of them', compound([turn([(yy(t)+.005, q), (yy(t)+.005, q-w), (yy(t)+.075, q-w), (yy(t)+.075, q-w-.015), (yy(t)-.075, q-w-.015), (yy(t)-.075, q-w), (yy(t)-.005, q-w), (yy(t)-.005, q)]) for t in T for q in [min(ro(t+d)*r for d in (-.0025, 0, .0025))-ts-dr-.006]]), 'steel S355')
    H = [(.45, 1.025), (.62, 1.025), (.80, 1.025), (.985, b['last'])]; hoop = lambda t, h: turn([(yy(t-.008), ro(t-.008)*r+.0005), (yy(t-.008), ro(t)*r*h), (yy(t+.008), ro(t)*r*h), (yy(t+.008), ro(t+.008)*r+.0005)]+([(yy(t), ro(t)*r+.0005)] if t not in (.985,) else [])); bore = lambda t, h: turn([(yy(t-.0072), ro(t-.0072)*r+.0005-1e-3+.001), (yy(t-.0072), ro(t)*r*h-.004), (yy(t+.0072), ro(t)*r*h-.004), (yy(t+.0072), ro(t+.0072)*r+.0005)]+([(yy(t), ro(t)*r+.0005)] if t not in (.985,) else []))
    add('Hoops of the outline, 4 mm sheet', compound([cut(hoop(t, h), bore(t, h)) for t, h in H]), 'steel S355')
    ci = [(yy(t), a*r-.012-(.012 if t == 1. else 0)) for t, a in INN]; add('Liner, 3 mm', turn(ci+[(y, q-.003) for y, q in reversed(ci)]), 'nickel alloy'); S_ = [.50, .62, .71, .80, .87] if big else [.62, .80]; st = []
    for t in S_:
        q1, q0 = min(ro(t+d)*r for d in (-.0025, 0, .0025))-ts-dr-tf-.030, ri(t)*r-.012+.03; ta = min(T, key=lambda v: abs(v-t)); q1 = min(ro(ta+d)*r for d in (-.0025, 0, .0025))-ts-dr-tf-.0225; st.append((ta, q1, t))
    for ta, q1, t in st: q0 = ri(ta)*r-.012+.04; add(f'Struts of the liner at y {Y0+yy(ta):.1f}', tube((q0, yy(ta), 0), (q1, yy(ta), 0), .038, .004), 'steel 304L', [rot((0, 0, 0), Y, 2*pi*(i+.5)/24) for i in range(24)])
    f = EN.FR[b['frame']]; N, E, en = EN.net(f); yp = -19.4 if big else -20.; bars = []
    for a, c_, k in E:
        A_, B_ = np.array(N[a]), np.array(N[c_])
        if min(A_[1], B_[1]) < yp < max(A_[1], B_[1]): u = (B_-A_)/np.linalg.norm(B_-A_); m = A_+u*(yp-A_[1])/u[1]; bars.append(cyl(tuple(m-u*.8), tuple(m+u*.8), f[k][0]+.03))
    rp = ri(tt(yp))*r-.05; pl = cut(cyl((0, yp-.01, 0), (0, yp+.01, 0), rp), *bars); add(f'Plate against the heat, y {Y0+yp:.1f}', pl, 'heat plate'); return L
MAT.update({'heat plate': (900., (.32, .30, .29)), 'steel S355': (7850., (.46, .44, .41))})      # two nickel sheets with ceramic fibre, 20 mm
def strength(b, m, y):
    """MPa from the own weight as a beam from the block, 1.10 g with 1.35, and the push of the ship; load at which the skin between ribs buckles"""
    r = OUT[0][1]*b['r']; big = b['r'] > 20; ts, dr, tr, nr = (.008, .25, .008, NR) if big else (.008, .12, .006, NR//2); te = ts+dr*tr*nr/(2*pi*r); s = m*1e3*9.81*1.1*1.35*y/(pi*r*r*te)/1e6; w = 2*pi*r/nr; return s, 4*pi**2*2.1e11/(12*.91)*(ts/w)**2/1e6+.6*.3*2.1e11*ts/r/1e6
if __name__ == '__main__':
    rows = []; made = {}
    for nm, b in BELLS.items():
        print('Bell,', nm); L = made[nm] = bell(nm); m, c = schedule(f'bell_{nm}', L); s, sc = strength(b, m, -c[1]); check(f'{nm}, own weight at the foot', f'{s:.1f} MPa, skin between ribs buckles at {sc:.0f}; {m*1e3*9.81*1.1*1.35/1e6:.1f} MN across and {m*1e3*9.81*1.1*1.35*-c[1]/1e6:.0f} MNm on the block', s < sc/1.5)
        o = overlaps(L); [print('  hit', *z[:2], f'{z[2]*1e6:.0f} cm3') for z in o[:8]]; check(f'{nm}, no two parts in the same place', len(o), not o); F = EN.frame(b['frame']); g = min((gap(p.all(), q.all()), p.name, q.name) for p in F for q in L if 'Foot' not in p.name and q.name.startswith(('Plate', 'Liner'))); check(f'{nm}, frame of the engines clear of liner and plate', f'{g[0]*1e3:.0f} mm, {g[1]} to {g[2]}', g[0] > .02)
        N, E, en = EN.net(EN.FR[b['frame']]); P_ = [(N[i][0], N[i][2]) for i in en]; xy = EN.EXIT[b['frame']]; te = tt(xy-Y0); lip = ri(1.)*b['r']; far = max(math.hypot(*p) for p in P_); LP_ = EL.SMALL if b['frame'] == 'small' else EL.MAIN; w = max(EL.heat(LP_[1], b['r'], y, a, math.radians(6), a, -497.-xy) for y in (31.95, 31.5, 31., 30., 28.) if y > -xy-468+.2 for a in np.linspace(0, 2*math.pi, 73))+EL.LIGHT[b['frame']]; g_ = ri(te)*b['r']-far-Q.RE*1.15-3.2*math.sin(math.radians(6)); T = (w*1e3/(5.67e-8*.8))**.25; check(f'{nm}, jets', f'{g_:.1f} m from the edge of an engine swung to 6 degrees to the liner; at the lip at most {w:.0f} kW/m2 with all swung to it, liner glows at {T:.0f} K, with twice the heat {T*2**.25:.0f} K', g_ > .5 and T*2**.25 < 1200)
        if b['frame'] == 'main': low = xy-Q.RE*1.03*math.sin(math.radians(6)); ed = max(EL.edge(LP_[1], b['r'], d*b['r'], a, math.radians(6), -497.-xy) for d in (0, .03, .06, .10) for a in np.linspace(0, 2*math.pi, 73)); check(f'{nm}, iris of the ship model', f'engines end {low+492.8:.2f} m before its hinges when swung; the edge of the open iris gets {ed:.0f} kW/m2, {EL.glow(ed/2):.0f} K, with twice the heat {EL.glow(ed):.0f} K', low > -492.6 and EL.glow(ed) < 1350)
        for j, (x, z) in enumerate(b['at']):
            for i, (u, v) in enumerate(P_): rows.append((f"{nm[0].upper()}{j+1}-{i+1}", nm, round(x+u, 3), round(Y0+EN.SPOT[b['frame']], 3), round(z+v, 3), xy, round(x+u+EN.HX[0], 3), round(x+u+EN.OX[0], 3)))
    with open(f'{HERE}/engine_places.csv', 'w', newline='') as h: w = csv.writer(h); w.writerow(('engine', 'bell', 'swing x', 'swing y', 'swing z', 'exit y', 'hydrogen inlet DN200 x', 'oxygen inlet DN150 x')); w.writerows(rows)
    print(len(rows), 'engines'); print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP'): [print(write(f'bell_{nm}', L)) for nm, L in made.items()]
    sys.exit(len(BAD))
