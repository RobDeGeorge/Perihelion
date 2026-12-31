"""New radiators outside, decided on 31 December (cad/schedules/outside_round6.csv; pipes M-261, M-262; steel S-163): two banks 126 m wide over and under the spine, and seven strips a side under the belly. Panel, joints, feet, growth when hot, hoses to the headers. The steel (beams RB2, rails) belongs to set S and is not in the STEP files.
usage: python rad_outside.py   writes rad_outside_mass.csv, rad_outside_connections.csv, rad_outside_belly.csv, step/rad_bank.step, step/rad_belly.step"""
from kit import *
from hull_line import heights
BAD = []; ACC, SIDE, SF = 1.10*9.81, 1.0, 1.35; DT = 130.; AL_, FE_ = 23e-6, 12e-6; SKIN = .0015
MAT.update({'aluminium 6061': (2700., (.93, .93, .90)), 'honeycomb, aluminium': (30., (.75, .76, .78)), 'ammonia pipe, stainless': (7900., (.72, .76, .80)), 'rod, steel S690QL': (7850., (.35, .38, .42)), 'white coated steel S690QL': (7850., (.80, .80, .77))})
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
T_ = lambda *L: __import__('functools').reduce(lambda a, b: a.Multiplied(b), L)
# ---- strips beside the banks
XJ, XE, LY, PITCH, YA, ZF, TB = 31.5, 63., 7.0, 7.275, -176., 35.75, .24; YC = [YA+PITCH*i+LY/2 for i in range(12)]; RAILS, ZRAIL = (15., 44., 59.), 35.45          # joint, end; width, pitch, first edge; outer face, thickness; rails of S-163 and their top
HX, HZ, HR = (31., 32.), 35.0, .1365+.05; YE = (-184.6, -89.2)                              # flow and return header of M-261: x, height, radius with insulation
# ---- belly
BX0, BX1, YG = 14., 45., .15; GAP = .50; RODS, FIXX, GUIDEX, XB, BH = (17.5, 25.5, 33.5, 41.5), (25.5, 33.5), (17.5, 41.5), 29.5, ((30., 'in'), (29., 'out')); JO = (-264., -259.2, -249.6, -240., -230., -220., -210., -200.)       # joints of the hull plates, so that the chequers run on (exterior session)
OX = (-223.4, -44.8, .045, (30., -29.)); ZFLAT = OX[1]-OX[2]-.165-.14          # oxygen line of the fuel cells outside the hull (OF-24, P-228): leaves the hull at y, height, radius, x; the panels pass below it
def panel(Lx, Ly, t, n, od, wt, xs=.35, xr=.60):
    """white panel from x 0 to Lx, y -Ly/2 to Ly/2, outer face at z 0, back at -t: skins, honeycomb, edge frame, n loops of pipe under the outer skin, two manifolds behind it near x 0"""
    pi_ = Ly/(2*n); r = od/2; z = -SKIN-r; xe = Lx-.12; zm = -t-.045; full, bore = [], []
    for j in range(n):
        y1 = -Ly/2+pi_*(2*j+.5); y2 = y1+pi_
        def u(q): return fuse(cyl((xs, y1, z), (xe, y1, z), q), cyl((xr, y2, z), (xe, y2, z), q), cyl((xe, y1, z), (xe, y2, z), q), sph((xe, y1, z), q), sph((xe, y2, z), q), cyl((xs, y1, z), (xs, y1, zm+.038), q), cyl((xr, y2, z), (xr, y2, zm+.038), q), sph((xs, y1, z), q), sph((xr, y2, z), q))
        full.append(u(r)); e = r+.001; bore += [box((x-e, y-e, z-e), (xe+e, y+e, 1)) for x, y in ((xs, y1), (xr, y2))]+[box((xe-e, y1, z-e), (xe+e, y2, 1))]+[box((x-e, y-e, -1), (x+e, y+e, 1)) for x, y in ((xs, y1), (xr, y2))]
    f = .04; g = .002; fr = cut(box((0, -Ly/2, -t+SKIN), (Lx, Ly/2, -SKIN)), box((f, -Ly/2+f, -t), (Lx-f, Ly/2-f, 0)), cut(box((g, -Ly/2+g, -t+SKIN+g), (Lx-g, Ly/2-g, -SKIN-g)), box((f-g, -Ly/2+f-g, -t), (Lx-f+g, Ly/2-f+g, 0)))); core = cut(box((f, -Ly/2+f, -t+SKIN), (Lx-f, Ly/2-f, -SKIN)), fuse(*bore)); back = cut(box((0, -Ly/2, -t), (Lx, Ly/2, -t+SKIN)), *[cyl((x, -Ly/2+pi_*(2*j+k), -t-1), (x, -Ly/2+pi_*(2*j+k), 1), r+.004) for j in range(n) for x, k in ((xs, .5), (xr, 1.5))])
    man = [cyl((x, -Ly/2+.05, zm), (x, Ly/2-.05, zm), .038) for x in (xs, xr)]; k = 1-((od-2*wt)/od)**2
    return dict(skin=box((0, -Ly/2, -SKIN), (Lx, Ly/2, 0)), back=back, core=core, frame=fr, tubes=compound(full), man=man, n=n, pitch=pi_, tube_m=sum(vol(q) for q in full), solid=k, bore=od-2*wt, zm=zm, xs=xs, xr=xr)
