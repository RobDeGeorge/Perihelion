"""Mesh channels, sump and way out, heating coils: two oxygen drums (OT-32-1, -5) and two hydrogen tanks (HT-32-2, -5) from which the ship drinks while it weighs nothing.
From set P (P_oxygen_drum_fittings.csv, d68dd4c): four channels a tank, 20 mm off the shell, mesh toward the shell, their upper ends, inside sizes, DN40 through the outlet, places of the coils. Own design: sump raised over the outlet, straps, block of the coil.
usage: python mesh_channels.py   writes step/tank_mesh_channels.step, mesh_channels_mass.csv; NOSTEP=1: checks only"""
from kit import *
import numpy as np, tanks as T, pipes as PI, cold_vent as CV
MAT.setdefault('nickel 200', (8890., (.72, .70, .62))); MAT.setdefault('mesh 325 x 2300 of 304L', (3500., (.45, .60, .75))); BAD = []
def check(w, v, ok): print('  ', 'ok  ' if ok else 'FAIL', w, v, flush=True); ok or BAD.append(w)
TW, TM, OFF, PLAY = .002, .001, .020, .002                                                     # wall of a channel, mesh with its carrier, off the shell, play in a strap
un = lambda v: v/np.linalg.norm(v)
def even(C, d):
    """points along a line, about d apart"""
    C = np.array(C); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; n = max(2, round(l[-1]/d)); q = np.linspace(0, l[-1], n+1); return np.stack([np.interp(q, l, C[:, k]) for k in range(3)], 1), l[-1]
def channel(C, b, inward, w, h, rise, run, start, k_=0., fc=.1):
    """C: line on the shell from the outlet to the upper end; b: across; inward(p): away from the shell; k_: slope of the shell across the channel. The first `run` metres climb by `rise` to the sump"""
    P, L = even(C, .30); fine, _ = even(C, .02); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fine, axis=0), axis=1))]; g = [q for q in np.linspace(start, L, max(8, round(L/fc)))]; g = sorted(set(g+[start+run*k/8 for k in range(1, 9)])); at = lambda q: np.array([np.interp(q, s, fine[:, k]) for k in range(3)]); lift = lambda q: OFF+rise*(lambda u: 1-u*u*(3-2*u))(min(1., max(0., (q-start)/run)))
    def slab(l0, l1, hw, a=start, z=L): G = [a]+[q for q in g if a+.02 < q < z-.02]+[z]; lo = [at(q)+inward(at(q))*(lift(q)+l0) for q in G]; hi = [at(q)+inward(at(q))*(lift(q)+l1) for q in G]; return prism([tuple(p-b*hw) for p in lo+hi[::-1]], tuple(2*hw*b))
    H = TM+h+TW; full = slab(0, H, w/2+TW); U = cut(full, slab(-.004, TM+h, w/2, start, L-TW)); M = slab(0, TM, w/2, start, L-TW); st = []
    for q in np.linspace(start+run+.2, L-.15, max(2, round((L-start-run)/1.5)+1)):                 # straps: hold the channel from the inside, let it slide along
        p, n = at(q), inward(at(q)); t = un(np.cross(b, n)); o = OFF+H+PLAY; a = w/2+TW+PLAY; F = lambda u, v: tuple(p+b*u+n*v-t*.02); st.append((lambda G: prism([F(-a-.034, G(-1)), F(-a-.034, G(-1)+.003), F(-a-.004, G(-1)+.003), F(-a-.004, o+.004), F(a+.004, o+.004), F(a+.004, G(1)+.003), F(a+.034, G(1)+.003), F(a+.034, G(1)), F(a, G(1)), F(a, o), F(-a, o), F(-a, G(-1))], tuple(t*.04)))(lambda e: .005+max(k_*e*a, k_*e*(a+.034))))
    return dict(U=U, M=M, full=full, st=st, L=L-start, area=(L-start)*w)
