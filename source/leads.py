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
                c = a+d*(min(max(round((run+L*(i+.5)/(int(L//12)+1))/every)*every, math.ceil((run+1.4)/every)*every), math.floor((run+L-1.4)/every)*every)-run)      # between two collars
                for n in (V((-d.y, d.x, 0)), V((d.y, -d.x, 0))): t = UP.cross(n).normalized(); o = c+n.normalized()*(r+.03); box(s, c, V([2.6 if abs(q) > .5 else 2*r+.05 if j < 2 else .34 for j, q in enumerate(d)]), PAINT, (.05, .09, .16)); text(s, words[0], .17, o+UP*.05, t, UP, PAINT, WHT, 2); text(s, words[1], .09, o-UP*.1, t, UP, PAINT, YEL, 2)
        run += L
def switch(s, c, name, ox=0., bread=1, h=1):
    """switch room, 4 x 3 x 3 m, front at -y, origin on the floor: cuts the lead off when it gets warm. The lead comes in through the roof at x +1, the bars leave through the side at x -2; h = -1: mirrored. Inside as in cad/equipment/jump_switch.py. ox: middle of the toaster on the roof"""
    CR, NV, RD, CU, PO = (.58, .52, .41), (.05, .09, .16), (.6, .05, .03), (.80, .36, .14), (.80, .76, .66); X = V((1, 0, 0)); box(c, (0, 0, 1.5), (4, 3, 3))
    def b(x0, y0, z0, x1, y1, z1, m=HULL, k=CR, ch=0.): box(s, (h*(x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0), m, k, *((ch,) if ch else ()))
    def z_(x, y, r, z0, z1, m=PAINT, k=CU, n=16): cyl(s, (h*x, y, z0), (h*x, y, z1), r, None, n, m, k)
    b(-2, -1.48, 0, 2, 1.5, .12, HULL, STEEL_D); b(-2, -1.48, 2.8, 2, 1.5, 3, HULL, STEEL_D); b(-2, 1.38, .12, 2, 1.5, 2.8); [b(x, -1.36, .12, x+.12, 1.38, 2.8) for x in (-2, 1.88)]
    b(-2, -1.48, .12, -.85, -1.36, 2.8); b(1.6, -1.48, .12, 2, -1.36, 2.8); b(-.85, -1.48, .12, 1.6, -1.36, .85); b(-.85, -1.48, 2.45, 1.6, -1.36, 2.8)      # front with a window
    for z in (.82, 2.48): b(-.98, -1.52, z-.045, 1.73, -1.48, z+.045, PAINT, YEL)
    for x in (-.89, 1.64): b(x-.045, -1.52, .865, x+.045, -1.48, 2.435, PAINT, YEL)
    dx = h*-1.45; b(-1.88, -1.53, .22, -1.02, -1.48, 2.2, PAINT, RD, .02); cyl(s, (h*-1.14, -1.53, 1.15), (h*-1.14, -1.63, 1.15), .05, None, 12, MECH, STEEL); text(s, 'NOT TODAY', .1, (dx, -1.54, 1.75), X, UP, PAINT, WHT, 2); text(s, 'NOT TOMORROW', .075, (dx, -1.54, 1.58), X, UP, PAINT, YEL, 2); text(s, '193,000 AMPERES', .06, (dx, -1.54, 1.36), X, UP, PAINT, WHT, 2)
    b(-.6, -.2, 2.77, 1.4, .1, 2.8, WHITE, WHT) if False else b(-1.6, -1.2, 2.75, .4, -1.0, 2.8, WHITE, WHT)
    z_(1, 0, .40, 1.55, 2.8, MECH, STEEL, 24); z_(1, 0, .128, .9, 1.55, HULL, (.62, .42, .10)); b(-1.175, -.1, .7, 1.15, .1, .9, PAINT, CU); b(-1.195, -.1, 1.7, .08, .1, 1.9, PAINT, CU)      # end of the lead, its insulator, lower and upper bar
    for i, x in enumerate((-.03, -.375, -.72, -1.065)):                                    # four vacuum switches that break the current, four above them that lead it back
        for z0, z1 in ((.9, 1.7), (1.9, 2.6)): z_(x, 0, .125, z0, z1, PAINT, PO, 18); [z_(x, 0, .14, q-.025, q+.025, PAINT, RD, 18) for q in (z0+.2, z1-.2)]
    b(-1.70, -.1, 2.6, .58, .1, 2.8, PAINT, CU); b(-1.86, -.24, 1.56, -1.70, .24, 2.8, PAINT, CU); cyl(s, (h*-1.70, 0, 1.8), (h*-1.19, 0, 1.8), .13, None, 20, PAINT, CU)
    for z in (.8, 1.8): b(-1.165, -.24, z-.08, -.01, -.1, z+.08, PAINT, CU)
    b(-1.165, -.32, .72, -.01, -.24, 1.88, PAINT, (.80, .42, .20)); [cyl(s, (h*x, -1.18, 1.3), (h*x, -.32, 1.3), .04, None, 10, PAINT, (.80, .62, .25)) for x in (-.38, -.78)]; b(-.98, -1.34, 1.1, -.18, -1.18, 1.5, PAINT, (.75, .77, .78))      # main contact, pulled to the front by its drive
    b(-1.2, .38, .7, .12, .88, 2.1, PAINT, (.12, .32, .50), .02); [b(-1., .1, z-.05, -.6, .38, z+.05, PAINT, CU) for z in (.8, 1.8)]; b(.15, -.75, .7, .7, -.2, 1.05, MECH, GUN); b(.35, -.2, .75, .5, -.1, .85, PAINT, CU)      # capacitor, resistor
    for x, y in ((1, 0), (.35, 0), (-.3, 0), (-1.1, 0), (-1.1, .5), (-1.1, .76), (0, .5), (0, .76), (.25, -.65), (.6, -.65), (.25, -.3), (.6, -.3)): z_(x, y, .06, .12, .7, HULL, (.62, .42, .10), 10)
    b(1.25, -1.34, .12, 1.86, -.95, 1.7, PAINT, (.75, .77, .78), .02); cyl(s, (h*1.42, -1.14, 1.7), (h*1.30, -1.14, 2.12), .035, None, 10, MECH, STEEL); cyl(s, (h*1.31, -1.14, 2.08), (h*1.26, -1.14, 2.28), .085, None, 14, PAINT, RD)      # charger, and the lever
    for t, z, q, k in ((name, .16, 2.64, NV), ('IF THE LEAD GETS WARM: CLICK', .1, .66, NV), ('THE LEVER IS FOR SHOW.  WE LIKE THE LEVER', .07, .46, RD), ('IT IS ON.  STAY OUT', .07, .3, NV)): text(s, t, z, (h*.37, -1.485, q), X, UP, PAINT, k, 2)
    x0, z0 = ox, 3.0; box(s, (x0, .1, z0+.06), (1.9, 1.3, .12), MECH, GUN); box(s, (x0, .1, z0+.7), (1.8, 1.2, 1.15), HULL, (.62, .64, .66), .22); box(c, (x0, .1, z0+.7), (1.9, 1.3, 1.4))      # the toaster stayed when the real resistor moved inside
    for y in (-.18, .38): box(s, (x0, y, z0+1.28), (1.4, .2, .02), PAINT, BLK); box(s, (x0, y, z0+1.292), (1.3, .05, .012), EMBER)
    if bread: [box(s, (x0+.32*e, y, z0+1.45), (.56, .13, .5), CLOTH, (.62, .38, .14), .05) for e in (-1, 1) for y in (-.18, .38)]
    box(s, (x0-h*.93, .1, z0+.85), (.1, .3, .1), PAINT, BLK, .02); text(s, 'TOAST FOR EVERYBODY', .11, (x0, -.51, z0+.88), X, UP, PAINT, RD, 2); text(s, 'THE REAL RESISTOR IS INSIDE.', .075, (x0, -.51, z0+.66), X, UP, PAINT, NV, 2); text(s, 'NOBODY TOLD THE TOASTER', .075, (x0, -.51, z0+.52), X, UP, PAINT, NV, 2)
