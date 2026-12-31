"""Gas pipes between the emergency blowers, the opening in wall SW2 and the 24 connections on the steel of each lead loop, as solids: pipes, bellows joints, stop valves, insulation, ties of the risers. Starboard; port is the mirror image.
Ways from lead_gas_route.py (lead_gas_lines.csv), joints from lead_gas_flex.py (lead_gas_flex.csv). Own first design; LIFE SAFETY, an engineer has to check it. NOT drawn: holders of the branches, drains, the pipes beyond wall SW2.
usage: [SPACE=folder-of-the-map] python lead_gas_pipes.py   (NOSTEP=1: checks only)   writes lead_gas_pipes_mass.csv, lead_gas_valves.csv, step/lead_gas_pipes.step"""
from kit import *
import numpy as np, pipes as PI, lead_gas as G, lead_gas_flex as FX, lead_gas_route as RT, lead_exchangers as X, ship
from OCP.BRepCheck import BRepCheck_Analyzer
INS = RT.INS; flows = RT.flows; JL = FX.JL; BAD = []; P9, BOARD = 'steel P91', 'microporous board'
def check(n, v, ok): print(f"   {'ok  ' if ok else 'FAIL'} {n} {v}", flush=True); ok or BAD.append(n)
un = lambda v: np.array(v, float)/np.linalg.norm(v)
def solid(W, r, D, over=0.):
    """round bar along the line; where the kernel joins the pieces to nothing at just this radius, 0.4 mm more"""
    for dr in (0., 4e-4, -4e-4):
        PI.ELB, PI.RO = 1.5*D, r+dr; s = PI.bar([np.array(p, float) for p in W], r+dr, over)
        try:
            if vol(s) > 0: return s
        except Exception: pass
    raise ValueError(f'no solid along {W}')
def perp(d): d = un(d); e = np.cross(d, (0, 0, 1.)) if abs(d[2]) < .9 else np.array((1., 0, 0)); e = un(e); return [e, -e, np.cross(d, e), -np.cross(d, e)]
def put(s, p, d, e):
    """body made along x with its top at z: x to d, z to e, origin to p"""
    d, e = un(d), un(e); y = np.cross(e, d); t = gp_Trsf(); t.SetValues(d[0], y[0], e[0], p[0]*K, d[1], y[1], e[1], p[1]*K, d[2], y[2], e[2], p[2]*K); return moved(s, t)
def valve(sz):
    ro, t = FX.SIZE[sz]; f = ro/.0699; b, fl, h = .10*f**.75, .14*f**.72, .12*f**.5; body = cut(fuse(cyl((-h, 0, 0), (h, 0, 0), b), cyl((-h, 0, 0), (-h+.035, 0, 0), fl), cyl((h-.035, 0, 0), (h, 0, 0), fl)), cyl((-1, 0, 0), (1, 0, 0), ro+.0003)); disc = moved(cyl((-.008, 0, 0), (.008, 0, 0), ro-t-.004), rot((0, 0, 0), (0, 0, 1), pi/2)); s0 = b+.25*f**.5
    return body, disc, fuse(box((-.09*f**.5, -.11*f**.5, s0), (.09*f**.5, .11*f**.5, s0+.22*f**.5)), cyl((0, 0, b+.0005), (0, 0, s0+.001), .015)), h
def ax_(P, e):
    """direction of the line at the point e on it"""
    return next(un(b-a) for a, b in zip(P, P[1:]) if np.linalg.norm(np.cross(b-a, e-a))/np.linalg.norm(b-a) < 3e-3 and -1e-3 < (e-a)@(b-a)/((b-a)@(b-a)) < 1+1e-3)
def at(P, s):
    """point and direction at s metres along a line; index of the piece"""
    for i, (a, b) in enumerate(zip(P, P[1:])):
        l = np.linalg.norm(b-a)
        if s <= l+1e-9: return a+(b-a)*s/l, (b-a)/l, i
        s -= l
