"""The flat radiator of the turbine generators: 15 panels, headers, masts and stays. Outside sizes from FIN and reactor_radiators() in source/flight.py; heat and sodium from cad/COORDINATION.md, round 4.
usage: python radiator.py   (NOSTEP=1: checks only)   writes step/radiator_panel.step (one panel at y 0; places in radiator_places.csv) and step/radiator_frame.step"""
from kit import *
import re
from generators import overlaps
FIN = eval(re.search(r'FIN = (dict\(.*?\))', open(f'{HERE}/../../source/flight.py').read()).group(1)); Y0, Y1, Z0, Z1, NP = FIN['y0'], FIN['y1'], FIN['z0'], FIN['z1'], FIN['n']; W = (Y1-Y0)/NP; WP = W-.35
MAT['carbon, high heat flow'] = (1900., (.93, .93, .90)); G, S690 = 'steel 304L', 'steel S690QL'
Q, TH, TC, FLOW, CP, RHO = 37.3e6, 672., 452., .052, 1270., 850.                               # W, K, m3/s a loop, sodium
EPS, SUN, VIEW, KC, SB = .88, .20*1361, .835, 300., 5.67e-8                                    # coating and view factor from set M; carbon sheet 300 W/mK along its face, assumed
# ---- one panel, its middle at y 0. Four loops, three sets run and one stands by: tube after tube belongs to another loop, so the tiles stay warm over the resting one. Up in one half of the panel, down in the other
WC = WP/4; NT = 20; PT_ = WC/NT; RT, TT = .0125, .0025; XT = .1815; TILE = .006; ZA, GROW = 94.70, 17e-6*(562-293); ZTOP = Z0+(Z1-Z0)/(1+GROW)-.06; ZM = ZTOP-.12; ROWS = 54; PR = (ZM-.10-ZA)/ROWS     # steel grows by 0.44 % from cold to hot: the cold panel ends lower, hot it reaches the drawn top
ZJ = [93.65, 93.95, 94.25, 94.55]; YC = [-WP/2+WC*(j+.5) for j in range(4)]; RM = .057; CAP = .010; ZT = [ZM-.13*j for j in range(4)]; LOOP = ('A1', 'B1', 'A2', 'B2'); XH = 1.2; RH = .75; PH = .10955
YB = WP/2-19*PT_                                                                            # branches, midway between two tubes
GIRT = (100.4, 111.1, 121.9, 132.6, 143.4)
def panel():
    L = []; tube_y = lambda j, k: YC[j]-WC/2+PT_*(k+.5)
    s = box((XT, -WC/2+.005, .0025), (.2, WC/2-.005, PR-.0025)); s = cut(s, *[box((XT-.1, -WC/2+PT_*k+(PT_/2+.018), -.1), (.2-TILE, -WC/2+PT_*(k+1)+(PT_/2-.018), 2)) for k in range(NT-1)], box((XT-.1, -WC/2-.1, -.1), (.2-TILE, -WC/2+PT_/2-.018, 2)), box((XT-.1, WC/2-PT_/2+.018, -.1), (.2-TILE, WC/2+.1, 2)), *[cyl((XT, -WC/2+PT_*(k+.5), -.1), (XT, -WC/2+PT_*(k+.5), 2), RT+.0003) for k in range(NT)])
    turn = rot((0, 0, 0), (0, 0, 1), pi); L.append(Part('Tile of a face, clamped to 20 tubes', s, 'carbon, high heat flow', [move((0, YC[j], ZA+PR*r)).Multiplied(t) for j in range(4) for r in range(ROWS) for t in (gp_Trsf(), turn)]))
    for j in range(4): L.append(Part(f'Tubes of loop {LOOP[j]}', tube((0, 0, ZJ[j]), (0, 0, ZT[j]), RT, TT), G, [move((e*XT, tube_y(b, k), 0)) for b in range(4) for k in range(j, NT, 4) for e in (-1, 1)], (.70, .72, .75)))
    st = tube((RM+.0005, 0, 0), (XT-RT-.0005, 0, 0), RT, TT); L.append(Part('Bend between tube and manifold', st, G, [move((0, tube_y(b, k), z)).Multiplied(t) for b in range(4) for k in range(NT) for z in (ZJ[k % 4], ZT[k % 4]) for t in (gp_Trsf(), turn)]))
    can = lambda a, b: cut(cyl((0, a, 0), (0, b, 0), RM), cyl((0, a+CAP, 0), (0, b-CAP, 0), RM-.004)); h = WP/2-.02
    L.append(Part('Manifold at the foot, hot', can(-h, -.02), G, [move((0, 0, z)) for z in ZJ], (.85, .35, .20))); L.append(Part('Manifold at the foot, cold', can(.02, h), G, [move((0, 0, z)) for z in ZJ], (.30, .45, .75))); L.append(Part('Manifold at the top', can(-h, h), G, [move((0, 0, z)) for z in ZT]))
    br = compound([tube((RM+.001, 0, 0), (.22, 0, 0), .038, .003), tube((.40, 0, 0), (XH-PH-.001, 0, 0), .038, .003)]); val = cut(box((.2201, -.10, -.12), (.3999, .10, .12)), cyl((.2, 0, 0), (.45, 0, 0), .035)); pl = [m for z in ZJ for m in (move((0, -YB, z)), move((0, YB, z)).Multiplied(turn))]
    L += [Part('Branch to a header pipe', br, G, pl), Part('Valve of a loop', val, G, pl, (.85, .65, .20))]
    L.append(Part('Feet of the manifolds on the housing', compound([box((-.004, y-.35, 93.302), (.004, y+.35, ZJ[0]-RM-.0005)) for y in (-3.6, -1.1, 1.1, 3.6)]+[box((-.004, y-.10, ZJ[j]+RM+.0005), (.004, y+.10, ZJ[j+1]-RM-.0005)) for y in (-3.6, -1.1, 1.1, 3.6) for j in range(3)]), S690))
    ru = cut(box((-XT, -WC/2+.01, 0), (XT, WC/2-.01, .0025)), *[cyl((e*XT, -WC/2+PT_*(k+.5), -.1), (e*XT, -WC/2+PT_*(k+.5), .1), RT+.0005) for k in range(NT) for e in (-1, 1)], *[cyl((0, -WC/2+PT_*k, -.1), (0, -WC/2+PT_*k, .1), .055) for k in range(1, NT)]); zz = [ZA+PR*r-.00125 for r in range(1, ROWS, 2)]; zz = [z for z in zz if min(abs(z-g) for g in GIRT) > .16 and z < ZT[3]-.08]
    L.append(Part('Rung that holds 40 tubes', ru, G, [move((0, y, z)) for y in YC for z in zz])); return L, zz