def pipe(W, ro, t): return PI.hollow(W, ro, t, 2*ro)
def coil(hot, sg):
    """block 0.36 x 0.14 x 0.30 with a tube DN25 of 2 m in four passes, six rods that heat it, insulation, foot; middle at 0; gas leaves at (0, 0.3, 0.4)"""
    z = [-.105, -.035, .035, .105]; Q = [(0, .30, z[0]), (0, -.13, z[0]), (0, -.13, z[1]), (0, .13, z[1]), (0, .13, z[2]), (0, -.13, z[2]), (0, -.13, z[3]), (0, .30, z[3]), (0, .30, .40)]
    PI.ELB, PI.RO = 1.05*.0337, .0337/2; r = .0337/2; tb = PI.hollow(Q, r, .0033, .0337); core = PI.bar(Q, r+.0002)
    rods = [(x, zz) for x in (-.045, .045) for zz in (-.07, 0., .07)]; blk = cut(box((-.07, -.18, -.15), (.07, .18, .15)), core, *[cyl((x, -1, zz), (x, 1, zz), .0081) for x, zz in rods]); case = cut(box((-.13, -.24, -.21), (.13, .24, .21)), box((-.071, -.181, -.151), (.071, .181, .151)), *[cyl((0, 0, zz), (0, 1, zz), r+.004) for zz in (z[0], z[3])], *[cyl((x, -1, zz), (x, 0, zz), .012) for x, zz in rods])
    return [Part('Coil, copper block', blk, 'copper'), Part('Coil, tube DN25, 2 m', tb, hot), Part('Coil, six heating rods 350 W', compound([cyl((x, -.26, zz), (x, .16, zz), .008) for x, zz in rods]), 'steel 304L', None, (.80, .25, .15)), Part('Coil, insulation in a steel case', case, 'glass spheres'), Part('Coil, foot', compound([box((-.12, y-.03, -.30), (.12, y+.03, -.2101)) for y in (-.17, .17)]), 'glass fibre G10')]
def fit(name, lines, w, h, rise, run, sump, ways, mat='steel 304L', fc=.1):
    """lines: (points, across, inward) from the outlet up; sump: middle of its lower side; ways: tubes (points, ro, t, name)"""
    hs = w/2; H = TM+h+TW; ch = [channel(C, np.array(b, float), n, w, h, rise, run, hs, *(k or [0.]), fc) for C, b, n, *k in lines]; x, y, z = sump; sb = cut(box((x-hs-TW, y-hs-TW, z), (x+hs+TW, y+hs+TW, z+H)), box((x-hs, y-hs, z+TW), (x+hs, y+hs, z+H-TW)), *[c['full'] for c in ch])
    L = [Part(f'{name}, four channels', compound([c['U'] for c in ch]), mat), Part(f'{name}, mesh with carrier', compound([c['M'] for c in ch]), 'mesh 325 x 2300 of 304L'), Part(f'{name}, straps', compound([s for c in ch for s in c['st']]), 'aluminium 2219'), None]
    for W, ro, t, nm in ways:
        if abs(W[0][2]-(z+TW)) < 1e-6: sb = cut(sb, cyl((W[0][0], W[0][1], z-.01), (W[0][0], W[0][1], z+.02), ro))
        L.append(Part(f'{name}, {nm}', pipe(W, ro, t), mat, None, (.80, .35, .25)))
    L[3] = Part(f'{name}, sump over the outlet', sb, mat); return L, ch
