"""Hydrogen tap DN25 on a main engine: feeds the turbine of LP-32 once the first engine runs (set P). Same axes as engine.py: swing at zero, bell towards -y. Only the main engines have it; there the ring for cooling out gets a hole of 27 mm at the foot of the pipe. The small engines stay as in engine.step.
usage: python engine_tap.py   (NOSTEP=1: checks only)   writes step/engine_tap.step"""
from kit import *
import engine as E, gas_loop as GL
from generators import overlaps, extent
RO, RI, Y, Z1, YF, ZE = .01685, .01365, -.39, -.62, .06, -1.09; NI = 'nickel alloy'; HO = 'metal hose with braid'; MAT[HO] = (3500., (.62, .64, .60)); BAD = []
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
def tap():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); c = lambda a, b, r: cyl((0, Y, a), (0, Y, b), r); R_ = .0905
    add('Tap, pipe DN25 from the ring', cut(c(-(E.Q.RC+.0995), -.3205, RO), cyl((0, Y-1, 0), (0, Y+1, 0), E.Q.RC+.1002), c(-1, 0, RI)), NI)
    add('Tap, shut-off valve that lowers the pressure to 7 MPa', cut(fuse(c(-.40, -.32, .040), cyl((0, Y, -.36), (0, Y-.13, -.36), .028), cyl((0, Y-.13, -.36), (0, Y-.24, -.36), .040)), c(-1, 0, RI)), 'steel 304L', None, (.20, .45, .70))
    b = .09; add('Tap, pipe after the valve', GL.pipe([(0, Y, -.4005), (0, Y, Z1), (0, Y+.12, Z1)], RI, RO, b), NI); hose = lambda p, q: cut(cyl(p, q, .026), cyl(p, q, .0130))
    add('Tap, hose DN25 along the engine', hose((0, Y+.1205, Z1), (0, YF-.1005, Z1)), HO); add('Tap, elbow between the hoses', GL.pipe([(0, YF-.10, Z1), (0, YF, Z1), (0, YF, Z1-.10)], RI, RO, b), NI); add('Tap, hose DN25 across', hose((0, YF, Z1-.1005), (0, YF, ZE+.1005)), HO)
    add('Tap, non-return valve, on the fixed side', cut(cyl((0, YF, ZE), (0, YF, ZE+.10), .036), cyl((0, YF, -2), (0, YF, 0), RI)), 'steel 304L', None, (.85, .65, .20)); return L
def main():
    L = tap(); m, c = schedule('engine_tap', L); G_ = E.engine(); ring = [p for p in G_ if p.name == 'Ring for cooling out'][0]; ov = overlaps(L+[p for p in G_]); [print('  hit', *q[:2], f'{q[2]*1e6:.1f} cm3') for q in ov]; check('tap and engine, no two parts in the same place', len(ov), not ov)
    near = min((gap(p.all(), q.all()), p.name, q.name) for p in L[1:] for q in G_); check('free round the tap', f'{near[0]*1e3:.0f} mm, {near[1]} at {near[2]}', near[0] > .02)
    A = pi*RI**2; q = .15; pr = E.Q.pumps()['ph2']; T = 30+sum(E.Q.heat()[1:])*1e3/E.Q.MH/15
    for p in (5.5e6, 7e6): v = q/(p/4124/T)/A; check(f'0.15 kg/s of hydrogen at {T:.0f} K and {p/1e6:.1f} MPa', f'{v:.0f} m/s', v < 60)
    k = (RO-(RO-RI)/2)/(RO-RI); check('pipe up to the valve, full pressure of the pump', f'{pr/1e6:.1f} MPa in the pipe, {pr*k/1e6:.0f} MPa of 200 in its wall', pr*k < 200e6)      # a hose DN25 does not hold that, so the valve sits before the hose
    a = math.radians(6); p = (Y+.12, Z1); dy, dz = -p[1]*a, abs(p[0])*a; l1, l2 = (YF-.1005)-(Y+.1205), (Z1-.1005)-(ZE+.1005)
    # small angle sideways: a hose clamped at both ends and pushed sideways by d in a length l bends to r = l*l/(6 d)
    r2 = l2**2/6/dy; r1 = l1**2/6/math.hypot(dz, .001); check('hoses at 6 degrees of swing', f'{dy*1e3:.0f} mm along the engine, taken by the {l2*1e3:.0f} mm hose across, bend {r2*1e3:.0f} mm; {dz*1e3:.0f} mm across, taken by the {l1*1e3:.0f} mm hose along, bend {r1*1e3:.0f} mm; makers ask about 150', min(r1, r2) > .15)
    print(f'   tap leaves the ring at (0, {Y}, {-(E.Q.RC+.10):.3f}) towards -z; connection of the ship at (0, {YF}, {ZE}), pipe 33.7 x 3.2, direction -z; {m*1e3:.0f} kg')
    print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP') and not BAD: print(write('engine_tap', L))
    sys.exit(len(BAD))
if __name__ == '__main__': main()
