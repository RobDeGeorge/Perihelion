"""The jump leads: a closed steel duct with two superconductors side by side, from the energy stores in the nacelle noses to the ring of the jump drive."""
from hall_kit import *
STEEL_D = (.34, .30, .42); LEAD = (.82, .30, .05)
def duct(s, pts, r, coll=True, every=8., words=('JUMP LEADS', 'NOT A HANDRAIL')):
    """square duct through the points, every leg along one axis; r: half its width"""
    P = [V(p) for p in pts]
    for k, (a, b) in enumerate(zip(P, P[1:])):
        d = (b-a).normalized(); a = a+d*(r if k else 0); b = b+d*(r if k < len(P)-2 else 0); lo, hi = V(map(min, a, b)), V(map(max, a, b)); q = V([0 if abs(c) > .5 else r for c in d]); box(s, (lo+hi)/2, hi-lo+2*q, HULL, STEEL_D, .06)
        if coll: old = col.M; col.mat(s.M); box(col, (lo+hi)/2, hi-lo+2*q); col.mat(old)
        L = (b-a).length; m = int(L//every)
        for i in range(m+1):
            c = a+d*(L*(i+.5)/(m+1)); q2 = V([.09 if abs(u) > .5 else r+.07 for u in d]); box(s, c, 2*q2, PAINT, LEAD, .02)
            if abs(d.z) < .5 and L > 5 and i % 2 == 0:
                for n in (V((-d.y, d.x, 0)), V((d.y, -d.x, 0))): t = UP.cross(n); o = c+d*1.7+n*(r+.012); text(s, words[0], r*.5, o+UP*r*.3, t, UP, PAINT, WHT, 2); text(s, words[1], r*.3, o-UP*r*.45, t, UP, PAINT, YEL, 2)
