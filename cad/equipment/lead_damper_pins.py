"""Shear pins of the dampers of the lead loops, each with something that tells when it has sheared, and a catch that holds the damper after that. Starboard; port is the mirror image.
A damper that seizes would hold the loop back when it warms up; its pin then shears at 1.6 MN (lead_growth.py) and the loop is free, but that damper no longer holds a quick push.
First order, formulas from memory. LIFE SAFETY: an engineer has to check it.
usage: python lead_damper_pins.py [find]   find: reads the places of the dampers out of lead_exchangers.py anew (slow) and writes lead_dampers.csv"""
import csv, math, os, sys, numpy as np
from kit import *
import lead_exchangers                                                           # brings the steels into the list of materials
HERE = os.path.dirname(os.path.abspath(__file__)); pi = math.pi; BAD = []
PIN = 1.6e6; RM = 1000.; TAU = .58*RM                                           # N; MPa: pin of 42CrMo4, heat treated; it shears at about 0.58 of its strength
def check(n, v, ok): print(f"   {'ok  ' if ok else 'FAIL'} {n} {v}"); ok or BAD.append(n)
def find():
    import lead_exchangers as X; R = []; real = X.damper
    for bay in ('fore', 'aft'):
        def rec(a, b, bay=bay): R.append([bay, *(round(float(v), 4) for v in (*a, *b))]); return real(a, b)
        X.damper = rec; X.build(bay)
    X.damper = real
    with open(f'{HERE}/lead_dampers.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['bay', 'rod end x', 'y', 'z', 'cylinder end x', 'y', 'z']); c.writerows(R)
    print(len(R), 'dampers')
def one(a, b):
    """parts at the rod end of one damper: pin with two grooves, two break wires in a bore along it, box with the plug, catch"""
    a, b = np.array(a, float), np.array(b, float); u = (b-a)/np.linalg.norm(b-a); z = np.array((0, 0, 1.)); w = z if abs(u[2]) < .9 else np.array((1., 0, 0)); w = w-u*(w@u); w /= np.linalg.norm(w); v = np.cross(u, w); c = a+u*.04; P = lambda s, t=0., q=0.: tuple(c+w*s+v*t+u*q)
    dg = math.sqrt(PIN/2/(TAU*1e6)/pi*4); d = .060                                # diameter in the two grooves; the pin itself
    pin = cut(fuse(cyl(P(-.16), P(.16), d/2), cyl(P(.16), P(.172), d/2+.012)), *[cut(cyl(P(s-.004), P(s+.004), d/2+.001), cyl(P(s-.005), P(s+.005), dg/2)) for s in (-.105, .105)], cyl(P(-.14), P(.18), .004))
    wires = cyl(P(-.138), P(.172), .0015); box_ = cut(cyl(P(.172), P(.232), .035), cyl(P(.170), P(.222), .028)); plug = cyl(P(.232), P(.262), .012)
    fork = cut(fuse(*[prism([P(s, -.10, -.10), P(s, .10, -.10), P(s, .10, .10), P(s, -.10, .10)], tuple(w*.045)) for s in (-.155, .11)]), cyl(P(-.2), P(.2), d/2+.0005))
    catch = cut(fuse(*[prism([P(s, -.09, .10), P(s, .09, .10), P(s, .09, .30), P(s, -.09, .30)], tuple(w*.02)) for s in (-.20, .18)], prism([P(-.20, -.09, .28), P(.20, -.09, .28), P(.20, .09, .28), P(-.20, .09, .28)], tuple(u*.02))), cyl(P(-.3), P(.3), .125))
    return pin, wires, fuse(box_, plug), fork, catch, dg
def main():
    if 'find' in sys.argv: find()
    D = list(csv.reader(open(f'{HERE}/lead_dampers.csv')))[1:]; A = []; rows = []
    for bay in ('fore', 'aft'):
        Q = [one([float(v) for v in r[1:4]], [float(v) for v in r[4:7]]) for r in D if r[0] == bay]
        for i, nm, mat, col in ((0, 'shear pins of the dampers, 60 mm with two grooves', 'steel S690QL', (.75, .20, .20)), (1, 'two break wires in each pin', 'copper', None), (2, 'box with the plug of the two wires, on the head of each pin', 'aluminium 2219', (.90, .75, .20)), (3, 'forks that hold the pin', 'steel S355', None), (4, 'catch: holds the damper in its place when the pin is gone', 'steel S355', (.30, .45, .75))): A.append(Part(f'{bay}: {nm}', compound([q[i] for q in Q]), mat, None, col))
        rows += [[bay, *r[1:4], f'{bay} damper {n+1}', 'two wires, one alarm each; both open: pin sheared, no start of the reactor'] for n, r in enumerate(r for r in D if r[0] == bay)]
    dg = Q[0][5]; n = len(D); check('pin shears where it should', f'{PIN/1e6:.1f} MN in two grooves of {dg*1e3:.1f} mm, steel of {RM:.0f} MPa; the push it has to hold is 1.37 MN: {1.37/1.6*100:.0f} % of that', 1.37e6 < PIN*.9)
    check('pin does not bend before it shears', f'{PIN/2*.0125*32/pi/dg**3/1e6:.0f} MPa in a groove, fork 12.5 mm beside the eye; {1.5*RM:.0f} is what a short round pin bears in bending before it yields through', PIN/2*.0125*32/pi/dg**3/1e6 < 1.5*RM)
    check('fork', f'{PIN/2/(.045*.060)/1e6:.0f} MPa on the bore of each cheek, 45 mm thick, S355', PIN/2/(.045*.060)/1e6 < 355*1.5)
    print(f'   {n} dampers a side, {2*n} wires. A wire is 3 mm of copper in a bore of 8 mm along the pin, glued in; the pin parts by more than 5 mm when it shears, because the catch lets the eye go 20 mm')
    print('   one wire open: fault of the wire, look at it. Both open: the pin has sheared; that damper holds no quick push any more, and no start before a new pin is in')
    schedule('lead_damper_pins', A)
    with open(f'{HERE}/lead_damper_pins.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['bay', 'x', 'y', 'z', 'pin', 'signal']); c.writerows(rows)
    if not os.environ.get('NOSTEP'): print(write('lead_damper_pins', A))
    print('failed:', BAD or 'none')
if __name__ == '__main__': main()