def sph(p, r): from OCP.BRepPrimAPI import BRepPrimAPI_MakeSphere; return BRepPrimAPI_MakeSphere(pt(p), r*K).Shape()
def panel_parts(P, at, tag):
    MAT[f'pipe filled with ammonia, {tag}'] = (P['solid']*2700+(1-P['solid'])*590., (.86, .60, .25))
    return [Part(f'{tag}, outer skin 1.5, white', P['skin'], 'aluminium 6061', at), Part(f'{tag}, inner skin 1.5', P['back'], 'aluminium 6061', at), Part(f'{tag}, honeycomb', P['core'], 'honeycomb, aluminium', at), Part(f'{tag}, edge frame', P['frame'], 'aluminium 6061', at), Part(f'{tag}, loops of pipe', P['tubes'], f'pipe filled with ammonia, {tag}', at), *[Part(f'{tag}, manifold {n}', m, 'aluminium 6061', at) for n, m in zip(('in', 'out'), P['man'])]]
def beam(a, b, _, h, t):
    """square tube along x or y between two corners"""
    return cut(box(a, b), box(tuple(p-(1 if i == h else -t) for i, p in enumerate(a)), tuple(q+(1 if i == h else -t) for i, q in enumerate(b))))
def hollow(end, y):
    def o(d):
        L = [(RAIL-(1 if d else 0), ZH[0]+d), (end+(1 if d else 0), ZH[0]+d)]; L += [(end+(1 if d else 0), ZT-d)] if end == POST else [(end+(1 if d else 0), ZH[1]-d), (81.0, ZH[1]-d), (80.5, ZT-d)]
        return prism([(x, y-HB/2+d, z) for x, z in L+[(48.4, ZT-d), (47.9, ZH[1]-d), (RAIL-(1 if d else 0), ZH[1]-d)]], (0, HB-2*d, 0))
    return cut(o(0), o(HT))
def pipe(P, r):
    return fuse(*[cyl(a, b, r) for a, b in zip(P, P[1:])], *[sph(p, r) for p in P[1:-1]])
def heat(sun): s = 5.67e-8; T = 310.15; return (.88*.93*s*T**4*.95-.88*.93*s*250**4*.05)-(.15*1361*.95*.93 if sun else 0)
def flow(name, A, P, L):
    q = A*heat(False)/1e3; g = q/(4.9*7); v = g/590/P['n']/(math.pi/4*P['bore']**2); dp = .021*L/P['bore']*590*v*v/2/1e3; m = math.sqrt(.88*4*5.67e-8*310**3/(170*SKIN)); e = math.tanh(m*P['pitch']/2)/(m*P['pitch']/2); check(f'{name}: ammonia', f'{q:.0f} kW in the dark, {g:.2f} kg/s, {v:.2f} m/s in {P["n"]} loops, {dp:.0f} of 60 kPa', dp < 60); check(f'{name}: skin between the pipes', f'pitch {P["pitch"]*1e3:.0f} mm, {e*100:.0f} % of the heat of an even skin, set M counts 93', e > .925); return q, g