def cuts(s, tools, name):
    """one cut after the other; where the kernel gives nothing back (faces that lie in each other), the same cut again with the tool 0.2 mm to the side"""
    for i, t in enumerate(tools):
        v0 = vol(s); n = cut(s, t)
        try: ok = 0 < vol(n) <= v0+1e-9
        except Exception: ok = False
        if not ok:
            n = cut(s, moved(t, move((2e-4, 2e-4, 2e-4))))
            try: ok = 0 < vol(n) <= v0+1e-9
            except Exception: ok = False
            print(f'      {name}: cut {i} of the insulation gave nothing, {"done with the tool 0.2 mm to the side" if ok else "LEFT OUT"}'); n = n if ok else s
        s = n
    return s
def build(bay):
    L = {k: [np.array(p) for p in P] for k, P in FX.lines(bay).items()}; J = {(r['line'], r['net']): [float(v) for v in r['joints at m along the line'].split()] for r in csv.DictReader(open(f'{HERE}/lead_gas_flex.csv')) if r['bay'] == bay}
    seg = [(k, a, b) for k, P in L.items() if k[2] in RT.MAINS for a, b in zip(P, P[1:])]; tie = {}; holes = {}; O = {}; VAL = []
    for k, P in L.items():                                                               # where each line ends on another
        if k[0].startswith('riser'): continue
        e = P[-1]; m = [(k2, a, b) for k2, a, b in seg if k2 != k and k2[1] == k[1] and np.linalg.norm(np.cross(b-a, e-a))/np.linalg.norm(b-a) < 3e-3 and -1e-3 < (e-a)@(b-a)/((b-a)@(b-a)) < 1+1e-3]; 
        if not m: assert any(np.linalg.norm(P2[0]-e) < 2e-3 for k2, P2 in L.items() if k2 != k), f'{bay} {k}: ends on nothing'; continue      # goes on as another line, wider
        tie[k] = m[0]; holes.setdefault(m[0][0], []).append((e, un(P[-2]-e), FX.SIZE[k[2]]))
    space = np.load(os.environ['SPACE']+f'/space_{bay}.npy') if os.environ.get('SPACE') else None; DRV = {(q[0], q[1]): np.array([float(v) for v in q[7:10]]) for q in list(csv.reader(open(f'{HERE}/lead_gas_valves.csv')))[1:]} if space is None and os.path.exists(f'{HERE}/lead_gas_valves.csv') else {}      # with SPACE=folder of the map the drives look to where most room is; without it they stay as the list has them
    from lead_gas_space import BOX, C_
    def free(p):
        if space is None: return 1.
        c = tuple(int(v) for v in np.floor((np.array(p)-BOX[bay][0])/C_)); return float(space[c]) if all(0 <= i < n for i, n in zip(c, space.shape)) else 0.
    def away(k, q):
        """room between a point and the other gas pipes"""
        o = 9.
        for k2, P2 in L.items():
            if k2 == k: continue
            for a, b in zip(P2, P2[1:]): u = b-a; w = np.clip((q-a)@u/(u@u), 0, 1); o = min(o, np.linalg.norm(q-a-u*w)-RT.RAD[k2[2]])
        return o
    for k, P in L.items():
        ro, t = FX.SIZE[k[2]]; D = 2*ro; ins = INS[k[2]]; jj = sorted(J.get((k[0], k[1]), [])); ln = sum(np.linalg.norm(b-a) for a, b in zip(P, P[1:])); cutp, cuti, parts = [], [], {}
        if k in tie: _, a, b = tie[k]; u = un(b-a); e = P[-1]; rm = FX.SIZE[tie[k][0][2]][0]; cutp.append(cyl(tuple(e-u*1.2), tuple(e+u*1.2), rm+.0003)); cuti.append(cyl(tuple(e-u*1.5), tuple(e+u*1.5), rm+INS['DN350']+.0005))
        for e, d, (rb, tb) in holes.get(k, []): cutp.append(cyl(tuple(e+d*.06), tuple(e+d*.6), rb-tb)); cuti.append(cyl(tuple(e+d*.06), tuple(e+d*.9), rb+.0005)); rb > ro-.001 and cuti.append(cyl(tuple(e-ax_(P, e)*(rb+.002)), tuple(e+ax_(P, e)*(rb+.002)), ro+.012))      # a tee of one size: a thin ring of the insulation goes too      # not from the axis: two holes at one height would end in one plane
        bel = []
        for j in jj: p, d, _ = at(P, j+JL/2); cutp.append(cyl(tuple(p-d*(JL/2-.05)), tuple(p+d*(JL/2-.05)), ro+.02)); cuti.append(cyl(tuple(p-d*(JL/2+.04)), tuple(p+d*(JL/2+.04)), ro+ins+.01)); ring = tube(tuple(p-d*.03), tuple(p+d*.03), ro+.075, .018); bel += [G.bellows(tuple(p-d*JL/2), tuple(p+d*JL/2), ro), ring]
        # stop valve: on the longest free piece, away from joints, bends and ends; its drive looks to where there is most room
        if not k[0].startswith(('riser', 'blower', 'main from')):
            R_ = 1.5*D; run = 0.; C = []
            for i, (a, b) in enumerate(zip(P, P[1:])):
                l = np.linalg.norm(b-a); lo = run+(R_ if i else .25)+.2; hi = run+l-(R_ if i < len(P)-2 else rm+ins+.25)-.2
                for s in np.arange(lo, hi+1e-6, .1):
                    if all(not (j-.45 < s < j+JL+.45) for j in jj): C.append((-min(s-lo, hi-s, 1.), abs(s-(ln-1.5)), s))
                run += l
            assert C, f'{bay} {k}: no place for the valve'; s = min(C)[2]; p, d, _ = at(P, s); e = DRV[bay, k[0]] if space is None and (bay, k[0]) in DRV else max(perp(d), key=lambda e: min(free(p+e*(.8 if k[2] in RT.MAINS else .45)), away(k, p+e*(.75 if k[2] in RT.MAINS else .5)))); body, disc, drive, h = valve(k[2]); parts['valve, body'] = put(body, p, d, e); parts['valve, disc'] = put(disc, p, d, e); parts['valve, drive'] = put(drive, p, d, e); cuti.append(cyl(tuple(p-d*(h+.03)), tuple(p+d*(h+.03)), ro+ins+.01)); VAL.append((bay, k[0], k[1], k[2], *(round(float(v), 3) for v in p), *(int(round(v)) for v in e), 'opening in wall' in k[0] and 'shuts the lead hall off from the generator sets' or 'shuts this part off'))
        De = D*2/3 if bay == 'fore' and k[0].endswith('gas in') else D                    # short elbows where the two inlets look at each other
        pipe = PI.hollow(P, ro, t, De); parts['pipe'] = cut(pipe, *cutp) if cutp else pipe; core = solid(P, ro+.0005, De, .02); parts['insulation'] = cuts(solid(P, ro+ins, De), [core, *cuti], f'{bay} {k[0]}')
        if bel: parts['joints'] = compound(bel)
        s0 = 'DN350' if k[0].startswith(('blower', 'main from')) else k[2] if k[0].startswith(('riser', 'opening')) else RT.stub(k[0]); r0 = FX.SIZE[s0][0]-FX.SIZE[s0][1]      # size of what the line starts at: flange of the set DN350, connection on the shell DN125 or DN200
        if s0 != k[2] and not k[0].startswith('blower'):    d = un(P[1]-P[0]); parts['reducing flange'] = cut(cyl(tuple(P[0]), tuple(P[0]+d*.03), ro+.03), cyl(tuple(P[0]-d), tuple(P[0]+d), r0)); parts['pipe'] = cut(parts['pipe'], cyl(tuple(P[0]-d*.1), tuple(P[0]+d*.03), ro+.05)); parts['insulation'] = cut(parts['insulation'], cyl(tuple(P[0]-d*.1), tuple(P[0]+d*.031), ro+.031))      # the connection on the shell is DN125
        if k[0].startswith(('opening', 'blower')): d = un(P[1]-P[0]); parts['flange'] = cut(cyl(tuple(P[0]), tuple(P[0]+d*.05), ro+.085), cyl(tuple(P[0]-d), tuple(P[0]+d), ro+.0003 if s0 == k[2] else r0)); parts['pipe'] = parts['pipe'] if s0 == k[2] else cut(parts['pipe'], cyl(tuple(P[0]-d*.1), tuple(P[0]+d*.05), ro+.05)); parts['insulation'] = cut(parts['insulation'], cyl(tuple(P[0]-d*.1), tuple(P[0]+d*.07), ro+ins+.01))
        for n_, s_ in parts.items(): BRepCheck_Analyzer(s_).IsValid() or (print(f'      not a valid solid: {bay} {k[0]} {n_}'), BAD.append(f'{bay} {k[0]} {n_}'))
        O[k] = dict(parts=parts, P=P, ln=ln, bore=solid(P, (ro-t)*.9, De), joints=len(jj))
    # the risers move with exchanger 1: two ties and a bracket that carries them
    c = X.BAYS[bay]['v'][0]; T = []
    for k, P in L.items():
        if not k[0].startswith('riser'): continue
        ro = FX.SIZE[k[2]][0]
        for z in (-8., 8.):
            p = np.array((P[0][0], P[0][1], z)); u = un((c[0]-p[0], c[1]-p[1], 0.)); q = np.array((c[0], c[1], z))-u*(X.RV[5]+.0005); a = p+u*(ro+INS['DN350']+.06)
            T += [cut(cyl(tuple(a), tuple(q), .07), cyl(tuple(a+u*.02), tuple(q-u*.02), .0637)), cut(cyl(tuple(p-(0, 0, .06)), tuple(p+(0, 0, .06)), ro+INS['DN350']+.065), cyl(tuple(p-(0, 0, .1)), tuple(p+(0, 0, .1)), ro+INS['DN350']+.0005))]
    return L, O, T, VAL
