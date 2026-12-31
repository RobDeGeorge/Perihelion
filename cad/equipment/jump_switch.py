"""Switch room of a jump lead, 193 kA at 100 kV: cuts the lead off from what hangs on the bars (ring or flywheels). Room from source/leads.py, switch(): 4 x 3 x 3 m, front at -y, origin on the floor.
One circuit for all four rooms: lead from above at x +1, bars out through the side at x -2.      usage: python jump_switch.py      writes step/jump_switch_{right,left}.step, jump_switch_{mass,connections,places}.csv
  main contact (carries the current)  |  4 vacuum interrupters (break it) with a charged capacitor that makes a zero of the current  |  resistor (empties the capacitor)  |  bypass: 4 vacuum switches from the bars to the return, close first"""
from generators import *
import csv
I_, U_, TS = 193e3, 100e3, 120.; CL = .50                                                 # A, V, s with current; clearance in air to earth for 100 kV, assumed
for n, r, c in (('porcelain and vacuum', 2600., (.86, .80, .70)), ('film capacitor', 1300., (.35, .50, .62)), ('resistor grid', 2000., (.35, .33, .32)), ('epoxy', 1900., (.80, .62, .25)), ('cabinet', 500., (.75, .77, .78)), ('steel skin', 7850., (.58, .52, .41))): MAT.setdefault(n, (r, c))
ZL, ZU, HB_ = .80, 1.80, .10; XI = [-.03, -.375, -.72, -1.065]; RI_ = .125; X0, X1, Y0, Y1, ZF, ZR = -1.88, 1.88, -1.36, 1.38, .2, 2.8; XC = 1.; CC = .40; XE = -1.195; STR = .30; EN_ = halls.ENERGY; JU = halls.JUMP
def build(opened=0.):
    L = []; hv, ea, br = 'live', 'earth', 'between'
    def add(n, s, m, g, at=None): p = Part(n, s, m, at); p.g = g; L.append(p)
    zc = lambda x, y, r, a, b: cyl((x, y, a), (x, y, b), r); mv = [move((x-XI[0], 0, 0)) for x in XI]; xm = XI[0]
    # room: two skins of 6 mm with 108 mm between, door and window
    o = lambda d: box((-2+d, -1.48+d, d), (2-d, 1.5-d, 3-d)); t = .006; door = box((-1.9, -1.6, .22), (-1.0, -1.3, 2.35)); win = box((-.85, -1.6, .85), (1.6, -1.3, 2.45)); holes = [door, win, zc(XC, 0, .33, 2.7, 3.1), cyl((-2.1, 0, ZU), (-1.8, 0, ZU), .225)]
    add('Room, outer skin', cut(o(0), o(t), *holes), 'steel skin', ea); add('Room, inner skin', cut(o(.12-t), o(.12), *holes), 'steel skin', ea)
    # end of the lead: cold vessel hung from the roof, core comes out below through an insulator
    add('End of the lead, cold vessel', cut(zc(XC, 0, CC, 1.55, 2.8), zc(XC, 0, CC-.01, 1.56, 2.79), zc(XC, 0, .13, 1.5, 1.6), zc(XC, 0, .15, 2.7, 2.9)), 'steel 304L', ea)
    add('End of the lead, insulator', cut(zc(XC, 0, .128, ZL+HB_, 2.2), zc(XC, 0, .09, .5, 2.3)), 'epoxy', br); add('End of the lead, copper core', zc(XC, 0, .088, ZL+HB_, 2.2), 'copper', hv)
    add('Lower bar', box((XE+.02, -HB_, ZL-HB_), (XC+.15, HB_, ZL+HB_)), 'copper', hv); add('Upper bar', box((XE, -HB_, ZU-HB_), (.08, HB_, ZU+HB_)), 'copper', hv)
    add('Vacuum interrupter', zc(xm, 0, RI_, ZL+HB_, ZU-HB_), 'porcelain and vacuum', hv, mv); add('Bypass, vacuum switch', zc(xm, 0, RI_, ZU+HB_, 2.60), 'porcelain and vacuum', br, mv)
    add('Insulator of the upper bar', zc((XI[0]+XI[1])/2, 0, .045, ZU+HB_, 2.60), 'epoxy', br, mv[:3])
    add('Return bar on the roof', box((-1.70, -HB_, 2.60), (XC-CC-.02, HB_, 2.8)), 'copper', ea); add('Return, strap to the lead', cut(box((XC-CC-.02, -.45, 2.68), (XC+.45, .45, 2.8)), zc(XC, 0, CC+.001, 2.5, 2.9)), 'copper', ea)
    add('Return, plate at the wall', cut(box((-1.86, -.24, ZU-.24), (-1.70, .24, 2.8)), cyl((-2, 0, ZU), (-1.6, 0, ZU), .2165)), 'copper', ea)
    # bars out: tube in tube
    ring = lambda a, b, r0, r1: cut(cyl((a, 0, ZU), (b, 0, ZU), r1), cyl((a-.1, 0, ZU), (b+.1, 0, ZU), r0)); add('Bars out, inner tube', ring(-2.3, XE, .065, .13), 'copper', hv); add('Bars out, insulation', ring(-2.3, XE-.05, .131, .170), 'epoxy', br); add('Bars out, outer tube', ring(-2.3, -1.70, .171, .216), 'copper', ea)
    # main contact: a bridge that is pulled to the front, two gaps
    xa, xb = XI[-1]-.10, XI[0]+.02; b = -HB_-.14
    for n, z in (('lower', ZL), ('upper', ZU)): add(f'Main contact, {n} block', box((xa, b, z-.08), (xb, -HB_, z+.08)), 'copper', hv)
    add('Main contact, bridge', box((xa, b-.08-opened, ZL-.08), (xb, b-opened, ZU+.08)), 'copper', hv); add('Main contact, pull rod', cyl((-.38, -1.18, 1.30), (-.38, b-.08-opened, 1.30), .04), 'epoxy', br, [gp_Trsf(), move((-.40, 0, 0))]); add('Main contact, drive', box((-.98, Y0, 1.10), (-.18, -1.18, 1.50)), 'cabinet', ea)
    # capacitor and resistor stand on insulators at the potential of the bars
    add('Capacitor', box((-1.20, .38, .70), (.12, .88, 2.10)), 'film capacitor', hv); add('Capacitor, tie to the bars', box((-1.0, HB_, ZL-.05), (-.6, .38, ZL+.05)), 'copper', hv, [gp_Trsf(), move((0, 0, ZU-ZL))]); add('Resistor', box((.15, -.75, .70), (.70, -.20, 1.05)), 'resistor grid', hv); add('Resistor, tie to the bar', box((.35, -.20, .75), (.50, -HB_, .85)), 'copper', hv)
    P = [(XC, 0), (.35, 0), (-.30, 0), (-1.10, 0), (-1.1, .5), (-1.1, .76), (0, .5), (0, .76), (.25, -.65), (.6, -.65), (.25, -.30), (.6, -.30)]; add('Post insulator', zc(0, 0, .06, ZF, ZL-HB_), 'epoxy', br, [move((x, y, 0)) for x, y in P])
    add('Charger and control', box((1.25, Y0+.02, ZF), (1.86, -.95, 1.7)), 'cabinet', ea); return L