# ---- what carries it
MZ0, MZ1 = 92., 148.4
def straight(a, b, q):
    n = 6; at = lambda t: [p+(e-p)*t for p, e in zip(a, b)]; return compound([tube(a, b, q-.008, .003)]+[tube(at((k+.25)/n), at((k+.75)/n), q+.022, .0299) for k in range(n)])
def frame():
    L = []; mast_y = [Y0+W*i for i in range(0, NP+1, 3)]; g = .185; w = .35-g; t = .02
    m = cut(box((-.5, -.35, MZ0), (.5, .35, MZ1)), *[box((-.215, e*(w+.25)-.25, MZ0-1), (.215, e*(w+.25)+.25, MZ1+1)) for e in (-1, 1)], *[box((min(e*.235, e*.40), -.33, MZ0+t), (max(e*.235, e*.40), .33, 95.2)) for e in (-1, 1)], *[box((min(e*.235, e*.48), -.33, 95.25), (max(e*.235, e*.48), .33, MZ1-t)) for e in (-1, 1)], box((-.2351, -w+t, MZ0+t), (.2351, w-t, 95.2)), box((-.2351, -w+t, 95.25), (.2351, w-t, MZ1-t)), *[cyl((e*XH, -1, 94.1), (e*XH, 1, 94.1), RH+.02) for e in (-1, 1)])
    L.append(Part('Mast', m, S690, [move((0, y, 0)) for y in mast_y], (.90, .90, .88)))
    st = cut(tube((16, 0, 84), (.4, 0, 122), .32, .02), box((-1, -1, 80), (.502, 1, 130))); L.append(Part('Stay', st, S690, [move((0, y, 0)).Multiplied(r) for y in mast_y for r in (gp_Trsf(), rot((0, 0, 0), (0, 0, 1), pi))], (.90, .90, .88)))
    a, b = w+.001, 3*W-w-.001; gi = boxed((-.14, a, -.15), (.14, b, .15), .010, (1, 1), 1); L.append(Part('Girt between two masts, inside the panels', gi, S690, [move((0, y, z)) for y in mast_y[:-1] for z in GIRT]))
    for e, n, c in ((1, 'hot', (.85, .35, .20)), (-1, 'cold', (.30, .45, .75))):
        mid = [move((0, Y0+W*(i+.5), 0)) for i in range(NP)]; hole = -e*YB
        L.append(Part(f'Header pipes, {n}', compound([tube((e*XH, -W/2+.6, z), (e*XH, W/2, z), PH, .0063) for z in ZJ]), G, mid, c)); L.append(Part(f'Header pipes, {n}, bellows', compound([straight((e*XH, -W/2, z), (e*XH, -W/2+.6, z), PH) for z in ZJ]), G, mid, (.6, .6, .62)))
        L.append(Part(f'Jacket of the header, {n}', cut(tube((e*XH, -W/2+.002, 94.1), (e*XH, W/2-.002, 94.1), RH, .003), box((min(0, e*XH), hole-.05, ZJ[0]-.05), (max(0, e*XH), hole+.05, ZJ[3]+.05))), G, mid, (.88, .88, .86)))
    return L, mast_y