def main():
    A = []; V = []; tot = {}
    for bay in ('fore', 'aft'):
        L, O, T, VAL = build(bay); V += VAL; ks = list(O); S = [(k, n, s, ship.bb(s)) for k in ks for n, s in O[k]['parts'].items()]; bad = []
        for i in range(len(S)):
            for j in range(i):
                a, b = S[i], S[j]
                if a[0] == b[0] and {a[1], b[1]} != {'insulation', 'valve, drive'}: continue
                if all(a[3][m] < b[3][m+3] and b[3][m] < a[3][m+3] for m in range(3)):
                    v = vol(common(a[2], b[2]))
                    if v > 3e-6: bad.append((a[0][0], a[1], b[0][0], b[1], round(v*1e3, 2)))
        [print('     ', *b, 'litres') for b in bad[:25]]; check(f'{bay}: no two parts of the gas pipes in one place', len(bad), not bad)
        shut = []; steel = [(k, O[k]['parts']['pipe'], ship.bb(O[k]['parts']['pipe'])) for k in ks]
        for k in ks:
            g = O[k]['bore']; q = ship.bb(g)
            for k2, s, w in steel:
                if all(q[m] < w[m+3] and w[m] < q[m+3] for m in range(3)) and (v := vol(common(g, s))) > 2e-6: shut.append((k[0], k[1], k2[0], round(v*1e3, 2)))
        [print('     ', *b) for b in shut[:20]]; check(f'{bay}: every line is open into its main', len(shut), not shut)
        fx = [r for r in csv.DictReader(open(f'{HERE}/lead_gas_flex.csv')) if r['bay'] == bay]; ks_ = list(fx[0]); s_ = max(float(r[ks_[5]]) for r in fx); a_ = max(float(r[ks_[9]]) for r in fx); F_ = max(float(r[ks_[6]]) for r in fx); nj = sum(int(r['joints']) for r in fx); check(f'{bay}: pipes bear the movement of the lead loop', f'{s_:.0f} MPa of {FX.SA:.0f}; {nj} bellows joints, they bend {a_:.1f} degrees at most; {F_:.0f} kN at most on a connection', s_ <= FX.SA and a_ <= FX.ANG and {(r['line'], r['net']) for r in fx} == {(k[0], k[1]) for k in ks})
        grp = lambda n, sel, mat, col=None: (lambda B: B and A.append(Part(f'{bay}: {n}', compound(B), mat, None, col)))([O[k]['parts'][p] for k in ks for p in O[k]['parts'] if sel(k, p)])
        grp('mains DN450, 457 x 16', lambda k, p: p == 'pipe' and k[2] == 'DN450', P9, (.62, .66, .70)); grp('mains DN350, 356 x 12.5', lambda k, p: p == 'pipe' and k[2] == 'DN350', P9, (.62, .66, .70)); grp('branches DN125, 140 x 6.3', lambda k, p: p == 'pipe' and k[2] == 'DN125', P9, (.70, .62, .50)); grp('branches DN150, 168 x 7.1', lambda k, p: p == 'pipe' and k[2] == 'DN150', P9, (.72, .58, .44)); grp('branches DN200, 219 x 8', lambda k, p: p == 'pipe' and k[2] == 'DN200', P9, (.74, .54, .38)); grp('reducing flanges at the shells', lambda k, p: p == 'reducing flange', P9); grp('insulation of the mains, 100 mm', lambda k, p: p == 'insulation' and k[2] in RT.MAINS, BOARD); grp('insulation of the branches, 80 mm', lambda k, p: p == 'insulation' and k[2] not in RT.MAINS, BOARD)
        grp('bellows joints with gimbal ring', lambda k, p: p == 'joints', 'steel 304L', (.85, .70, .35)); grp('stop valves, bodies', lambda k, p: p == 'valve, body', P9, (.35, .55, .40)); grp('stop valves, discs', lambda k, p: p == 'valve, disc', 'steel 304L'); grp('stop valves, drives', lambda k, p: p == 'valve, drive', 'aluminium 2219', (.90, .75, .20)); grp('flanges at blowers and wall', lambda k, p: p == 'flange', P9)
        A.append(Part(f'{bay}: ties of the risers to exchanger 1', compound(T), 'steel S355', None, (.45, .55, .75))); tot[bay] = (sum(O[k]['ln'] for k in ks if k[2] in RT.MAINS), sum(O[k]['ln'] for k in ks if k[2] not in RT.MAINS), len(VAL))
        print(f'   {bay}: {tot[bay][0]:.0f} m of mains, {tot[bay][1]:.0f} m of branches, {tot[bay][2]} stop valves')
    schedule('lead_gas_pipes', A)
    with open(f'{HERE}/lead_gas_valves.csv', 'w', newline='') as f_: c = csv.writer(f_); c.writerow(['bay', 'line', 'net', 'size', 'x', 'y', 'z', 'drive looks to x', 'y', 'z', 'what it does']); c.writerows(V)
    if not os.environ.get('NOSTEP'): from OCP.Interface import Interface_Static as IS; STEPCAFControl_Writer(); IS.SetIVal_s('write.surfacecurve.mode', 0); print(write('lead_gas_pipes', A))
    print('failed:', BAD or 'none')
