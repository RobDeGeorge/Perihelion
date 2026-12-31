"""One flywheel of the energy stores as solids, with its bearings and frame, and all sixteen in place. Sizes from halls.ENERGY; wheel from S-142 (cad/struct_jump.py).
Drawn at the origin with its axis along x, inboard to -x as on the starboard side.      usage: python flywheel.py      writes step/flywheel.step and flywheel_mass.csv"""
from kit import *
H = halls.ENERGY; RO, RI, W = H['R'], 2.6, 4.5; XW = H['mid']; E, G = 145e9, 9.81               # rim: outer and inner radius, width; distance of the wheel outboard of the nacelle axis; energy
S0, S1 = -3.7, 4.6; B0, B1 = 5.8-XW, 13.1-XW; RC = 2.; RS, TS = .60, .05; BAY, HB = H['bay'], 6-H['slab']      # ends of the shaft and the two bearing frames, along the axis from the wheel; shaft; half the bay along the ship and upright
X = (1, 0, 0); O = (0, 0, 0)
MAT['stator'] = (3500., (.72, .45, .20))
def ringx(r0, r1, a, b): return revolve([(a, r0, 0), (b, r0, 0), (b, r1, 0), (a, r1, 0)], O, X)
def build():
    L = []; n = 4; cuts = [math.sqrt(RI**2+(RO**2-RI**2)*i/n) for i in range(n+1)]          # four rims of equal mass, pressed over each other
    for i, (a, b) in enumerate(zip(cuts, cuts[1:])): L.append(Part(f'Rim {i+1}', ringx(a, b, -W/2, W/2), 'carbon fibre', col=(.10+.05*(i % 2),)*3))
    t = .04; r0, r1 = RS, RI; o = lambda g, x: box((x-.25+g, -.28+g, r0-.0), (x+.25-g, .28-g, r1)); core = cyl((-3, 0, 0), (3, 0, 0), RS); rim = cyl((-3, 0, 0), (3, 0, 0), RI)
    sp = lambda x: common(cut(cut(o(0, x), o(t, x)), core), rim); L.append(Part('Spoke', compound([sp(-1.45), sp(1.45)]), 'carbon fibre', [rot(O, X, pi*i/3) for i in range(6)], (.30, .32, .36)))
    L.append(Part('Shaft', ringx(RS-TS, RS, S0, S1), 'steel S690QL', col=(.62, .66, .70)))
    return L+frame()
# ---- frame FW1 of one bay: a cage along the steel lining. It carries both bearings and the two stator discs
SPAN = B1-B0; BE = [(B0-.05, B0+.55), (B1-.05, B1+.55)]; FD, FT = .40, .030; YB, ZB = BAY-.02, HB-.02; DS, TT = .406, .030; ST0, ST1 = 2.28, 2.48      # beams: depth, plate; outside of the cage; struts; stator discs beside the rim, m from its middle
def rounded(y, z, r, x0, x1): return fuse(box((x0, -y+r, -z), (x1, y-r, z)), box((x0, -y, -z+r), (x1, y, z-r)), *[cyl((x0, i*(y-r), j*(z-r)), (x1, i*(y-r), j*(z-r)), r) for i in (-1, 1) for j in (-1, 1)])
def ringbeam(x0, x1):
    f = lambda t, e: cut(rounded(YB-t, ZB-t, RC-.02-t, x0+t, x1-t), rounded(YB-FD+t, ZB-FD+t, RC-.02-FD+t, x0-1, x1+1)); return cut(f(0, 0), f(FT, 0))