def extent_(L):
    """least and greatest x, y, z of tiles and tubes"""
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib; b = Bnd_Box(); b.SetGap(0.)
    for p in L:
        if p.name[:4] in ('Tile', 'Tube', 'Mani'): [BRepBndLib.AddOptimal_s(p.shape.Moved(TopLoc_Location(t)), b, False, False) for t in (p.at[0], p.at[-1])]
    p, q = b.CornerMin(), b.CornerMax(); return [c/K for c in (p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z())]
def near_(p, t):
    """parts at the edge circuit, near the foot, the first girt or the top"""
    q = pt(p.c).Transformed(t); y, z = q.Y()/K, q.Z()/K; return (y < YC[0]+WC/2 or p.name[:4] in ('Mani', 'Bran', 'Valv', 'Feet')) and (p.name[:4] in ('Tube', 'Mani', 'Bran', 'Valv', 'Feet', 'Bend') or z < 96.5 or abs(z-GIRT[0]) < 1.2 or z > ZM-2.4)
bad = []
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v); ok or bad.append(n)
def heat(sun, eta, area, dT, loops=3):
    """heat given off by a face area when the sodium comes in at TH: goes along the tubes in small steps; dT: from sodium to tile at 552 K; returns W and outlet temperature"""
    mc = loops*FLOW*RHO*CP; T, q, n = TH, 0., 4000
    for i in range(n): g = T-dT*(T/552)**4; d = area/n*eta*(EPS*VIEW*SB*g**4-sun/2); q += d; T -= d/mc
    return q, T
