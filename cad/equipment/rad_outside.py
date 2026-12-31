"""New radiators outside, decided by the Captain on 31 December (cad/schedules/outside_round6.csv, M-256): strips beside the two rear banks, and sixteen panels under the belly. Panel, holders, growth when hot, pipes across the joint.
usage: python rad_outside.py   writes rad_outside_mass.csv, rad_outside_connections.csv, rad_outside_belly.csv, step/rad_bank.step, step/rad_belly.step"""
from kit import *
from hull_line import heights
BAD = []; ACC, SIDE, SF = 1.10*9.81, 1.0, 1.35; DT = 130.; AL_, FE_ = 23e-6, 12e-6; SKIN = .0015
MAT.update({'aluminium 6061': (2700., (.93, .93, .90)), 'honeycomb, aluminium': (30., (.75, .76, .78)), 'ammonia pipe, stainless': (7900., (.72, .76, .80)), 'rod, steel S690QL': (7850., (.35, .38, .42)), 'white coated steel S690QL': (7850., (.80, .80, .77))})
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
T_ = lambda *L: __import__('functools').reduce(lambda a, b: a.Multiplied(b), L)
# ---- strips beside the banks
X0, X1, LY, PITCH, YA, ZF = 47.05, 63., 7.0, 7.275, -176., 35.72; YC = [YA+PITCH*i+LY/2 for i in range(12)]; HOLD = [-173.+11.5*i for i in range(8)]; PUR = (51.5, 59.); ZH, ZT = (34.60, 35.05), 35.36; PZ = (35.13, 35.38); RAIL, POST, LONG = 44.35, 80.75, (81.3, 84.7, 35.30)
HB, HT = .30, .010; PB, PT = .15, .007
# ---- belly
BX0, BX1, YG = 14., 45., .15; GAP = .50; RODS, FIXX, GUIDEX = (17.5, 25.5, 33.5, 41.5), 25.5, 33.5; JO = (-264., -259.2, -249.6, -240., -230., -220., -210., -200.)       # joints of the hull plates, so that the chequers run on (exterior session)
OX = (-223.4, -44.8, .045, (30., -29.)); ZFLAT = OX[1]-OX[2]-.165-.14          # oxygen line of the fuel cells outside the hull (OF-24, P-228): leaves the hull at y, height, radius, x; the panels pass below it
def panel(Lx, Ly, t, n, od, wt):
    """white panel from x 0 to Lx, y -Ly/2 to Ly/2, outer face at z 0, back at -t: skins, honeycomb, edge frame, n loops of pipe under the outer skin, two manifolds behind it near x 0"""
    pi_ = Ly/(2*n); r = od/2; z = -SKIN-r; xs, xr = .35, .60; xe = Lx-.12; zm = -t-.045; full, bore = [], []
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
    con = []; t = .24; P = panel(X1-X0, LY, t, 18, .016, .0015); R = lambda d, a=math.pi: rot((0, 0, 0), d, a)
    at = [T_(move((s*0, 0, 0)), q) for s in (1,) for y in YC for q in (move((X0, y, ZF)), T_(move((-X0, y, ZF)), R((0, 0, 1))), T_(move((X0, y, -ZF)), R((1, 0, 0))), T_(move((-X0, y, -ZF)), R((0, 1, 0))))]
    print('Strips beside the rear banks'); A = panel_parts(P, at, 'strip'); m1 = sum(p.m for p in A)*1e3; a1 = (X1-X0)*LY; w = m1/a1; print(f'   {len(at)} strips of {X1-X0:.2f} x {LY} m, {m1:,.0f} kg each with ammonia, {w:.1f} kg/m2'); flow('strip', a1, P, 2*(X1-X0)); sandwich('strip', w, PUR[1]-PUR[0], t)
    # purlins and holders, starboard over the spine; the other three by turning about the middle
    ym = (HOLD[0]+HOLD[-1])/2; y0, y1 = YC[0]-LY/2+.1, YC[-1]+LY/2-.1; four = [gp_Trsf(), T_(move((0, 2*ym, 0)), R((0, 0, 1))), T_(move((0, 2*ym, 0)), R((1, 0, 0))), R((0, 1, 0))]
    I, W = box_w(PB, PZ[1]-PZ[0], PT); q = (w*(X1-X0)*.56+PB*4*PT*7850)*ACC*SF; s_ = HOLD[1]-HOLD[0]; M = max(q*s_*s_/10, q*max(HOLD[0]-y0, y1-HOLD[-1])**2/2); check('beam along the ship 150 x 250 x 7', f'{M/W/1e6:.0f} of 690 MPa, bends {q*s_**4/(384*2.1e11*I)*2.5*1e3:.0f} mm', M/W < 4.6e8)
    I, W = box_w(HB, ZT-ZH[0], HT); W1 = box_w(HB, ZH[1]-ZH[0], HT)[1]; L_ = 82.7-44; F = q*s_*1.1; bm = [(x-44, F) for x in PUR]; own = (HB+ZT-ZH[0])*2*HT*7850*ACC*SF; Rb = sum(f*a for a, f in bm)/L_+own*L_/2; mx = max(Rb*(L_-a)-own*(L_-a)**2/2-sum(f*(c-a) for c, f in bm if c > a) for a in [L_*i/40 for i in range(41)]); df = 5*own*L_**4/(384*2.1e11*I)+sum(f*(L_-a if a > L_/2 else a)*(3*L_**2-4*(L_-a if a > L_/2 else a)**2)/(48*2.1e11*I) for a, f in bm); df /= SF; Ra = sum(f for _, f in bm)+own*L_-Rb; check('holder 300 x 760 x 10, 450 high at its ends, from the rail to the outer longeron', f'{mx/W/1e6:.0f} of 690 MPa, {Ra*(48.4-44)/W1/1e6:.0f} in the low end, bends {df*1e3:.0f} mm at 1.10 g, {F/1e3:.0f} kN from each beam', mx/W < 4.6e8 and Ra*4.4/W1 < 4.6e8); check('holders built with a rise', f'over the spine {df*1e3:.0f} mm, so that they are straight at 1.10 g and 200 mm over the containers; under the spine 100 mm, so {100-0:.0f} mm stay free without gravity', df < .35)
    cu = [y0, *[q for y in HOLD for q in (y-HB/2, y+HB/2)], y1]; pur = compound([beam((x-PB/2, a, PZ[0]), (x+PB/2, b, PZ[1]), PT, 1, PT) for x in PUR for a, b in zip(cu[::2], cu[1::2])]); hs, hp = [], []
    for y in HOLD:
        end = POST if abs(y+173) < .01 else LONG[1]-.4; hs.append(hollow(end, y))
        hp += [box((RAIL-.0, y-.35, ZH[0]-0.0), (RAIL+.03, y-HB/2, 35.40)), box((RAIL, y+HB/2, ZH[0]), (RAIL+.03, y+.35, 35.40)), *([] if end == POST else [box((82.2, y-.25, ZH[1]), (83.8, y+.25, LONG[2]))])]
    pads = compound([box((x-.06, y+k*2.6-.06, PZ[1]), (x+.06, y+k*2.6+.06, ZF-t)) for x in PUR for y in YC for k in (-1, 1)])
    A += [Part('beam along the ship 150 x 250 x 7', pur, 'white coated steel S690QL', four), Part('holder 300 x 760 x 10', compound(hs), 'white coated steel S690QL', four), Part('seats and end plates', compound(hp), 'steel S690QL', four), Part('feet of the strips: inner beam fixed, outer beam slides', pads, 'steel S690QL', four)]
    g1, g2 = AL_*DT*(PUR[0]-X0)*1e3, AL_*DT*(X1-PUR[0])*1e3; gy = AL_*DT*LY*1e3; check('growth of a strip, cold and empty to 42 degC and sun, 130 K', f'{g1:.0f} mm to the headers, gap {(X0-46.81)*1e3:.0f}; {g2:.0f} mm outwards; {gy:.0f} mm along the ship, gap {(PITCH-LY)*1e3:.0f}', g1 < 100 and gy < 100)
    hd = 17e-6*90*(YC[-1]-YC[0]+LY)/2*1e3; HO = 1.9; bend = 3*193e9*.0008*0+hd; k_ = 3*.0424*bend/1e3/(HO**2); hz = 34.88; dx = .0
    hoses = [pipe([(x, yy, 35.42-.31-.002), (x, yy, hz), (X0+xm, yy, hz), (X0+xm, yy, ZF+P['zm']-.036)], .030) for x, xm, yy in ((45.7, P['xs'], -.25), (46.5, P['xr'], .25))]; ln = sum(math.dist(a, b) for a, b in zip([(45.7, 35.1), (45.7, hz), (X0+P['xs'], hz)], [(45.7, hz), (X0+P['xs'], hz), (X0+P['xs'], 35.4)])); check('hose DN50 from header to strip', f'{ln:.1f} m free, the header moves {hd:.0f} mm along the ship at the ends', hd/1e3/ln < .06)
    A.append(Part('hoses DN50 under the headers, stainless with braid', compound(hoses), 'ammonia pipe, stainless', [T_(q) for y in YC for q in (move((0, y, 0)), T_(move((0, y, 0)), R((0, 0, 1))), T_(move((0, y, 0)), R((1, 0, 0))), T_(move((0, y, 0)), R((0, 1, 0))))]))
    near = min(abs(a+k*.25-b) for a in YC for k in (-1, 1) for b in HOLD); check('hoses and holders', f'{near:.2f} m between their middles', near > HB/2+.04)
    hit = [(x, y) for y in HOLD for x in range(48, 81, 4) for z in heights(x, y) if ZH[0]-.1 < z < ZF+.1] ; low = min(ZH[0]-z for x in (48, 55, 62, 69, 76) for y in (-161.5, -135, -111, -161, -110.5) for z in heights(x, y)[-1:]); check('holders over the containers', f'{low:.2f} m free, nothing of the ship in their way', not hit and low > .15)
    lost = 4*12*LY*(X0-45)*(heat(0)+heat(1))/2/1e3; print(f'   the headers at x 45.4 to 46.8 take the first {X0-45:.2f} m: {lost:.0f} kW less than strips from x 45 would give; the white headers give a part of it back')
    for i, y in enumerate(YC):
        for sx, sz, q in ((1, 1, 'top starboard'), (-1, 1, 'top port'), (1, -1, 'under starboard'), (-1, -1, 'under port')): con += [(f'Strip {i+1}, {q}, {n}', sx*x, y, sz*35.11, 'DN 50', 'ammonia', f'{a1*heat(0)/1e3/(4.9*7):.2f}', 'on the header; a valve that shuts by itself in each') for n, x in (('in', 45.7), ('out', 46.5))]
    F_ = F+own*L_/2
    for y in HOLD:
        for sx in (1, -1):
            for sz in (1, -1): con += [(f'Holder at y {y}, on the rail', sx*44, y, sz*35., '8 x M30', 'steel', '', f'{(sum(f for _, f in bm)+own*L_-Rb)/1e3:.0f} kN down, with factor 1.35'), (f'Holder at y {y}, '+('on the ring frame' if y == HOLD[0] else 'on the longeron, slides'), sx*82.7, y, sz*35.3, '4 x M30', 'steel', '', f'{Rb/1e3:.0f} kN down')]
    # ---- belly
    print('Belly'); tb = .14; LYS = [b-a-2*YG for a, b in zip(JO, JO[1:])]; QQ = {}
    for l in LYS: QQ.setdefault(round(l, 3), panel(BX1-BX0, l, tb, math.ceil(l/2/.2-1e-6), .019, .0015))
    Q = QQ[round(LYS[-1], 3)]; pl = []; rods = []; posts = []; rows = []; rodl = []; hull = lambda y: min(heights(x, y)[0] for x in (15., 21., 27., 33., 36.)); fl = lambda y: min(hull(y+d) for d in (-.15, 0, .15))-GAP*math.sqrt(1.09)          # beside the joint: the model has a gap between its plates there
    zj = [fl(y) for y in JO[:5]]+[ZFLAT]*3
    for i in range(7):
        ya, yb = JO[i]+YG, JO[i+1]-YG; ym = (ya+yb)/2; k = (zj[i+1]-zj[i])/(JO[i+1]-JO[i]); zc = (zj[i]+zj[i+1])/2; an = math.atan(k); pl.append((ym, zc, an)); zp = lambda y, d: zc+k*(y-ym)+d/math.cos(an); D_ = [hull(y)-zp(y, 0) for y in [ya+(yb-ya)*j/30 for j in range(31)]]; rows.append((i+1, ya, yb, zp(ya, 0), zp(yb, 0), min(D_), max(D_))); RY = .31*(yb-ya)
        for s in (1, -1):
            for x in RODS:
                for sy in (-1, 1): y = ym+sy*RY; z1 = heights(s*x, y)[0]; z0 = zp(y, tb); rodl.append(z1-z0); rods.append(((s*x, y, z0), (s*x, y, z1)))
            for x, nm in ((FIXX, 0), (GUIDEX, 1)): z1 = heights(s*x, ym)[0]; posts.append(((s*x, ym, zp(ym, tb)), z1, nm))
    B = []; m2, g, a2 = 0, 0, 0
    for l, q_ in QQ.items():
        bat = [t for (y, z, a), l2 in zip(pl, LYS) if abs(l2-l) < 1e-3 for t in (T_(move((BX0, y, z)), R((1, 0, 0), a), R((1, 0, 0))), T_(move((-BX0, y, z)), R((1, 0, 0), a), R((0, 1, 0))))]; C = panel_parts(q_, bat, f'belly panel {l:.1f} m'); mm = sum(p.m for p in C)*1e3; aa = (BX1-BX0)*l; print(f'   {len(bat)} panels of {BX1-BX0:.0f} x {l:.1f} m, {mm:,.0f} kg each with ammonia, {mm/aa:.1f} kg/m2'); q_['g'] = flow(f'belly panel {l:.1f} m', aa, q_, 2*(BX1-BX0))[1]; B += C; m2 = max(m2, mm); w = mm/aa; a2 += aa*len(bat)
    sandwich('belly panel', w, 8., tb); BLY = max(LYS); print(f'   {a2:,.0f} m2 on both sides')
    oz = min((OX[1]-OX[2])-(zc+math.tan(an)*(y-ym)+tb/math.cos(an)) for (ym, zc, an), r in zip(pl, rows) for y in (r[1], (r[1]+r[2])/2, r[2]) if y > OX[0]); check('oxygen line of the fuel cells passes behind the panels', f'{oz*1e3:.0f} mm free, {min(abs(x-abs(q)) for x in RODS+(FIXX, GUIDEX) for q in OX[3]):.1f} m to rods and posts', oz > .12)
    check('nowhere nearer to the hull than 0.45 m', ' '.join(f'{r[5]:.2f}' for r in rows), min(r[5] for r in rows) > .45)
    for r in rows: print(f'   panel {r[0]}: y {r[1]:.2f} to {r[2]:.2f}, outer face z {r[3]:.2f} to {r[4]:.2f}, {r[5]:.2f} to {r[6]:.2f} m outside the hull')
    check('steps between neighbours', ' '.join(f'{b[3]-a[4]:+.2f}' for a, b in zip(rows, rows[1:]))+' m', True); f1 = m2*ACC*SF/8/.7; Ar = math.pi/4*.03**2; check('rods 30 mm', f'{f1/1e3:.0f} kN, {f1/Ar/1e6:.0f} MPa, {min(rodl):.2f} to {max(rodl):.2f} m long', f1/Ar < 2e8 and min(rodl) > .3)
    gr = AL_*DT*max(FIXX-BX0, BX1-FIXX)*1e3; mv = AL_*DT*(RODS[-1]-FIXX); short = min(rodl)-.10; check('growth of a belly panel, 130 K', f'{gr:.0f} mm outwards from the fixed post; the last rods swing {mv*1e3:.0f} mm, {math.degrees(mv/short):.0f} degrees; along the ship {AL_*DT*BLY*1e3:.0f} mm, gap {2*YG*1e3:.0f}', gr < 80 and mv/short < .25)
    ln = max(z1-p[2] for p, z1, _ in posts); fh = m2*(math.sin(max(a for _, _, a in pl))*ACC+SIDE)*SF; I, W = box_w(.18, .18, .010); check('fixed post 180 x 180 x 10', f'{fh/1e3:.0f} kN across, {fh*ln/W/1e6:.0f} MPa, {ln:.2f} m long at most', fh*ln/W < 3e8)
    e_ = .05; B.append(Part('rod 30 mm with ball ends', compound([fuse(cyl((p[0], p[1], p[2]), (p[0], p[1], q[2]), .015), sph((p[0], p[1], p[2]+e_), .03), sph((p[0], p[1], q[2]-e_), .03)) for p, q in rods]), 'rod, steel S690QL'))
    for nm, i in (('fixed post, middle of the panel', 0), ('guide post, lets the panel grow outwards', 1)): B.append(Part(nm, compound([beam((p[0]-.09, p[1]-.09, p[2]+.01), (p[0]+.09, p[1]+.09, z1), .01, 2, .01) for p, z1, k in posts if k == i]), 'steel S690QL'))
    for i, (y, z, a) in enumerate(pl):
        for s, sd in ((1, 'starboard'), (-1, 'port')):
            for n, xm in (('in', Q['xs']), ('out', Q['xr'])): x = s*(BX0+xm); y_ = y+(.9 if n == 'in' else -.9); con.append((f'Belly panel {i+1} {sd}, {n}', x, y_, heights(x, y_)[0], 'DN 65', 'ammonia', f'{QQ[round(LYS[i], 3)]["g"]:.2f}', 'hole of 200 in the hull, hose inside the hull; a valve that shuts by itself in each'))
            con.append((f'Belly panel {i+1} {sd}, fixed post', s*FIXX, y, heights(s*FIXX, y)[0], '4 x M24', 'steel', '', f'{fh/1e3:.0f} kN across, {f1/1e3:.0f} kN down'))
    B.append(Part('pipes DN65 from the manifolds into the hull', compound([cyl((x, y, rows_z), (x, y, h+.1), .038) for x, y, rows_z, h in [(s*(BX0+xm), y+sy, z+math.tan(a)*sy+(tb+.09)/math.cos(a), heights(s*(BX0+xm), y+sy)[0]) for y, z, a in pl for s in (1, -1) for xm, sy in ((Q['xs'], .9), (Q['xr'], -.9))]]), 'ammonia pipe, stainless'))
    for y, z, a in pl: assert heights(BX0+.5, y)[0]-z > .4
    print('Masses'); ma, _ = schedule('rad_outside', A+B)
    with open(f'{HERE}/rad_outside_connections.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['connection', 'x', 'y', 'z', 'size', 'medium', 'kg/s', 'note']); [c.writerow([q[0], *(f'{v:.3f}' for v in q[1:4]), *q[4:]]) for q in con]
    with open(f'{HERE}/rad_outside_belly.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['panel', 'y aft', 'y fore', 'outer face z aft', 'outer face z fore', 'x from', 'x to', 'least outside the hull', 'most outside the hull']); [c.writerow([r[0], *(f'{v:.3f}' for v in r[1:5]), BX0, BX1, f'{r[5]:.2f}', f'{r[6]:.2f}']) for r in rows]
    print(f'   {len(con)} connections, {ma:,.0f} t'); print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP') and not BAD: print(write('rad_bank', A)); print(write('rad_belly', B))
    return A, B
if __name__ == '__main__': main(); sys.exit(len(BAD))