def oxygen(sg):
    """drum 5 in its own axes, middle at 0; the way out turns to starboard on drum 5 and to port on drum 1, as the routes FE-32 do"""
    R0 = 6.4; prof = lambda s: R0*(1-.10*(s/7.5)**2); A0 = prof(T.HS); RC = 1.8*A0; RK = T.bisect(lambda k: RC-math.sqrt((RC-k)**2-(A0-k)**2)-T.HD, .5, 4.); p, M = CV.meridian(prof, A0, RK, RC, T.HS, T.HD, .30); s0 = 3.1; at = lambda s: min(np.arange(-M, M, .001), key=lambda m: abs(p(m)[1]-s) if p(m)[0] > 4 else 9); m0 = at(s0); r0 = p(m0)[0]
    end = lambda e: min((m for m in np.arange(0, M, .001) if p(m)[0] < 5), key=lambda m: abs(p(m)[0]-1.45-.05))*e; mer = lambda e: [(0, p(m)[1], -p(m)[0]) for m in np.linspace(m0, end(e), 400)]; q = 5.9/(r0-.05); arc = lambda e: [(e*r0*math.sin(a), s0, -r0*math.cos(a)) for a in np.linspace(0, math.asin(q), 200)]
    def inm(v): m = min(np.linspace(-M, M, 3001), key=lambda m: (p(m)[1]-v[1])**2+(p(m)[0]+v[2])**2); a, b = np.array(p(m)), np.array(p(m, -.1)); d = un(b-a); return np.array((0, d[1], -d[0]))
    ina = lambda v: un(np.array((-v[0], 0, -v[2]))); kc = (prof(2.3)-prof(4.6))/2.3; LN = [(mer(-1), (1, 0, 0), inm), (mer(1), (1, 0, 0), inm), (arc(1), (0, 1, 0), ina, kc), (arc(-1), (0, 1, 0), ina, kc)]; rise = .10; z = -r0+OFF+rise
    return fit('Mesh channels, oxygen', LN, .160, .060, rise, .8, (0, s0, z), [([(0, s0, z+TW), (0, s0, -6.7), (0, 3.8, -6.7), (sg*.225, 3.8, -6.7)], .0483/2, .0026, 'tube DN40 inside the outlet')]), r0
def hydrogen():
    """tank 2 in ship height, middle at x = y = 0"""
    x, y, r, t = T.PR['tanks'][1]; ri = r-.35; h = ri/2; C = lambda d: [(d[0]*ri*math.sin(a), d[1]*ri*math.sin(a), -t-h*math.cos(a)) for a in np.linspace(0, pi/2, 400)]+[(d[0]*ri, d[1]*ri, -t*(1-k/60)) for k in range(1, 61)]
    def inn(v): f = min(0., v[2]+t); q = math.hypot(v[0], v[1]); d = np.array((v[0]/q*q/ri**2, v[1]/q*q/ri**2, f/h**2)) if f < 0 else np.array((v[0], v[1], 0.)); return -un(d)
    rise = .45; z = -t-h+OFF+rise; LN = [(C(d), b, inn) for d, b in (((0, -1), (1, 0, 0)), ((0, 1), (1, 0, 0)), ((1, 0), (0, 1, 0)), ((-1, 0), (0, 1, 0)))]
    return fit('Mesh channels, hydrogen', LN, .250, .100, rise, 2.2, (0, 0, z), [([(0, 0, z+TW), (0, 0, -33.4), (0, .75, -33.4)], .0483/2, .0026, 'tube DN40 inside the outlet'), ([(.24, .24, -t-h+3.), (.24, .24, -32.9), (0, .40, -32.9), (0, .75, -32.9)], .0424/2, .0026, 'gas back from the coils, ends 3 m over the bottom')], fc=.15), (ri, t, h, x, y)