if __name__ == '__main__':
    P, zz = panel(); F, my = frame(); print('One panel'); mp, _ = schedule('radiator_panel', P); print('Frame and headers'); mf, _ = schedule('radiator_frame', F); na = pi*(RT-TT)**2; vol_na = na*(ZM-94)*NT*2*4; print(f'  sodium in a panel {vol_na*RHO/1e3:.2f} t; whole radiator {NP*(mp+vol_na*RHO/1e3)+mf:,.0f} t without the sodium in the headers')
    kg = (mp+vol_na*RHO/1e3)*1e3/(WP*(Z1-Z0)); check('weight of a panel, 60 to 100 kg/m2 assumed by set S', f'{kg:.0f} kg/m2', kg < 100)
    e = extent_(P); check('panel keeps the drawn size', f'x {e[0]:.3f}..{e[3]:.3f} without branches, y {e[1]:.3f}..{e[4]:.3f}, top {e[5]:.3f} cold and {Z0+(e[5]-Z0)*(1+GROW):.3f} hot', e[4]-e[1] < WP+1e-3 and Z0+(e[5]-Z0)*(1+GROW) < Z1+.001)
    T4 = ((TH+TC)/2)**3; m_ = math.sqrt(4*EPS*SB*T4/(KC*TILE)); Lf = PT_/2-.018; fin = lambda l: math.tanh(m_*l)/m_; Li = PT_-.018; eta = (2*(2*fin(Lf)+.036)+2*fin(Li)+.036)/(4*PT_); dT = Q/(NP*3*NT*2*PR*ROWS)/(.6*pi*RT*3000); area = 2*NP*4*(WC-.010)*PR*ROWS
    q0, t0 = heat(0, eta, area, dT); q1, t1 = heat(SUN, eta, area, dT); print(f'      three loops warm, the fourth resting: tiles {100*eta:.0f} % as good as at the tubes, {dT:.0f} K lost between tube and tile with 3,000 W/m2K, {area:,.0f} m2 of tiles of 14,985 drawn')
    check('heat, edge to the sun', f'{q0/1e6:.1f} MW, sodium back at {t0:.0f} K; wanted 37.3', q0 > Q); check('heat, one face in full sun', f'{q1/1e6:.1f} MW, sodium back at {t1:.0f} K: {100*(q1/Q-1):+.0f} %', q1 > Q)
    v = FLOW/NP/NT/na; Re = RHO*v*2*(RT-TT)/2.8e-4; f = .316/Re**.25; dp = f*2*(ZM-94)/(2*(RT-TT))*RHO*v*v/2; vh = FLOW/(pi*(PH-.0063)**2); q2, t2 = heat(SUN, eta*14/15, area, dT); OLD = heat(.30*1361, eta, area, dT)[0], heat(.30*1361, eta*14/15, area, dT)[0]; check('end of life: white takes in 30 % of the sun, one face in full sun', f'{OLD[0]/1e6:.1f} MW, {100*(OLD[0]/Q-1):+.0f} %; one panel shut off as well {OLD[1]/1e6:.1f} MW, {100*(OLD[1]/Q-1):+.0f} %', OLD[1] > Q); check('one panel shut off, one face in full sun', f'{q2/1e6:.1f} MW, {100*(q2/Q-1):+.0f} %', q2 > .95*Q); check('sodium', f'{v:.2f} m/s in the tubes, {dp/1e3:.0f} kPa; {vh:.2f} m/s in the header pipes', v < 3 and dp < 1e5)
    hoop = 15e5*RT/TT/1e6; A = pi*(RT**2-(RT-TT)**2); I = pi*(RT**4-(RT-TT)**4)/4; N1 = (mp*1e3+vol_na*RHO)*1.1*9.81/(NT*2*4); Lb = max(b-a for a, b in zip(zz, zz[1:])); Pc = pi**2*175e9*I/Lb**2; check('tubes stand on their foot at 1.10 g', f'{N1/A/1e6:.0f} MPa, buckle at {Pc/N1:.1f} times over {Lb:.2f} m; {hoop:.0f} MPa from 15 bar; limit about 110 at 660 K', Pc/N1 > 1.5 and N1/A/1e6+hoop < 110)
    qg = 1.5*kg*(Z1-Z0)/5; Mg = qg*(3*W)**2/8; Ig = (.28**3*.30-.26**3*.28)/12; sg = Mg*.14/Ig/1e6; d5 = 5*(kg*.5*(Z1-Z0)/5)*(3*W)**4/384/200e9/Ig; check('girt, push across of 1.0 m/s2 with 1.5', f'{sg:.0f} MPa, bends {1000*d5:.0f} mm at 0.5 m/s2', sg < .6*627 and d5 < .15)
    qm = 1.5*(kg*(Z1-Z0)*3*W/(Z1-Z0)+F[0].m*1e3/(MZ1-MZ0)+F[2].m*5e3/(Z1-Z0)); free = MZ1-122; Mm = qm*free**2/2; Im = (1.*.7*1.-0)/12-((.43**3*.37)/12)-2*((.245*.66)*(.3575**2)+.66*.245**3/12)-(.47**3*.29)/12; sm = Mm*.5/Im/1e6; dm = qm/1.5*.5*free**4/8/200e9/Im; check('mast above the stays', f'{free:.1f} m free, {sm:.0f} MPa, top moves {1000*dm:.0f} mm at 0.5 m/s2, more by the turn at the stays', sm < .6*627)
    R_ = qm*(MZ1-MZ0)**2/2/(122-MZ0); Ls = math.hypot(15.6, 38); Ns = R_*Ls/15.6/2; Is = pi*(.32**4-.30**4)/4; As = pi*(.32**2-.30**2); check('stay', f'{Ns/1e3:.0f} kN pushed or pulled, {Ns/As/1e6:.0f} MPa, buckles at {pi**2*2e11*Is/Ls**2/Ns:.0f} times', pi**2*2e11*Is/Ls**2/Ns > 2)
    check('growth when hot', f'panel {1000*GROW*(ZM-94):.0f} mm upwards, free in the grooves of the masts; header pipes {1000*17e-6*(TH-293)*W:.0f} mm in each bellows on the hot side; tiles stay {1000*(.005+PR*(GROW-1e-6*260)):.0f} mm apart', True)
    sub = [Part(p.name, p.shape, p.mat, [t for t in p.at if near_(p, t)]) for p in P if any(near_(p, t) for t in p.at)]; o = overlaps(sub); [print('     ', *q) for q in o]; check('no two parts of a panel in the same place, first circuits, foot and top', len(o), not o)
    mv = move((0, Y0+W*.5, 0)); fr = [Part(p.name, p.shape, p.mat, p.at[:2]) for p in F]; pf = [Part(p.name, p.shape, p.mat, [mv.Multiplied(t) for t in p.at if near_(p, t)]) for p in P if p.name[:4] != 'Bend' and any(near_(p, t) for t in p.at)]; o = [q for q in overlaps(pf+fr) if (q[0] in {p.name for p in F}) or (q[1] in {p.name for p in F})]; [print('     ', *q) for q in o]; check('panel clears mast, girts and headers', len(o), not o)
    with open(f'{HERE}/radiator_places.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['panel', 'x', 'y', 'z']); [w.writerow([i+1, 0, round(Y0+W*(i+.5), 3), 0]) for i in range(NP)]
    print('failed:', bad or 'none')
    if not os.environ.get('NOSTEP') and not bad: print(write('radiator_panel', P)); print(write('radiator_frame', F))
    sys.exit(bool(bad))