def places():
    """origin on the floor and turn of the four rooms; hand: right as drawn, left mirrored in x"""
    (r, y), (gx, gy) = EN_['switch'], JU['switch']; o = []
    for e, s in ((1, 'S'), (-1, 'P')): o += [(f'JSW-N-{s}', e*(EN_['x']+r), y, EN_['z0'], 180, 'right' if e > 0 else 'left'), (f'JSW-R-{s}', e*gx, gy, JU['z0'], -90*e, 'right' if e > 0 else 'left')]
    return o
if __name__ == '__main__':
    L = build(); print('Switch room'); m, c = schedule('jump_switch', L); 
    o_ = overlaps(L); [print('     ', *q) for q in o_]; check('no two parts in the same place', len(o_), not o_)
    for nm, q in (('closed', L), ('open', build(STR))): g = min((gap(p.all(), r.all()), p.name, r.name) for p in q if p.g == 'live' and p.name not in ('Bars out, inner tube', 'End of the lead, copper core') for r in q if r.g == 'earth'); check(f'live parts to earth, main contact {nm}', f'{g[0]:.2f} m: {g[1]} to {g[2]}', g[0] >= CL-1e-6)
    check('solid insulation, epoxy, 5 kV/mm assumed as limit', f'{U_/1e3/39:.1f} kV/mm at the bars, {U_/1e3/38:.1f} at the lead', U_/1e3/38 < 5)
    check('air gap of the open main contact', f'2 x {STR:.2f} m', 2*STR >= CL)
    A = (2*HB_)**2; At = pi*(.13**2-.065**2); Ar = pi*(.216**2-.171**2); rho, cv = 1.9e-8, 3.45e6; heat = lambda a: (I_/a)**2*rho*TS/cv; check(f'bars warm up in {TS:.0f} s without cooling', f'{heat(A):.0f} K bar, {heat(At):.0f} K inner tube, {heat(Ar):.0f} K outer tube', max(heat(A), heat(At), heat(Ar)) < 40)
    LL, LEN = 2e-7*(math.log(.16/.10)+.25), 539.; RQ = .25; EL = .5*LL*LEN*I_**2; C = 1e-3; f = 4e3; V0 = 1.3*I_/(2*pi*f*C); LT = LL*LEN; i, v, V1, eR, dt = I_, V0, 0., 0., 1e-7                          # lead, capacitor and resistor side by side after the interrupters are open; V0 added to the push of the lead, the worse sign
    for _ in range(200000): i -= v/LT*dt; v += (i-v/RQ)/C*dt; eR += v*v/RQ*dt; V1 = max(V1, abs(v))
    vc = 1.32*.5*1.4; print(f'   lead of set E: {LEN:.0f} m, core 100 and sleeve 160 mm radius; it holds {EL/1e6:.2f} MJ'); check('capacitor 1 mF', f'charged to {V0/1e3:.0f} kV, pulse 4 kHz, stray inductance at most {V0/(2*pi*f*1.3*I_)*1e6:.1f} uH; the lead lifts it to {V1/1e3:.0f} kV of 45 with {RQ} ohm beside it ({math.hypot(math.sqrt(2*EL/C), V0)/1e3:.0f} kV without); {.5*C*45e3**2/1e6/vc:.1f} MJ/m3 (1.2 assumed as limit)', V1 < 45e3 and .5*C*45e3**2/1e6/vc < 1.2)
    mR = next(p.m for p in L if p.name == 'Resistor')*1e3; check('resistor', f'{mR:.0f} kg, {RQ} ohm, takes {eR/1e6:.2f} MJ, {eR/mR/500:.0f} K warmer', eR/mR/500 < 100); E_RING = .17e12; ER = E_RING/2; print(f'   without the bypass the ring would send {ER/1e12:.2f} TJ through one room, at first {I_*U_/1e9:.0f} GW: the resistor would boil in {mR*8e6/(I_*U_)*1e3:.0f} ms. So the interrupters stay locked until the bypass is closed')
    print(f'   bypass closed, the ring runs on through the bars: {heat(A)/TS*60:.0f} K a minute; a jump takes about 65 s (cad/COORDINATION.md)'); Lr = 2*E_RING/(2*I_)**2; print(f'   ring as seen from both leads: {Lr:.0f} H. With never more than {U_/1e3:.0f} kV it fills in {Lr*2*I_/U_:.0f} s; at 60 s the voltage must reach {Lr*2*I_/60/1e3:.0f} kV (steady voltage)')
    F = 2e-7*I_**2/(2.7-ZU)*1.3/1e3; print(f'   push between bar and return: {F:.0f} kN over 1.3 m'); mo = I_*1.9*1.6; print(f'   field outside, loop of 3 m2 at most: 0.5 mT at about {(2e-7*mo/5e-4)**(1/3):.1f} m, steel of the room not counted')
    wt = m*G9; print(f'   weight {wt:.0f} kN on 12 m2, {wt/12:.1f} kPa')
    with open(f'{HERE}/jump_switch_connections.csv', 'w', newline='') as h: w = csv.writer(h); w.writerows([('what', 'x', 'y', 'z', 'direction', 'size'), ('Jump lead, coaxial', XC, 0, 3., 'up', 'jacket 0.60 m'), ('Bars out, tube in tube', -2.3, 0, ZU, 'to -x', 'copper 260/130 and 432/342 mm'), ('Control and charger supply', 1.55, -1.15, 1.7, 'up', 'open')])
    with open(f'{HERE}/jump_switch_places.csv', 'w', newline='') as h: w = csv.writer(h); w.writerow(('room', 'x', 'y', 'z', 'turned about z, degrees', 'hand')); w.writerows(places())
    [print('  ', *p) for p in places()]
    if not os.environ.get('NOSTEP'):
        print(write('jump_switch_right', build())); from OCP.gp import gp_Ax2 as _A2; M_ = gp_Trsf(); M_.SetMirror(_A2(pt((0, 0, 0)), gp_Dir(1, 0, 0))); Q = build()
        for p in Q: p.v *= len(p.at); p.shape = compound([moved(s, M_) for s in [p.shape.Moved(TopLoc_Location(t)) for t in p.at]]); p.at = [gp_Trsf()]
        print(write('jump_switch_left', Q))
    sys.exit(bool(BAD))