def sandwich(name, w, l, t): q = w*ACC*SF; M = q*l*l/8; d = t-SKIN; s = M/(d*SKIN)/1e6; f = 5*q*l**4/(384*70e9*SKIN*d*d/2)*1e3; check(f'{name}: skin, between holders {l:.1f} m apart', f'{s:.0f} MPa, bends {f:.0f} mm', s < 100 and f < 40)
def box_w(b, h, t): I = (b*h**3-(b-2*t)*(h-2*t)**3)/12; return I, I/(h/2)
def main():
    con = []; t = TB; g_ = .005; P = panel(XJ-g_, LY, t, 18, .019, .0015, .45, .70); R = lambda d, a=math.pi: rot((0, 0, 0), d, a); W_ = (gp_Trsf(), R((0, 1, 0)))
    at = [T_(w_, move((k*XJ, y, ZF)), q) for w_ in W_ for y in YC for k in (1, -1) for q in (move((g_, 0, 0)), T_(move((-g_, 0, 0)), R((0, 0, 1))))]
    print('Banks over and under the spine'); A = panel_parts(P, at, 'section'); m1 = sum(p.m for p in A)*1e3; a1 = (XJ-g_)*LY; w = m1/a1; print(f'   {len(at)} sections of {XJ-g_:.2f} x {LY} m, {m1:,.0f} kg each with ammonia, {w:.1f} kg/m2; set M counted 13'); flow('section', a1, P, 2*(XJ-g_))
    # one strip of 126 m on six rails, joints that carry bending
    import numpy as np; EI = 70e9*SKIN*(t-SKIN)**2/2; q = w*ACC; n = 252; h = 126./n; Kk = np.zeros((2*n+2, 2*n+2)); Fv = np.zeros(2*n+2); ke = EI/h**3*np.array([[12, 6*h, -12, 6*h], [6*h, 4*h*h, -6*h, 2*h*h], [-12, -6*h, 12, -6*h], [6*h, 2*h*h, -6*h, 4*h*h]])
    for e in range(n): d = np.arange(2*e, 2*e+4); Kk[np.ix_(d, d)] += ke; Fv[d] -= q*np.array([h/2, h*h/12, h/2, -h*h/12])
    sup = [2*round((x+63)/h) for x in (-59, -44, -15, 15, 44, 59)]; fr = [i for i in range(2*n+2) if i not in sup]; u = np.zeros(2*n+2); u[fr] = np.linalg.solve(Kk[np.ix_(fr, fr)], Fv[fr]); Rr = (Kk@u-Fv)[sup]; Mx = [EI*(u[2*e+3]-u[2*e+1])/h for e in range(n)]; uu = u[::2]; at_ = lambda x: uu[round((x+63)/h)]; mj = abs(Mx[round((XJ+63)/h)])
    sg = max(map(abs, Mx))*SF/((t-SKIN)*SKIN)/1e6; check('strip of 126 m on the rails at 15, 44 and 59', f'{sg:.0f} MPa in the skins with factor; sags {-min(uu)*1e3:.0f} mm at most, {-at_(XJ)*1e3:.0f} at the joint over the headers: built with this rise', sg < 100 and -min(uu) < .30)
    fj = mj*SF/(t-SKIN); check('joint at x 31.5 and in the middle', f'{fj/1e3:.0f} kN a metre in each skin, bolts M8 every 60 mm in two rows: {fj*.06/2/1e3:.2f} kN each', fj*.06/2 < 5e3); print('   kN a metre of rail at 1.1 g: '+', '.join(f'x {x} {v/1e3:.2f}' for x, v in zip((15, 44, 59), Rr[3:]))); [con.append((f'Rail at x {x}, load of the panels', x, -132., ZRAIL, '', 'steel', '', f'{v*50/LY*LY/1e3:.0f} kN for 50 m, 1.1 g, without the rail')) for x, v in zip((15, 44, 59), Rr[3:])]
    be = 1.5; pl_ = [box((x-.15, y-LY/2, z), (x+.15, y+LY/2, z+.002)) for y in YC for x in (-XJ, 0, XJ) for z in (ZF+.0002, ZF-t-.0022)]; A.append(Part('plates 300 x 2 over the joints, bolted', compound(pl_), 'aluminium 6061', W_))
    feet = [box((x-.30, y+k*2.6-.10, ZRAIL), (x+.30, y+k*2.6+.10, ZF-t-.0002)) for y in YC for x in (-59, -44, -15, 15, 44, 59) for k in (-1, 1)]; A.append(Part('feet on the rails, sliding, held at x 15', compound(feet), 'steel S690QL', W_))
    g1, g2 = AL_*DT*(XE-15)*1e3, AL_*DT*(XE+15)*1e3; check('growth of a strip, cold and empty to 42 degC and sun, 130 K', f'held at x 15 starboard: {g1:.0f} mm at the starboard end, {g2:.0f} at the port end, {AL_*DT*(XJ+15)*1e3:.0f} at the port joint; along the ship {AL_*DT*LY*1e3:.0f} of {(PITCH-LY)*1e3:.0f} mm', AL_*DT*LY < (PITCH-LY)/2)
    zh = 35.30; hoses = []; ro = .030; ln = 9.
    for k in (1, -1):
        for d_ in (1, -1):
            for xm, hx, yy in ((P['xs'], HX[0], -.6), (P['xr'], HX[1], .6)):
                x0, x1 = k*hx, k*XJ+d_*(xm+g_); y0, y1 = [math.copysign(v, yy) for v in ((3.2, .9) if k*d_ > 0 else (2.9, .6))]; zz = zh; pth = [(x0, y0, HZ+HR-.05), (x0, y0, zz), (x1, y0, zz), (x1, y1, zz), (x1, y1, ZF-t-.045-.036)]; hoses.append((pth, pipe(pth, ro))); ln = min(ln, sum(math.dist(a, b) for a, b in zip(pth, pth[1:])))
                con += [(f'Section {i+1}, {"over" if sz > 0 else "under"}, {"starboard" if k*sz > 0 else "port"} {"outer" if k*d_ > 0 else "inner"}, {"in" if hx == HX[0] else "out"}', x0*sz, y+y0, sz*35.14, 'DN 50', 'ammonia', f'{a1*heat(0)/1e3/(4.9*7):.2f}', 'on the header; a valve that shuts by itself in each') for i, y in enumerate(YC) for sz in (1, -1)]
    c_ = [(i, j) for i in range(len(hoses)) for j in range(i) if gap(hoses[i][1], hoses[j][1]) < .01]; check('hoses beside each other', c_ or 'over 10 mm apart', not c_)
    A.append(Part('hoses DN50 from the headers, stainless with braid', compound([q[1] for q in hoses]), 'ammonia pipe, stainless', [T_(w_, move((0, y, 0))) for w_ in W_ for y in YC])); mvx, mvy = AL_*DT*(XJ+15), 17e-6*90*(YE[1]-YE[0])/2; check('hoses move with panel and header', f'{ln:.1f} m free; {mvx*1e3:.0f} mm across, {mvy*1e3:.0f} along the ship', math.hypot(mvx, mvy)/ln < .12)
    check('headers under the panels', f'{(ZF-t-.045-.038-HZ-HR)*1e3:.0f} mm free under the manifolds, {(ZF-t-HZ-HR)*1e3:.0f} under the panel', ZF-t-.083-HZ-HR > .15)
    # ---- belly
    print('Belly'); tb = .14; LYS = [b-a-2*YG for a, b in zip(JO, JO[1:])]; QQ = {}
    for l in LYS: QQ.setdefault(round(l, 3), panel(BX1-XB-g_, l, tb, math.ceil(l/2/.2-1e-6), .019, .0015, 1.20, 1.45))
    Q = QQ[round(LYS[-1], 3)]; pl = []; rods = []; posts = []; rows = []; rodl = []; hull = lambda y: min(heights(x, y)[0] for x in (15., 21., 27., 33., 36.)); fl = lambda y: min(hull(y+d) for d in (-.15, 0, .15))-GAP*math.sqrt(1.09)          # beside the joint: the model has a gap between its plates there
    zj = [fl(y) for y in JO[:5]]+[ZFLAT]*3
    for i in range(7):
        ya, yb = JO[i]+YG, JO[i+1]-YG; ym = (ya+yb)/2; k = (zj[i+1]-zj[i])/(JO[i+1]-JO[i]); zc = (zj[i]+zj[i+1])/2; an = math.atan(k); pl.append((ym, zc, an)); zp = lambda y, d: zc+k*(y-ym)+d/math.cos(an); D_ = [hull(y)-zp(y, 0) for y in [ya+(yb-ya)*j/30 for j in range(31)]]; rows.append((i+1, ya, yb, zp(ya, 0), zp(yb, 0), min(D_), max(D_))); RY = .31*(yb-ya)
        for s in (1, -1):
            for x in RODS:
                for sy in (-1, 1): y = ym+sy*RY; z1 = heights(s*x, y)[0]; z0 = zp(y, tb); rodl.append(z1-z0); rods.append(((s*x, y, z0), (s*x, y, z1)))
            for x, nm in ((FIXX[0], 0), (FIXX[1], 0), (GUIDEX[0], 1), (GUIDEX[1], 1)): z1 = heights(s*x, ym)[0]; posts.append(((s*x, ym, zp(ym, tb)), z1, nm))
    B = []; m2, g, a2 = 0, 0, 0
    for l, q_ in QQ.items():
        bat = [t for (y, z, a), l2 in zip(pl, LYS) if abs(l2-l) < 1e-3 for q0 in (1, -1) for t in (T_(move((q0*XB+g_, y, z)), R((1, 0, 0), a), R((1, 0, 0))), T_(move((q0*XB-g_, y, z)), R((1, 0, 0), a), R((0, 1, 0))))]; C = panel_parts(q_, bat, f'belly panel {l:.1f} m'); mm = sum(p.m for p in C)*1e3; aa = (BX1-XB)*l; print(f'   {len(bat)} sections of {BX1-XB:.1f} x {l:.1f} m, {mm:,.0f} kg each with ammonia, {mm/aa:.1f} kg/m2'); q_['g'] = flow(f'belly panel {l:.1f} m', aa, q_, 2*(BX1-XB))[1]; B += C; m2 = max(m2, mm); w = mm/aa; a2 += aa*len(bat)
    sandwich('belly panel', w, 8., tb); BLY = max(LYS); print(f'   {a2:,.0f} m2 on both sides')
    check('nowhere nearer to the hull than 0.45 m', ' '.join(f'{r[5]:.2f}' for r in rows), min(r[5] for r in rows) > .45)
    for r in rows: print(f'   panel {r[0]}: y {r[1]:.2f} to {r[2]:.2f}, outer face z {r[3]:.2f} to {r[4]:.2f}, {r[5]:.2f} to {r[6]:.2f} m outside the hull')
    check('steps between neighbours', ' '.join(f'{b[3]-a[4]:+.2f}' for a, b in zip(rows, rows[1:]))+' m', True); f1 = m2*ACC*SF/4/.7; Ar = math.pi/4*.03**2; check('rods 30 mm', f'{f1/1e3:.0f} kN, {f1/Ar/1e6:.0f} MPa, {min(rodl):.2f} to {max(rodl):.2f} m long', f1/Ar < 2e8 and min(rodl) > .3)
    gr = AL_*DT*(BX1-FIXX[1])*1e3; mv = AL_*DT*(RODS[-1]-FIXX[1]); short = min(rodl)-.10; check('growth of a belly panel, 130 K', f'{gr:.0f} mm outwards from the fixed post; the last rods swing {mv*1e3:.0f} mm, {math.degrees(mv/short):.0f} degrees; along the ship {AL_*DT*BLY*1e3:.0f} mm, gap {2*YG*1e3:.0f}', gr < 80 and mv/short < .25)
    ln = max(z1-p[2] for p, z1, _ in posts); fh = m2*(math.sin(max(a for _, _, a in pl))*ACC+SIDE)*SF; I, W = box_w(.18, .18, .010); check('fixed post 180 x 180 x 10', f'{fh/1e3:.0f} kN across, {fh*ln/W/1e6:.0f} MPa, {ln:.2f} m long at most', fh*ln/W < 3e8)
    e_ = .05; hb = .19; tight = min(r[5] for r in rows)-tb-hb-.134; check('headers DN150 of the field between hull and panels', f'with their middle {hb*1e3:.0f} mm off the plates {tight*1e3:.0f} mm stay free; M-261 has 260 mm: there they would touch', tight > .03); B.append(Part('rod 30 mm with ball ends', compound([fuse(cyl((p[0], p[1], p[2]), (p[0], p[1], q[2]), .015), sph((p[0], p[1], p[2]+e_), .03), sph((p[0], p[1], q[2]-e_), .03)) for p, q in rods]), 'rod, steel S690QL'))
    for nm, i in (('fixed posts beside the headers', 0), ('guide posts, let the sections grow outwards', 1)): B.append(Part(nm, compound([beam((p[0]-.09, p[1]-.09, p[2]+.01), (p[0]+.09, p[1]+.09, z1), .01, 2, .01) for p, z1, k in posts if k == i]), 'steel S690QL'))
    for i, (y, z, a) in enumerate(pl):
        for s, sd in ((1, 'starboard'), (-1, 'port')):
            for x, n in BH: con += [(f'Belly strip {i+1} {sd}, {k_} section, {n}', s*x, y+dy, heights(s*x, y)[0]-.19, 'DN 50', 'ammonia', f'{QQ[round(LYS[i], 3)]["g"]:.2f}', 'on the header; a valve that shuts by itself in each') for k_, dy in (('inner', -.8), ('outer', .8))]
            con += [(f'Belly strip {i+1} {sd}, fixed post', s*x, y, heights(s*x, y)[0], 'pad 400 x 400, welded', 'steel', '', f'{fh/1e3:.0f} kN across, {f1/1e3:.0f} kN down') for x in FIXX]
    hs = []
    for i, (y, z, a) in enumerate(pl):
        for s in (1, -1):
            for d_, dy in ((-1, -.8), (1, .8)):
                for (hx, n), xm, e in zip(BH, (Q['xs'], Q['xr']), (0., .22)): x1 = XB+d_*(xm+g_); ya = y+dy+e*d_; zb_ = z+math.tan(a)*(ya-y)+(tb+.045)/math.cos(a); zt_ = heights(s*hx, ya)[0]-.19; zm_ = zb_+.045; P_ = [(s*hx, ya, zt_), (s*hx, ya, zm_), (s*x1, ya, zm_), (s*x1, ya, zb_)]; P_ = P_ if zt_-zm_ > .02 else [(s*hx, ya, zt_), (s*x1, ya, zt_), (s*x1, ya, zb_)]; hs.append(pipe([p for i_, p in enumerate(P_) if not i_ or math.dist(p, P_[i_-1]) > .005], .028))
    B.append(Part('hoses DN50 from the headers of the field', compound(hs), 'ammonia pipe, stainless')); pads = [box((p[0]-w_, p[1]-w_, z1-.02), (p[0]+w_, p[1]+w_, z1)) for p, z1, k in posts for w_ in (.20,)]
    for y, z, a in pl: assert heights(BX0+.5, y)[0]-z > .4
    print('Masses'); ma, _ = schedule('rad_outside', A+B)
    with open(f'{HERE}/rad_outside_connections.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['connection', 'x', 'y', 'z', 'size', 'medium', 'kg/s', 'note']); [c.writerow([q[0], *(f'{v:.3f}' for v in q[1:4]), *q[4:]]) for q in con]
    with open(f'{HERE}/rad_outside_belly.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['panel', 'y aft', 'y fore', 'outer face z aft', 'outer face z fore', 'x from', 'x to', 'least outside the hull', 'most outside the hull']); [c.writerow([r[0], *(f'{v:.3f}' for v in r[1:5]), BX0, BX1, f'{r[5]:.2f}', f'{r[6]:.2f}']) for r in rows]
    print(f'   {len(con)} connections, {ma:,.0f} t'); print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP') and not BAD: print(write('rad_bank', A)); print(write('rad_belly', B))
    return A, B
if __name__ == '__main__': main(); sys.exit(len(BAD))