if __name__ == '__main__':
    (ox5, c5), r0 = oxygen(1); (ox1, c1), _ = oxygen(-1); (hy, ch), (ri, t, h, hx, hy_) = hydrogen(); X, Y, Z = 29., -287.7, -28.4; parts = []
    shift = lambda L, d, tag: [Part(f'{tag}: {p.name}', p.shape, p.mat, [move(q) for q in d], p.col) for p in L]
    parts += shift(ox5[:4], [(X, Y, Z), (-X, Y, Z)], 'OT-32-5 and -1')+shift(ox5[4:], [(X, Y, Z)], 'OT-32-5')+shift(ox1[4:], [(-X, Y, Z)], 'OT-32-1')+shift(hy, [(hx, hy_, 0), (-hx, hy_, 0)], 'HT-32-2 and -5')
    CO, CH = coil('nickel 200', 1), coil('steel 304L', 1); parts += shift(CO, [(e*x, -280.7, -35.7) for e in (1, -1) for x in (32., 32.6)], 'BK-32-S1, S2, P1, P2')+shift(CH, [(e*x, -247.3, -35.5) for e in (1, -1) for x in (52.5, 53.1)], 'BK-32-S3, S4, P3, P4')
    for nm, c, l, lh in (('oxygen', c5, .30, 1.0), ('hydrogen', ch, .5, 1.)): print(f'{nm}: channels', ' '.join(f"{q['L']:.1f}" for q in c), f"m, mesh {sum(q['area'] for q in c):.1f} m2")
    import OCP.BRepClass3d as B3; from OCP.TopAbs import TopAbs_IN
    # clear of the shell, and nothing cuts anything
    dr = T.drums(); inner = dr[0][0].shape; s_ = compound([p.shape for p in ox5[:4]]); g = gap(s_, inner); check('oxygen: channels, straps and sump clear of the inner shell', f'{g*1e3:.1f} mm', g > .0015); g = gap(ox5[0].shape, inner); check('oxygen: channel off the shell', f'{g*1e3:.1f} mm', .012 < g < .021); g = gap(ox5[4].shape, inner); check('oxygen: DN40 in the outlet', f'{g*1e3:.0f} mm', g > .02)
    x, y, r, t_ = T.PR['tanks'][1]; sh = cut(T.capsule(0, 0, ri+T.WALL, h+T.WALL, t), T.capsule(0, 0, ri, h, t), cyl((0, 0, -40), (0, 0, -t), .494)); g = gap(compound([p.shape for p in hy[:4]]), sh); check('hydrogen: channels, straps and sump clear of the inner shell', f'{g*1e3:.1f} mm', g > .0015); g = gap(hy[0].shape, sh); check('hydrogen: channel off the shell', f'{g*1e3:.1f} mm', .015 < g < .021)
    neck = tube((0, 0, -34), (0, 0, -t-h+.2), .506, .012); g = min(gap(hy[k].shape, cut(neck, box((-.1, 0, -33.6), (.1, 1, -32.7)))) for k in (4, 5)); check('hydrogen: both tubes inside the outlet', f'{g*1e3:.0f} mm', g > .02)
    for nm, L in (('oxygen', ox5), ('oxygen, drum 1', ox1), ('hydrogen', hy), ('coil', CO)):
        v = [(a.name, b.name, vol(common(a.shape, b.shape))*1e6) for i, a in enumerate(L) for b in L[i+1:]]; v = [q for q in v if q[2] > .02]; check(f'{nm}: no part in another', v or 'none', not v)
    for nm, (A, b), H, per in (('oxygen', (.0365, 0), .100, 4*(.16+.004)), ('hydrogen', (.767, 0), .45, 4*.254)): A = pi*.1365**2 if nm == 'oxygen' else pi*.494**2; f = (2*pi*(.1365 if nm == 'oxygen' else .494)-per*(.6 if nm == 'oxygen' else .8))*(H+OFF); check(f'{nm}: way for the main flow under the sump', f'{f:.3f} m2, outlet {A:.3f}', f > A*.9)
    for nm, m, w, h_, n, rho, dT in (('oxygen', 3., .16, .06, 1, 1141., 15), ('hydrogen', .48, .25, .10, 1, 70.8, 30)): print(f'   {nm}: {m} kg/s through one channel alone {m/rho/w/h_:.2f} m/s, in the DN40 {m/rho/(pi*.02155**2):.1f} m/s')
    for q_, nm, R, L, a in ((.0135, 'oxygen', r0, max(q['L'] for q in c5), 1.1e-3), (.0193, 'hydrogen', ri, max(q['L'] for q in ch), 1.1e-3)): check(f'{nm}: cold, the shell of 2219 shrinks 1.1 mm a metre more than 304L (from memory)', f'{q_*1e3-R*a*1e3:.0f} mm stay under a channel, its end slides {L*a*1e3:.0f} mm in the straps', q_-R*a > .005)
    schedule('mesh_channels', parts); m, c = total(parts); print(f'{m:.2f} t'); print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP') and not BAD:
        from OCP.Interface import Interface_Static as IS; from OCP.STEPCAFControl import STEPCAFControl_Writer; STEPCAFControl_Writer(); IS.SetIVal_s('write.surfacecurve.mode', 0)      # smaller file: a reader makes the curves on the surfaces again
        print(write('tank_mesh_channels', parts))
    sys.exit(bool(BAD))