def frame():
    L = []; quarter = [rot(O, X, pi*i/2) for i in range(4)]; a = 1/math.cos(pi/8)
    for (x0, x1), nm in zip(BE, ('inboard', 'outboard')):
        xm = (x0+x1)/2; L.append(Part(f'Magnetic bearing, {nm}', cut(prism([(x0, a*math.cos(pi*(k+.5)/4), a*math.sin(pi*(k+.5)/4)) for k in range(8)], (x1-x0, 0, 0)), cyl((x0-1, 0, 0), (x1+1, 0, 0), RS+.02)), 'winding pack'))
        L.append(Part(f'FW1 ring beam, {nm}', ringbeam(x0, x1), 'steel S690QL', col=(.85, .42, .12)))
        st = [tube((xm, 1.04, 0), (xm, h-FD-.04, 0), DS/2, TT) for h in (YB, ZB)]; pl = [box((xm-.26, u, -.26), (xm+.26, u+.04, .26)) for u in (1., YB-FD-.04, ZB-FD-.04)]
        L.append(Part(f'FW1 strut, {nm}, level', compound([st[0], pl[0], pl[1]]), 'steel S690QL', [quarter[0], quarter[2]], (.85, .42, .12))); L.append(Part(f'FW1 strut, {nm}, upright', compound([st[1], pl[0], pl[2]]), 'steel S690QL', [quarter[1], quarter[3]], (.85, .42, .12)))
        s = 1 if x0 > 0 else -1; b0, b1 = sorted((s*ST1, x0 if s > 0 else x1)); L.append(Part(f'Stator disc, {nm} (space kept)', ringx(RI+.05, RO, *sorted((s*ST0, s*ST1))), 'stator', col=(.72, .45, .20)))
        for h, n, q in ((YB, 'level', (0, 2)), (ZB, 'upright', (1, 3))): c = box((b0, 4.02, -.45), (b1, h-.03, .45)); L.append(Part(f'FW1 stator bracket, {nm}, {n}', cut(c, box((b0-1, 4.045, -.425), (b1+1, h-.055, .425))), 'steel S690QL', [quarter[k] for k in q], (.85, .42, .12)))
    c = math.hypot(BAY-RC, HB-RC)+RC-.06-.225; dy, dz = (BAY-RC)/math.hypot(BAY-RC, HB-RC), (HB-RC)/math.hypot(BAY-RC, HB-RC); an = math.atan2(dz, dy); o = lambda t: box((BE[0][1], c-.225+t, -.225+t), (BE[1][0], c+.225-t, .225-t)); lb = cut(o(0), box((-9, c-.205, -.205), (9, c+.205, .205)))
    L.append(Part('FW1 corner beam', lb, 'steel S690QL', [rot(O, X, q) for q in (an, pi-an, pi+an, -an)], (.85, .42, .12))); return L
def places():
    out = []
    for k, nm in ((1, 'ENS'), (-1, 'ENP')):
        for l, z0 in enumerate((H['z0'], H['levels'][0])):
            for b, y in enumerate(H['bays']): t = move((k*(H['x']+XW), y, z0+6)); out.append((f'{nm} wheel {4*l+b+1}', t if k > 0 else t.Multiplied(rot(O, (0, 0, 1), pi))))
    return out
