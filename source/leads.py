"""The jump leads from the energy stores in the nacelle noses to the ring of the jump drive: one coaxial superconductor a side, a switch room at each end, and square ducts for the bars between switch and machine."""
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

def path(pts, R=3., step=.35):
    """points along the legs with round bends of radius R at the corners"""
    P = [V(p) for p in pts]; out = [P[0]]
    for a, b, d in zip(P, P[1:], P[2:]):
        u, w = (a-b).normalized(), (d-b).normalized(); h = math.acos(max(-1, min(1, -u.dot(w))))/2
        if h < .01: continue
        t = R*math.tan(h); m = b+(u+w).normalized()*(R/math.cos(h)); p, q = b+u*t-m, b+w*t-m; n = max(4, round(2*h*R/1.)); k = 2*h
        out += [m+(p*math.sin((1-i/n)*k)+q*math.sin(i/n*k))/math.sin(k) for i in range(n+1)]
    return out+[P[-1]]
def lead(s, pts, side=None, reach=.0, r=.30, words=('JUMP LEAD', 'NOT A HANDRAIL'), every=3.):
    """one coaxial lead, 0.60 m round with its vacuum jacket: the current goes out in the core and back in the sleeve, so there is next to no field outside. Bends of 3 m radius, a collar every 3 m; side and reach: where its brackets are fixed and how far that is from the middle"""
    P = path(pts)
    for t, n in ((s, 20), (col, 6)):
        fr = None; rings = []; old = t.M; t is col and t.mat(s.M)
        for i, p in enumerate(P):
            d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); u = (fr-d*fr.dot(d)).normalized() if fr else d.orthogonal().normalized(); fr = u; w = d.cross(u); rings += [p+(u*math.cos(2*math.pi*j/n)+w*math.sin(2*math.pi*j/n))*r for j in range(n)]
        fs = [(i*n+j, i*n+(j+1) % n, (i+1)*n+(j+1) % n, (i+1)*n+j) for i in range(len(P)-1) for j in range(n)]; t.shared(rings, fs, HULL, (.50, .44, .60), True) if t is s else [t.face([rings[q] for q in f]) for f in fs]; t.mat(old)
    run, k, along = 0., every/2, 0
    for a, b in zip(P, P[1:]):
        L = (b-a).length; d = (b-a)/L
        while k <= run+L:
            c = a+d*(k-run); cyl(s, c-d*.1, c+d*.1, r+.07, None, 20, PAINT, LEAD, True, False)
            if side: n = V(side); abs(n.dot(d)) < .5 and obox(s, c+n*r, d, n.cross(d).normalized(), n, .08, .14, reach-r, HULL, STEEL_D, 0, True)
            k += every
        if L > 5 and abs(d.z) < .5:
            for i in range(int(L//12)+1):
                c = a+d*L*(i+.5)/(int(L//12)+1)
                for n in (V((-d.y, d.x, 0)), V((d.y, -d.x, 0))): t = UP.cross(n).normalized(); o = c+n.normalized()*(r+.03); box(s, c, V([2.6 if abs(q) > .5 else 2*r+.05 if j < 2 else .34 for j, q in enumerate(d)]), PAINT, (.05, .09, .16)); text(s, words[0], .17, o+UP*.05, t, UP, PAINT, WHT, 2); text(s, words[1], .09, o-UP*.1, t, UP, PAINT, YEL, 2)
        run += L
def switch(s, c, name, ox=0., bread=1):
    """switch room, 4 x 3 x 3 m, front at -y, origin on the floor: cuts the lead off when it gets warm and sends the current through the resistor on the roof. ox: middle of the resistor"""
    CR, NV, RD = (.58, .52, .41), (.05, .09, .16), (.6, .05, .03); X = V((1, 0, 0)); S_ = V((0, -1, 0)); box(c, (0, 0, 1.5), (4, 3, 3))
    box(s, (0, .06, .1), (4, 2.88, .2), HULL, STEEL_D); box(s, (0, .06, 2.9), (4, 2.88, .2), HULL, STEEL_D); box(s, (0, 1.45, 1.5), (4, .1, 2.6), HULL, CR); [box(s, (e*1.94, .06, 1.5), (.12, 2.88, 2.6), HULL, CR) for e in (-1, 1)]
    box(s, (-1.45, -1.42, 1.5), (1.1, .12, 2.6), HULL, CR); box(s, (1.82, -1.42, 1.5), (.36, .12, 2.6), HULL, CR); box(s, (.37, -1.42, .5), (2.54, .12, .6), HULL, CR); box(s, (.37, -1.42, 2.65), (2.54, .12, .3), HULL, CR)      # front with a window
    for z in (.82, 2.48): box(s, (.37, -1.49, z), (2.7, .06, .09), PAINT, YEL)
    for x in (-.93, 1.67): box(s, (x, -1.49, 1.65), (.09, .06, 1.565), PAINT, YEL)
    box(s, (-1.45, -1.5, 1.2), (.86, .05, 1.95), PAINT, RD, .02); cyl(s, (-1.14, -1.52, 1.15), (-1.14, -1.62, 1.15), .05, None, 12, MECH, STEEL); text(s, 'NOT TODAY', .1, (-1.45, -1.53, 1.75), X, UP, PAINT, WHT, 2); text(s, 'NOT TOMORROW', .075, (-1.45, -1.53, 1.58), X, UP, PAINT, YEL, 2)
    box(s, (.37, 1.36, 1.6), (2.5, .06, 2.), PAINT, (.12, .13, .15)); box(s, (.37, -.2, 2.76), (2., .3, .06), WHITE)      # the switch: three blades and a very large lever
    for i in range(3):
        x = -.35+.72*i; [cyl(s, (x, 1.33, z), (x, .85, z), .11, .08, 14, MECH, (.70, .68, .62)) for z in (1.0, 2.1)]; box(s, (x, .78, 1.0), (.18, .16, .26), MECH, (.72, .30, .12)); box(s, (x, .78, 2.1), (.18, .16, .26), MECH, (.72, .30, .12)); box(s, (x, .74, 1.56), (.07, .1, 1.35), MECH, (.72, .30, .12))
    box(s, (.37, .62, 1.62), (1.75, .1, .1), PAINT, RD); cyl(s, (1.35, .62, 1.62), (1.35, .1, 1.95), .045, None, 10, MECH, STEEL); cyl(s, (1.35, .16, 1.91), (1.35, -.1, 2.08), .1, None, 14, PAINT, RD)
    for t, z, h, k in ((name, .16, 2.66, WHT), ('IF THE LEAD GETS WARM: CLICK', .1, .66, NV), ('THE LEVER IS FOR SHOW.  WE LIKE THE LEVER', .07, .48, RD)): text(s, t, z, (.37, -1.485, h), X, UP, PAINT, NV if k is WHT else k, 2)
    x0, z0 = ox, 3.0; box(s, (x0, .1, z0+.06), (1.9, 1.3, .12), MECH, GUN); box(s, (x0, .1, z0+.7), (1.8, 1.2, 1.15), HULL, (.62, .64, .66), .22); box(c, (x0, .1, z0+.7), (1.9, 1.3, 1.4))      # the resistor is a toaster
    for y in (-.18, .38): box(s, (x0, y, z0+1.28), (1.4, .2, .02), PAINT, BLK); box(s, (x0, y, z0+1.292), (1.3, .05, .012), EMBER)
    if bread: [box(s, (x0+.32*e, y, z0+1.45), (.56, .13, .5), CLOTH, (.62, .38, .14), .05) for e in (-1, 1) for y in (-.18, .38)]
    box(s, (x0+.93, .1, z0+.85), (.1, .3, .1), PAINT, BLK, .02); text(s, 'EMERGENCY RESISTOR', .13, (x0, -.51, z0+.86), X, UP, PAINT, NV, 2); text(s, 'TOAST FOR EVERYBODY', .1, (x0, -.51, z0+.62), X, UP, PAINT, RD, 2)