def ship_parts():
    """for places_check.py: [(name, body)]; insulation, valves and ties"""
    o = []
    for bay in ('fore', 'aft'):
        L, O, T, _ = build(bay); o += [(f'{bay} gas pipe {k[0]}, {k[1]}, {n}', s) for k in O for n, s in O[k]['parts'].items() if n in ('insulation', 'valve, drive', 'valve, body', 'joints')]+[(f'{bay} tie of a riser', s) for s in T]
    return o
def simple_parts():
    """for places_check.py: each leg as a cylinder as thick as its insulation, left short by 0.3 m at the two ends of a line (there it is joined to something); drives of the valves; ties"""
    o = []
    for bay in ('fore', 'aft'):
        L, O, T, _ = build(bay)
        for k in O:
            P = O[k]['P']; n = len(P)-1
            for i, (a, b) in enumerate(zip(P, P[1:])):
                u = un(b-a); a = a+u*.3 if i == 0 else a; b = b-u*(.3 if k[0].startswith('riser') else RT.RM+.3) if i == n-1 else b
                if (b-a)@u > .05: o.append((f'{bay} gas pipe {k[0]}, leg {i+1}', cyl(tuple(a), tuple(b), RT.RAD[k[2]])))
            o += [(f'{bay} gas pipe {k[0]}, {n_}', s) for n_, s in O[k]['parts'].items() if n_.startswith('valve')]
        o += [(f'{bay} tie of a riser {i+1}', s) for i, s in enumerate(T)]
    return o
if __name__ == '__main__': main()