if __name__ == '__main__':
    L = build(); print('Flywheel'); schedule('flywheel', L); turn = [p for p in L if p.name.startswith(('Rim', 'Spoke', 'Shaft'))]; m = total(turn)[0]; from OCP.gp import gp_Ax1 as _A
    J = sum(props(p.shape).MomentOfInertia(_A(pt(O), gp_Dir(*X)))/K**5*p.rho*len(p.at) for p in turn); om = math.sqrt(2*E/J); bad = []
    def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value); ok or bad.append(what)
    check('turning mass against 300 t', f'{m:.1f} t', abs(m/300-1) < .02); print(f'   inertia {J/1e6:.3f} million kg m2, {om*30/pi:.0f} rev/min and {om*RO:.0f} m/s at the rim for 145 GJ')
    I0 = 300e3*(RO**2+RI**2)/2; print(f'   the basis takes all 300 t in the rim: {I0/1e6:.3f}, {math.sqrt(2*E/I0)*30/pi:.0f} rev/min; pull in the fibre {100*(I0/J-1):+.1f} %')
    c = total(turn)[1]; print('   centre of gravity of the turning part along the axis', round(c[0], 3)); still = compound([p.all() for p in L if p not in turn]); g = gap(compound([p.all() for p in turn]), still); check('turning part clear of bearings and frame', f'{g*1e3:.0f} mm', g > .015)
    sx, by, bz = H['half']-H['front'], BAY, HB; x0, x1 = H['front']+H['wall_']-XW, H['half']-.1-XW; room = fuse(box((x0, -by+RC, -bz), (x1, by-RC, bz)), box((x0, -by, -bz+RC), (x1, by, bz-RC)), *[cyl((x0, i*(by-RC), j*(bz-RC)), (x1, i*(by-RC), j*(bz-RC)), RC) for i in (-1, 1) for j in (-1, 1)]); check('shaft ends to the walls of the bay', f'{S0-x0:.2f} and {x1-S1:.2f} m', min(S0-x0, x1-S1) > .1); over = {p.name: vol(p.all())-vol(common(p.all(), room)) for p in L}; over = {k: round(v, 4) for k, v in over.items() if v > 1e-4}; check('everything inside its armoured bay', over or 'yes', not over)
    g = gap(compound([p.all() for p in turn[:4]]), box((-9, -by-1, -bz-1), (9, by+1, -bz))); print(f'   rim to the floor of the bay {g:.2f} m')
    # loads of S-142: weight and the ship turning at 0.01 rad/s, with 1.35; torque of the motor at half speed
    F1 = 1.35*(m*G/2+J*om*.01/1e3/SPAN); MG = J*om*.01/1e6; TQ = E/60/om/1e6; T2 = 2*TQ; A = pi/4*(DS**2-(DS-2*TT)**2); I = pi/64*(DS**4-(DS-2*TT)**4); Ls = ZB-FD-1.; Ncr = pi**2*210e9*I/Ls**2/1e3; w1 = math.sqrt(210e9*A/Ls/(m*1e3/2))
    print(f'   motor: {E/60/1e9:.1f} GW on average, {TQ:.1f} MNm, {T2:.1f} MNm at half speed. No set shows it. Space kept: a disc beside each face of the rim; pull along the face {T2*1e6/2/(2*pi/3*(RO**3-(RI+.05)**3))/1e3:.0f} kPa')
    check('one strut alone carries the bearing', f'{F1:,.0f} kN, {F1/A/1e3:.0f} MPa, buckling at {Ncr:,.0f} kN', F1/A/1e3 < 300 and Ncr > 3*F1); print(f'   the strut is a spring: half the wheel on it swings at {w1*30/pi:,.0f} a minute, the wheel turns up to {om*30/pi:,.0f}')
    FEL = .08; Lx = H['half']-.1-H['front']-H['wall_']; ke = 1e6/FEL; lam = (ke/(4*210e9*.06**3/12))**.25; Ab = (BE[0][1]-BE[0][0]+2/lam)*2*BAY; still_m = total([p for p in L if p not in turn])[0]; LIN = 4*(BAY+HB)*Lx*.06*7.85
    p1 = F1/Ab; p2 = MG*1e3*1.35/(2*BAY*Lx**2/6); p3 = T2*1e3*1.35/(4*(2*BAY)**2*Lx/6); p4 = 1.35*(still_m+LIN)*G/(2*BAY*Lx); print(f'   on the ceramic felt behind the 60 mm steel lining: {p1:.0f} kPa under one bearing, weight of the wheel and ship turning; torque of the motor {p3:.0f} kPa; weight of frame, stator and lining {p4:.0f} kPa (the turning of the ship spread over the whole bay: {p2:.0f} kPa)'); check('felt pressed below 300 kPa (assumed limit)', f'{p1+p3+p4:.0f} kPa, all together', p1+p3+p4 < 300)
    PI = H['bays'][1]-H['bays'][0]; print(f'   a tie of two frames through the armour would carry {MG*1e3*1.35/SPAN:,.0f} kN when the ship yaws, and {MG*1e3*1.35/SPAN*PI/1e3:.1f} MNm in each frame, turning opposite ways, when it pitches')
    cage = compound([p.all() for p in L if p.name.startswith('FW1')]); g = gap(compound([p.all() for p in turn[:4]]), cage); check('rim clear of the frame', f'{g*1e3:.0f} mm; the rim grows by about {(300e3*om**2*3.6/(2*pi)/(W*(RO-RI)))/150e9*RO*1e3:.0f} mm at full speed (150 GPa)', g > .10)
    disc = compound([p.all() for p in L if p.name.startswith('Stator')]); check('stator discs clear of the rim', f'{gap(disc, compound([p.all() for p in turn]))*1e3:.0f} mm', gap(disc, compound([p.all() for p in turn])) > .02)
    x0 = H['front']+H['wall_']-XW; plug = box((x0, .8, .5), (x0+.3, 1.6, 1.3)); check('steel plug of the bar way clear (1.2 m to the bow, 0.9 m up)', f'{gap(plug, compound([p.all() for p in L])):.2f} m', gap(plug, compound([p.all() for p in L])) > .1)
    hole = min(YB, ZB)-FD; check('wheel passes through the outboard ring beam', f'{(hole-RO)*1e3:.0f} mm all round, without struts, bearing and stator', hole > RO+.01); from generators import overlaps; o_ = overlaps(L); [print('     ', *x) for x in o_]; check('no two parts in the same place', len(o_), not o_)
    old = 7.85*(pi*.8**2*5.3+12*1.9*.56*.5)+1.6*pi*(RO**2-RI**2)*W; print(f'   solid steel shaft and spokes would make the turning part {old:.0f} t')
    print(write('flywheel', L, places())); sys.exit(bool(bad))
