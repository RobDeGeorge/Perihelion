"""The two rooms with liquid oxygen between the propellant halls, each 78 x 22 m. SIDE=U: the upper one, deck 21 with a gallery on deck 17, three round tanks painted like pool balls.
SIDE=L: the lower one on deck 32, nine tanks stacked like barrels in a cellar. Same origin, axes and deck grid as the shell; not mirrored.
Writes interior_oxy_<u|l>.glb, its collider and hall_oxy_<u|l>.json.   usage: SIDE=U python build_oxy_room.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import os, json, halls, mach, cabin, stores, pods, escape
SIDE = os.environ.get('SIDE', 'U'); UPR = SIDE == 'U'; H = halls.OXY; HX, YA, YB, WY, WL = (H[k] for k in ('hx', 'y0', 'y1', 'way_y', 'wall')); F, C = H['up' if UPR else 'low']; G = H['walk']; DZ = G if UPR else F
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); OAK = (.36, .20, .09); COPPER = (.72, .30, .12); BRASS = (.62, .42, .12); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.80, .32, .38); SKYB = (.12, .32, .50); COAL = (.025, .025, .03); BAIZE = (.03, .26, .13); IVORY = (.80, .77, .68); BRICKS = (.30, .12, .07); ICE = (.50, .70, .82)
sh, tk, wk, pr = [Sec('Oxy_'+n) for n in ('Shell', 'Tanks', 'Works', 'Props')]; ITEMS = []; SOCK = []; R.seed(81 if UPR else 82)
XV, YV = V((1, 0, 0)), V((0, 1, 0)); _ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n)
    if w > 4: [obox(s, o-n*.14+r*e*w*.4+UP*(dz-.05), r, UP, n, .06, .06, .55, MECH, STEEL) for e in (-1, 1) for dz in (-h*.3, h*.3)]; o = o+n*.38      # wide boards stand off the wall, in front of the ribs
    obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def put(x, y, z, a, fn, s=None): place(s or pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)

# ================================================================== SHELL
LV = [(F, .3, MECH, (.12, .12, .13)), (F+1., .3, PAINT, YEL), (F+1.3, .12, HULL, CREAM), (F+14, .12, PAINT, BAIZE), (F+15.2, .12, HULL, shade(CREAM, .85)), (C, .12, HULL, OFF)] if UPR else [(F, .25, HULL, shade(BRICKS, 1.3)), (F+1.2, .25, PAINT, OAK), (F+1.5, .1, HULL, shade(BRICKS, 2.)), (F+13, .1, HULL, shade(BRICKS, 1.6)), (C, .1, HULL, OFF)]
P_ = [(-HX, YA), (HX, YA), (HX, YB), (-HX, YB)]
for (ax, ay), (bx, by) in zip(P_, P_[1:]+P_[:1]):
    a, b = V((ax, ay, 0)), V((bx, by, 0)); t = (b-a).normalized(); n = V((-t.y, t.x, 0)); L = (b-a).length; m = round(L/5.5); at = lambda u, d, z: a+t*u+n*d+UP*z
    for i in range(m):
        u0, u1 = L*i/m, L*(i+1)/m; q = R.uniform(.93, 1.05)
        for (z0, d0, mat, c), (z1, d1, *_) in zip(LV, LV[1:]):
            k = max(1, round((z1-z0)/6))
            for j in range(k): za, zb = lerp(z0, z1, j/k), lerp(z0, z1, (j+1)/k); fc(sh, [at(u0, d0, za), at(u1, d0, za), at(u1, d0, zb), at(u0, d0, zb)], n, mat, shade(c, q*R.uniform(.97, 1.03)))
            if d0 > d1: fc(sh, [at(u0, d0, z1), at(u1, d0, z1), at(u1, d1, z1), at(u0, d1, z1)], UP, mat, c)
        if i and abs(t.x) > .5: obox(sh, at(u0, 0, F), t, n, UP, .3, .45, C-F, HULL, GREY if UPR else shade(OAK, 1.1)); obox(col, at(u0, 0, F), t, n, UP, .3, .45, C-F, HULL, OFF); [obox(sh, at(u0, .45, zz), t, UP, n, .08, 1.3, .04, BAY, OFF) for zz in ((F+6, F+21.5) if UPR else ())]
    fc(col, [at(0, .02, F), at(L, .02, F), at(L, .02, C), at(0, .02, C)], n, HULL, OFF)
nx, ny = 18, 5
for i in range(nx):
    for j in range(ny):
        x0, x1, y0, y1 = -HX+2*HX*i/nx, -HX+2*HX*(i+1)/nx, YA+(YB-YA)*j/ny, YA+(YB-YA)*(j+1)/ny
        fc(sh, [(x0, y0, F), (x1, y0, F), (x1, y1, F), (x0, y1, F)], UP, CLOTH if UPR else HULL, shade(BAIZE, R.uniform(.96, 1.03)) if UPR else shade((.44, .36, .30), R.uniform(.85, 1.1))); fc(sh, [(x0, y0, C), (x1, y0, C), (x1, y1, C), (x0, y1, C)], -UP, HULL, shade(STEEL, R.uniform(.42, .6)))
for z, n in ((F, UP), (C, -UP)): fc(col, [(*p, z) for p in P_], n, HULL, OFF)
for i in range(1, 13):                                                                     # roof beams, lamps between them
    x = -HX+2*HX*i/13; box(sh, (x, (YA+YB)/2, C-.5), (.5, YB-YA, 1.), HULL, GREY if UPR else shade(OAK, 1.2)); box(sh, (x, (YA+YB)/2, C-1.02), (.9, YB-YA, .06), HULL, GREY if UPR else shade(OAK, 1.1))
    if i < 13 and i % 2: [box(sh, (x+3, y, C-.3), (.9, 5., .4), HULL, (.12, .12, .13), .06) or box(sh, (x+3, y, C-.52), (.66, 4.7, .06), WHITE if UPR else BAY) for y in (YA+5.5, YB-5.5)]
for k in (-1, 1):                                                                          # ways in, 3 m through the wall
    T = lambda x, v, z: V((k*x, WY+v, DZ+z)); fc(sh, [T(HX, -.96, 0), T(WL, -.96, 0), T(WL, .96, 0), T(HX, .96, 0)], UP, FLOOR, STEEL, True); fc(sh, [T(HX, -.96, 2.6), T(WL, -.96, 2.6), T(WL, .96, 2.6), T(HX, .96, 2.6)], -UP, HULL, GREY, True); box(sh, T(HX+1.5, 0, 2.57), (2., .3, .05), WHITE)
    for g in (-1, 1): fc(sh, [T(HX, g*.96, 0), T(WL, g*.96, 0), T(WL, g*.96, 1.2), T(HX, g*.96, 1.2)], (0, -g, 0), PAINT, SKYB); fc(sh, [T(HX, g*.96, 1.2), T(WL, g*.96, 1.2), T(WL, g*.96, 2.6), T(HX, g*.96, 2.6)], (0, -g, 0), HULL, CREAM); fc(col, [T(HX, g*.96, 0), T(WL, g*.96, 0), T(WL, g*.96, 2.6), T(HX, g*.96, 2.6)], (0, -g, 0), HULL, OFF); solid(sh, T(HX-.4, g*.96, 0), T(HX, g*1.3, 2.9), PAINT, YEL)
    solid(sh, T(HX-.4, -.96, 2.6), T(HX, .96, 2.9), PAINT, YEL); sign(sh, T(HX-.14, 0, 3.4), (-k, 0, 0), 2.7, .6, [('FUEL HALL '+('ONE' if k > 0 else 'TWO')+'  WAY OUT', .2, 0)], GO)
    sign(sh, T(HX+1.5, .955, 1.7), (0, -1, 0), 2.4, .8, [('OXYGEN AHEAD', .2, .2), ('EVERYTHING BURNS IN IT', .13, -.04, YEL), ('EVEN YOUR SANDWICH', .13, -.25)], DRED, WHT, .02)
    sign(sh, T(HX+1.5, -.955, 1.7), (0, 1, 0), 2.4, .8, [('ONE DOOR AT A TIME', .18, .2), ('HYDROGEN AND OXYGEN HAVE MET BEFORE', .085, -.04, YEL), ('IT WAS LOUD', .13, -.25)], NAVY, WHT, .02)
    print('door cut', [escape.cut(s, escape.frame((k*HX, WY, DZ), (-k, 0)), (-.955, -.38, .012), (.955, .8, 2.595)) for s in (sh, col)])

# ------------------------------------------------------------------ ways out through the bow wall to stairs P, sheet A-297
O_ = halls.OXY_OUT; OX, OH, OD, YL, YE = (O_[k] for k in ('x', 'half', 'door', 'lock', 'end')); xa, xb = OX-OH, OX+OH; GREEN_ = (.10, .42, .24)
def out_way(z, sill, n):
    f = z+sill; T = escape.frame((OX, YB, z), (0, -1)); top = f+2.4; print('way out', z, 'faces cut', [escape.cut(s, T, (-OD, -.5, sill+.012), (OD, .3, sill+2.1)) for s in (sh, col)])
    for k in (-1, 1): solid(sh, (OX+k*OD, YB-.40, f), (OX+k*(OD+.19), YB+.03, f+2.1), PAINT, YEL)
    solid(sh, (OX-OD-.19, YB-.40, f+2.1), (OX+OD+.19, YB+.03, f+2.28), PAINT, YEL); box(sh, (OX, YB-.42, f+2.19), (.9, .05, .07), GREEN); sign(sh, (OX, YB-.33, f+2.62), -YV, 1.9, .56, [('STAIRS P', .24, .10), ('WAY OUT.  NO HYDROGEN', .11, -.14, YEL)], GO)
    for y0, y1 in ((YB+.17, YB+.30), (YL-.17, YL-.07), (YL+.07, YL+.17)):                     # walls the leaves slide into
        for k in (-1, 1): solid(sh, (OX+k*OD, y0, f), (OX+k*OH, y1, f+2.1), HULL, CREAM)
        solid(sh, (xa, y0, f+2.1), (xb, y1, top), HULL, CREAM); sill and solid(sh, (xa, y0, z), (xb, y1, f-.3), HULL, GREY)
    for e, x in ((1, xa), (-1, xb)):
        solid(sh, (x, YB+.17, z), (x-e*.1, YE, top), HULL, CREAM); a = YB+.31, YL-.18
        box(sh, (x+e*.006, sum(a)/2, f+.62), (.012, a[1]-a[0], .5), PAINT, SKYB); box(sh, (x+e*.03, sum(a)/2, f+.10), (.06, a[1]-a[0], .2), PAINT, NAVY)
    ye = YL+.4 if sill else YE; solid(sh, (xa, YB, f-.3), (xb, ye, f), HULL, GREY); quad(sh, xa, YB, xb, ye, f+.004, FLOOR, STEEL); solid(sh, (xa, YB+.17, top), (xb, YE, top+.1), HULL, GREY)
    if sill:
        solid(sh, (xa, YL+.17, z-.2), (xb, YE, z), HULL, GREY); quad(sh, xa, YL+.17, xb, YE, z+.004, FLOOR, STEEL); flight(wk, OX-.6, OX+.6, YL+.4, YL+.4+.28*n, f, z); solid(sh, (xa, YE-.1, z+2.6), (xb, YE, top), HULL, CREAM)
        yp = YB-.92; solid(wk, (OX-.70, yp, f-.12), (OX+.70, YB-.1, f), HULL, GREY); quad(wk, OX-.7, yp, OX+.7, YB-.1, f+.005, FLOOR, STEEL); flight(wk, OX-.6, OX+.6, yp-.28*n, yp, z, f)
        for k in (-1, 1): rail(wk, (OX+k*.65, yp, f), (OX+k*.65, YB-.42, f)); cyl(wk, (OX+k*.62, yp+.1, z), (OX+k*.62, yp+.1, f-.1), .05, None, 8, MECH, STEEL); cyl(col, (OX+k*.62, yp+.1, z), (OX+k*.62, yp+.1, f-.1), .05, None, 5)
        sign(wk, (xb-.004, YE-1.1, z+2.35), (-1, 0, 0), 1.3, .6, [('NO LIFT', .19, .10), ('THE LIFT WAS ASKED.  IT SAID NO', .075, -.12, YEL)], NAVY, WHT, .02)
    # the lock: first make the pressure equal, then the leaf slides
    ym = (YB+YL)/2+.05; sign(wk, (xa+.004, ym, f+1.52), (1, 0, 0), 1.7, .84, [('LOCK', .26, .24, YEL), ('ONE DOOR AT A TIME', .13, 0), ('THEY ARE NOT ON SPEAKING TERMS', .075, -.17), ('VALVE FIRST.  THEN DOOR.  THEN PANIC', .07, -.30)], NAVY, WHT, .02)
    sign(wk, (xb-.004, ym, f+1.52), (-1, 0, 0), 1.7, .84, [('YOUR CLOTHES ARE FULL OF OXYGEN', .10, .26, YEL), ('AIR THEM FOR 15 MINUTES', .10, .08), ('NO SPARKS.  NO SMOKING.', .10, -.09), ('NO TAP DANCING', .10, -.26)], DRED, WHT, .02)
    for y in (YB+.62, YL-.50): cyl(wk, (xb-.10, y, f+.25), (xb-.10, y, f+1.2), .04, None, 10, PAINT, SKYB); handwheel(wk, (xb-.12, y, f+1.12), (-1, 0, 0), .11); cyl(wk, (xb-.012, y, f+1.5), (xb-.04, y, f+1.5), .09, None, 18, PAINT, WHT); box(wk, (xb-.045, y, f+1.53), (.004, .012, .07), PAINT, DRED)
    for y in (ym, (YL+YE)/2+.1): box(sh, (OX, y, top-.03), (.3, 1.4, .06), WHITE)
    UPR or SOCK.append((f'Light_Room_Way_Steps', V((OX+1.6, YB-1.0, f+2.3)))); UPR or box(sh, (OX+1.6, YB-.16, f+2.3), (.7, .12, .14), WHITE)
    SOCK.extend([(f'Light_Room_Lock{z:.0f}', V((OX, ym, top-.35))), (f'Light_Room_Out{z:.0f}', V((OX, (YL+YE)/2+.1, top-.35)))])
[out_way(*q) for q in O_['levels'] if F <= q[0] < C]

if UPR:
    # ============================================================== THREE BALLS
    CY, CZ, RB = -288.6, F+12.5, 8.5; T1 = round(4/3*math.pi*(RB-.3)**3*1.141/10)*10; print('tonnes each', T1)
    BALLS = ((-26., 1, (.80, .52, .04)), (0., 8, COAL), (26., 9, (.80, .52, .04)))
    def cap(x, d, r0, ang, c):
        """round patch on a ball, middle towards d"""
        q = V((0, 0, 1)).rotation_difference(V(d).normalized()).to_matrix().to_4x4(); old = tk.M; tk.mat(M.Translation((x, CY, CZ)) @ q); lathe(tk, (0, 0, 0), [(r0*math.sin(ang*(1-i/5)), r0*math.cos(ang*(1-i/5))) for i in range(6)], 40, PAINT, c, True); tk.mat(old)
    for x, no, c in BALLS:
        N = 20; pf = [(RB*math.cos(-math.pi/2+math.pi*i/N), RB*math.sin(-math.pi/2+math.pi*i/N)) for i in range(N+1)]
        if no < 9: lathe(tk, (x, CY, CZ), pf, 64, PAINT, c, True)
        else: lathe(tk, (x, CY, CZ), pf[:8], 64, PAINT, IVORY, True); lathe(tk, (x, CY, CZ), pf[7:14], 64, PAINT, c, True); lathe(tk, (x, CY, CZ), pf[13:], 64, PAINT, IVORY, True)
        for d in ((0, -1, .32), (0, 1, .32), (0, -.75, -.66), (.35, .3, 1)):               # the number, where people look from
            d = V(d).normalized(); cap(x, d, RB+.03, .34, IVORY); r = UP.cross(d).normalized(); u = d.cross(r); text(tk, str(no), 3.2, V((x, CY, CZ))+d*(RB+.06), r, u, PAINT, COAL, 3)
        for i in range(10):                                                                # it hangs in its legs at the middle, like all round tanks
            a = 2*math.pi*(i+.5)/10; q = V((x+(RB+.12)*math.cos(a), CY+(RB+.12)*math.sin(a), 0)); cyl(tk, q+UP*F, q+UP*(CZ+.6), .42, None, 14, HULL, CREAM); cyl(tk, q+UP*(CZ+.6), q+UP*(CZ+.85), .42, .1, 14, HULL, CREAM); cyl(tk, q+UP*F, q+UP*(F+.2), .75, None, 14, MECH, GUN); cyl(col, q+UP*F, q+UP*(CZ+.6), .44, None, 6); b = 2*math.pi*(i+1.5)/10; q2 = V((x+(RB+.12)*math.cos(b), CY+(RB+.12)*math.sin(b), 0)); cyl(tk, q+UP*(F+(.8 if i % 2 else 8.5)), q2+UP*(F+(8.5 if i % 2 else .8)), .09, None, 6, MECH, STEEL, False)
        lathe(col, (x, CY, CZ), [(RB*math.cos(a), RB*math.sin(a)) for a in [-math.pi/2+math.pi*i/8 for i in range(9)]], 16)
        pipe(tk, [(x, CY, CZ-RB+.2), (x, CY, F+3.0), (x, YB-.5, F+3.0)], .4, ICE)      # high enough to walk under: the way out runs along this wall
        pipe(tk, [(x, CY, CZ+RB-.1), (x, CY, C-1.9), (x, YA+.6, C-1.9)], .3, ICE)
    pipe(wk, [(-HX, YA+.6, C-1.9), (HX, YA+.6, C-1.9)], .35, ICE); pipe(wk, [(-HX, YB-.5, F+3.0), (OX-1.7, YB-.5, F+3.0), (OX-1.7, YB-.5, F+5.9), (OX+1.7, YB-.5, F+5.9), (OX+1.7, YB-.5, F+3.0), (HX, YB-.5, F+3.0)], .45, ICE)      # over the door to stairs P
    # the room is the table: cushions and pockets
    for y, d in ((YA, 1), (YB, -1)):
        for x0, x1 in ((-36.6, -1.9), (1.9, 36.6)) if d > 0 else ((-36.6, -1.9), (1.9, OX-.8), (OX+.8, 36.6)): box(sh, ((x0+x1)/2, y+d*.75, F+.4), (x1-x0, .9, .8), CLOTH, shade(BAIZE, 1.2), .12); box(col, ((x0+x1)/2, y+d*.75, F+.4), (x1-x0, .9, .8)); [cabin.blob(sh, (lerp(x0, x1, u), y+d*.3, F+1.6), (.22, .22, .06), PAINT, IVORY, 1, 8) for u in (.25, .5, .75)]
    for x, y in [(a, b) for a in (-37.4, 0, 37.4) for b in (YA+1.5, YB-1.5)]: cabin.disc(sh, (x, y, F+.012), (1, 0, 0), YV, 1.35, PAINT, COAL, 32); stores.torus(sh, (x, y, F+.03), (1, 0, 0), YV, 1.38, .07, BRASS, 32, 6)
    # gallery on deck 17, stairs to the floor
    L0, L1, M0, M1, SA, SB = 10.9, 12.3, 12.5, 13.9, -293.4, -287.
    from shapely.geometry import box as rect, Point, LineString
    from shapely.ops import unary_union
    from mathutils.geometry import tessellate_polygon
    Q = unary_union([rect(-HX, YA, HX, YA+2.8), rect(-HX, YB-2.5, HX, YB), *[rect(min(k*36.4, k*HX), YA, max(k*36.4, k*HX), YB) for k in (1, -1)], rect(-14.6, YA, -11.4, YB), rect(14.2, YA, 16.4, YB), rect(L0-.3, YA, 14.3, SA)]); Z = G; t_ = .24; rg = [list(Q.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in Q.interiors]; fl = [p for r in rg for p in r]
    for tr in tessellate_polygon([[V((*p, 0)) for p in r] for r in rg]): P = [fl[i] for i in tr]; fc(wk, [(*p, Z) for p in P], UP, FLOOR, STEEL, True); fc(wk, [(*p, Z-t_) for p in P], -UP, HULL, GREY, True)
    for r in rg[1:]:
        for a, b in zip(r, r[1:]+r[:1]):
            if abs(a[1]-SA) < .1 and abs(b[1]-SA) < .1: segs = [((L0-.3, SA), (M0-.1, SA)), ((M1+.05, SA), (14.3, SA))]
            else: segs = [(a, b)]
            a, b = V((*a, Z)), V((*b, Z)); d = (b-a).normalized(); n = V((d.y, -d.x, 0)); m = (a+b)/2; n = -n if Q.contains(Point(m.x+n.x*.05, m.y+n.y*.05)) else n; fc(wk, [a, b, b-UP*t_, a-UP*t_], n, PAINT, YEL)
            for u, v in segs: (V((*u, 0))-V((*v, 0))).length > .1 and rail(wk, V((*u, Z))-n*.05, V((*v, Z))-n*.05)
    for i in range(4):
        z0, z1 = F+4.*i, F+4.*(i+1); up = i % 2 == 0; flight(wk, *((L0, L1) if up else (M0, M1)), *((SA, SB) if up else (SB, SA)), z0, z1)
        if i == 3: continue
        y0, y1 = (SB, SB+1.6) if up else (SA-1.6, SA); solid(wk, (L0-.1, y0, z1-.2), (M1+.1, y1, z1), HULL, GREY); quad(wk, L0-.1, y0, M1+.1, y1, z1+.006, FLOOR, STEEL); rail(wk, (L0-.05, y1 if up else y0, z1), (M1+.05, y1 if up else y0, z1)); [rail(wk, (x, y0, z1), (x, y1, z1)) for x in (L0-.05, M1+.05)]
    for x in (L0-.25, M1+.25): [solid(wk, (x-.12, y-.12, F), (x+.12, y+.12, G-.25), HULL, SKYB) for y in (SB+1.75,)]
    for x in range(-36, 37, 6):
        for y, k in ((YA, 1), (YB, -1)): cyl(wk, (x, y+k*2.4, G-.3), (x, y+k*.1, G-3.2), .1, None, 6, PAINT, SKYB, False)
    # things to read and to play with
    sign(wk, (0, YA+.14, G+2.6), YV, 9., 2.6, [('PLEASE DO NOT BREAK', .8, .55), (f'EACH BALL HOLDS {T1:,} TONNES OF OXYGEN', .32, -.35, YEL), ('THE EIGHT GOES LAST', .26, -.9)], GO)
    sign(wk, (-25, YA+.14, G+2.4), YV, 4.6, 1.8, [('RULES', .34, .56, YEL), ('ONE FOOT ON THE FLOOR', .22, .12), ('OR A MAGNET', .22, -.18), ('NO JUMP SHOTS.  AGAIN.', .22, -.56)], NAVY); sign(wk, (25, YA+.14, G+2.4), YV, 4.6, 1.8, [('IF ONE ROLLS', .34, .5, YEL), ('OUT BY STAIRS P', .24, 0), ('THEN CALL THE REFEREE', .22, -.45)], DRED)
    a, b = V((-37.6, YB-3.4, F+.2)), V((-31.0, YB-.9, F+24.))
    for u0, u1, r0, r1, k in ((0, .02, .3, .32, COAL), (.02, .30, .32, .27, (.08, .03, .02)), (.30, .33, .27, .265, IVORY), (.33, .97, .265, .13, (.62, .42, .2)), (.97, .99, .13, .125, IVORY), (.99, 1., .125, .11, SKYB)): cyl(pr, a.lerp(b, u0), a.lerp(b, u1), r0, r1, 18, PAINT, k)
    cyl(col, a, a.lerp(b, .25), .35, None, 6)
    def chalk(s, c): box(s, (0, 0, .6), (1.3, 1.3, 1.2), PAINT, SKYB, .04); box(s, (0, 0, .5), (1.33, 1.33, .7), PAINT, NAVY); lathe(s, (0, 0, 1.2), [(.0, -.10), (.45, .012)], 24, PAINT, shade(SKYB, .7)); box(c, (0, 0, .6), (1.3, 1.3, 1.2)); text(s, 'CHALK', .3, (0, -.67, .5), (1, 0, 0), UP, PAINT, WHT, 2)
    put(-34.6, YB-4.6, F, .3, chalk); sign(wk, (-31.5, YB-.14, F+4.6), -YV, 3.6, 1.2, [('CUE: DO NOT USE', .3, .24), ('EXCEPT ON THE CAPTAINS ORDER', .15, -.12, YEL), ('OR FOR BANNERS', .15, -.36)], NAVY)
    def table(s, c):                                                                       # a normal pool table, 2.6 x 1.4 m
        box(s, (0, 0, .78), (2.6, 1.4, .14), CLOTH, BAIZE); [box(s, (0, k*.76, .83), (2.8, .14, .16), PAINT, WOOD, .02) for k in (-1, 1)]; [box(s, (k*1.36, 0, .83), (.14, 1.66, .16), PAINT, WOOD, .02) for k in (-1, 1)]; [box(s, (e*1.15, k*.6, .36), (.16, .16, .72), PAINT, WOOD, .02) for e in (-1, 1) for k in (-1, 1)]; box(c, (0, 0, .46), (2.9, 1.7, .92)); [cyl(s, (e*1.24*1., k*.66, .852), (e*1.24, k*.66, .856), .07, None, 14, PAINT, COAL) for e in (-1, 0, 1) for k in (-1, 1)]
        q = random.Random(8); [cabin.blob(s, (x, y, .88), (.03, .03, .03), PAINT, k, 1, 10) for x, y, k in ((-.7, .1, IVORY), (.4, -.2, COAL), (.6, .3, DRED), (.1, .4, YEL), (.9, 0, SKYB), (.75, -.45, GO), (-.2, -.5, ORANGE))]; cyl(s, (-1.5, .0, 1.02), (-.74, .1, .885), .014, .007, 8, PAINT, (.62, .42, .2))
    put(-13.4, -289.6, F, .25, table); put(-15.6, -287.0, F, 0, lambda s, c: (cyl(s, (0, 0, 0), (0, 0, .03), .2, None, 14, PAINT, BLK), cyl(s, (0, 0, .03), (0, 0, .7), .03, None, 8, MECH, STEEL), cyl(s, (0, 0, .7), (0, 0, .78), .19, None, 16, CLOTH, DRED), cabin.cat(s, 0, 0, .8)))
    sign(wk, (-13.5, YB-.14, F+4.8), -YV, 6., 3., [('SCORES SINCE LAUNCH', .42, 1.05, YEL), ('ENGINES 212     GALLEY 212', .3, .4), ('BRIDGE 3 (THEY OWN THE TABLE)', .24, -.08), ('THE CAT 1', .3, -.52), ('BALLS LOST IN SPACE: 14', .22, -1.05, YEL)], COAL)
    for i, (x, y, a) in enumerate(((13., YB-1.2, 0), (17.8, YB-1.0, .2))): put(x, y, G, a, lambda s, c: mach.deckchair(s, 0, 0, 0))
    sign(wk, (15.3, YB-.14, G+2.2), -YV, 3.4, 1.1, [('BEST SEATS IN THE HOUSE', .22, .22), ('NOTHING HAS EVER MOVED', .16, -.08, YEL), ('THAT IS THE POINT', .16, -.32)], NAVY)
    put(6., -280.6, F, 0, lambda s, c: mach.cone(s, 0, 0)); put(-6.4, -298., F, 0, lambda s, c: pods.bucket(s, 0, 0, YEL))
    SOCK += [(f'Light_Bay_T{i}', V((x, y, 33.6))) for i, (x, y) in enumerate(((-36, -298), (-13, -289), (13, -281), (36, -289)))]+[(f'Light_Bay_F{i}', V((x, y, F+7))) for i, (x, y) in enumerate(((-36.6, -296), (-13, -293), (13, -281.5), (36.6, -281)))]+[(f'Light_Bay_B{i}', V((x, CY-.0, F+2.6))) for i, x in enumerate((-29, 3, 29))]
else:
    # ============================================================== NINE BARRELS
    RB, LB, Y0B, Y1B = 6.4, 15., -295.2, -280.2; YC = (Y0B+Y1B)/2; T1 = round(math.pi*(RB-.3)**2*(LB-.8)*1.141/10)*10; print('tonnes each', T1)
    BR = [(14.5*i, F+7.6) for i in range(-2, 3)]+[(14.5*(i+.5), F+7.6+11.) for i in range(-2, 2)]
    NM = ('TUESDAY', 'A GOOD YEAR', 'NEARLY FULL', 'DEREKS BIRTHDAY', 'DO NOT SHAKE', 'COOKING OXYGEN', 'THE POSH ONE', 'FROM A BOX', 'BREATHE THIS LAST')
    for i, (x, z) in enumerate(BR):
        m = M.Translation((x, Y0B, z)) @ M.Rotation(-math.pi/2, 4, 'X'); tk.mat(m); K = 40; pr_ = lambda u: RB*(1-.10*(2*u-1)**2)      # bulge of the staves
        for k in range(K):                                                                 # staves
            a, b = 2*math.pi*k/K, 2*math.pi*(k+1)/K; c = shade(OAK, R.uniform(.8, 1.35))
            for j in range(8): u, v = j/8, (j+1)/8; tk.face([(pr_(u)*math.cos(a), pr_(u)*math.sin(a), u*LB), (pr_(u)*math.cos(b), pr_(u)*math.sin(b), u*LB), (pr_(v)*math.cos(b), pr_(v)*math.sin(b), v*LB), (pr_(v)*math.cos(a), pr_(v)*math.sin(a), v*LB)], PAINT, c, True)
        for u in (.03, .16, .34, .66, .84, .97): lathe(tk, (0, 0, u*LB), [(pr_(u)+.0, -.3), (pr_(u)+.07, -.3), (pr_(u)+.07, .3), (pr_(u), .3)], K, MECH, STEEL, False)
        for e, zz in ((-1, .45), (1, LB-.45)):                                              # heads of planks
            w = .8; rr = pr_(.03)-.02; n = round(2*rr/w)
            for k in range(n):
                p0, p1 = -rr+2*rr*k/n, -rr+2*rr*(k+1)/n; h = [(p0, -math.sqrt(max(0, rr*rr-p0*p0))), (p1, -math.sqrt(max(0, rr*rr-p1*p1))), (p1, math.sqrt(max(0, rr*rr-p1*p1))), (p0, math.sqrt(max(0, rr*rr-p0*p0)))]; h = [q for j, q in enumerate(h) if j == 0 or (V((*q, 0))-V((*h[j-1], 0))).length > .01]; f = [(a, b, zz) for a, b in h]; len(f) > 2 and tk.face(f if e > 0 else f[::-1], PAINT, shade(OAK, R.uniform(.9, 1.4)))
            lathe(tk, (0, 0, 0), ([(pr_(0)-.02, 0), (rr-.05, .45)] if e < 0 else [(rr-.05, LB-.45), (pr_(1)-.02, LB)])[::-1], K, PAINT, shade(OAK, .7), False)
        tk.mat(M()); low = z < F+10
        text(tk, 'CHATEAU OXYGENE', .82, (x, Y0B+.42, z+2.7), (1, 0, 0), UP, PAINT, IVORY, 3); text(tk, NM[i], min(.9, 9.4/len(NM[i])*1.4), (x, Y0B+.42, z+1.0), (1, 0, 0), UP, PAINT, YEL, 3); text(tk, f'{T1:,} TONNES   -183 C', .55, (x, Y0B+.42, z-.4), (1, 0, 0), UP, PAINT, IVORY, 2)
        cyl(tk, (x, Y0B+.45, z-3.7), (x, Y0B-.35, z-3.7), .5, .42, 24, PAINT, shade(OAK, .6)); cyl(tk, (x, Y0B-.3, z-3.7), (x, Y0B-1.0, z-3.7), .16, None, 16, MECH, BRASS); cyl(tk, (x, Y0B-.85, z-3.75), (x, Y0B-.85, z-4.4), .13, .11, 14, MECH, BRASS); box(tk, (x, Y0B-.7, z-3.3), (.7, .1, .12), PAINT, DRED, .02); cyl(tk, (x, Y0B-.7, z-3.6), (x, Y0B-.7, z-3.3), .05, None, 8, MECH, BRASS)
        pipe(tk, [(x+2.2, Y1B-.5, z-3.4), (x+2.2, Y1B+.7, z-3.4), (x+2.2, Y1B+.7, C-1.8), ], .28, ICE)
        cyl(col, (x, Y0B, z), (x, Y1B, z), RB, None, 12)
        if low:                                                                            # cradles on the floor
            for y in (Y0B+3.5, YC, Y1B-3.5):                                               # under the round part: the heads are dished
                for k in (-1, 1): obox(wk, V((x+k*4.4, y, F)), XV, YV, UP, 1.7, .4, 3.4, HULL, shade(OAK, 1.2)); box(col, (x+k*4.4, y, F+1.7), (3.4, .8, 3.4))
                box(wk, (x, y, F+.3), (9, .7, .6), HULL, shade(OAK, 1.1))
        else:                                                                              # each upper barrel on two steel posts in the gaps of the lower row, sheet S-133
            k_ = shade(TEAL, 1.3)
            for y in (Y0B+3.5, Y1B-3.5):
                r = 6.4*(1-.10*(2*(y-Y0B)/LB-1)**2)+.09; zb = z-r-.30; solid(wk, (x-.4, y-.4, F), (x+.4, y+.4, zb), HULL, k_, .03); solid(wk, (x-.62, y-.85, F), (x+.62, y+.85, F+.1), MECH, GUN); [box(wk, (x, y, q), (.84, .84, .08), HULL, shade(k_, .8)) for q in (F+3.6, F+7.6)]
                for s_ in range(-4, 4):                                                    # the saddle follows the barrel
                    q = [(x+rr*math.sin(g), z-rr*math.cos(g)) for g, rr in ((s_*.07, r), (s_*.07+.07, r), (s_*.07+.07, r+.4), (s_*.07, r+.4))]
                    for e in (-1, 1): fc(wk, [(u, y+e*.4, w) for u, w in q], (0, e, 0), HULL, shade(OAK, 1.2))
                    fc(wk, [(q[3][0], y-.4, q[3][1]), (q[2][0], y-.4, q[2][1]), (q[2][0], y+.4, q[2][1]), (q[3][0], y+.4, q[3][1])], (0, 0, -1), HULL, shade(OAK, 1.2))
                    if s_ in (-4, 3): a, b, g = (q[0], q[3], -1) if s_ < 0 else (q[1], q[2], 1); fc(wk, [(a[0], y-.4, a[1]), (b[0], y-.4, b[1]), (b[0], y+.4, b[1]), (a[0], y+.4, a[1])], (g, 0, 0), HULL, shade(OAK, 1.2))
            for a, b in (((Y0B+3.9, F+.4), (Y1B-3.9, F+10.6)), ((Y1B-3.9, F+.4), (Y0B+3.9, F+10.6))): cyl(wk, (x+(.12 if a[0] < YC else -.12), a[0], a[1]), (x+(.12 if a[0] < YC else -.12), b[0], b[1]), .10, None, 8, HULL, k_)
            y = Y0B+3.09; box(wk, (x, y, F+2.), (.66, .02, 1.1), PAINT, YEL); q = int(round((x+21.75)/14.5)); text(wk, str(q+1), .5, (x, y-.013, F+2.15), (1, 0, 0), UP, PAINT, BLK, 1); text(wk, ('CORK', 'SCREW', 'WINE', 'RACK')[q], .12, (x, y-.013, F+1.65), (1, 0, 0), UP, PAINT, BLK, 1)
    pipe(wk, [(-HX, Y1B+.7, C-1.8), (HX, Y1B+.7, C-1.8)], .4, ICE)
    for i in range(9):                                                                     # lanterns along the aisle
        x = -32+8*i; cyl(wk, (x, YA+2.3, C-1.), (x, YA+2.3, F+6.2), .02, None, 5, MECH, GUN); cyl(wk, (x, YA+2.3, F+5.5), (x, YA+2.3, F+6.1), .2, .16, 10, BAY, OFF); cyl(wk, (x, YA+2.3, F+6.1), (x, YA+2.3, F+6.3), .32, .05, 12, MECH, BRASS); cyl(wk, (x, YA+2.3, F+5.42), (x, YA+2.3, F+5.5), .24, None, 12, MECH, BRASS)
    def long_(s, c):                                                                       # tasting table
        box(s, (0, 0, .76), (5.2, 1.1, .08), PAINT, WOOD, .01); [box(s, (e*2.2, k*.4, .37), (.12, .12, .72), PAINT, OAK) for e in (-1, 0, 1) for k in (-1, 1)]; box(c, (0, 0, .42), (5.2, 1.1, .84)); q = random.Random(5)
        for i in range(8): x = -2.2+.62*i; cyl(s, (x, -.2, .80), (x, -.2, .805), .04, None, 12, GLASS, OFF); cyl(s, (x, -.2, .805), (x, -.2, .90), .006, None, 6, GLASS, OFF); cyl(s, (x, -.2, .90), (x, -.2, 1.0), .02, .042, 12, GLASS, OFF, False); i % 3 and cyl(s, (x, -.2, .90), (x, -.2, .94), .018, .03, 10, PAINT, ICE)
        for i in range(5): x = -1.9+.35*i; cyl(s, (x, .25, .8), (x, .25, 1.02), .04, None, 12, PAINT, (GO, NAVY, OAK)[i % 3]); cyl(s, (x, .25, 1.02), (x, .25, 1.12), .035, .015, 10, PAINT, (GO, NAVY, OAK)[i % 3])
        cyl(s, (1.6, .15, .8), (1.6, .15, .9), .2, None, 20, PAINT, YEL); box(s, (.9, .2, .82), (.5, .3, .03), PAINT, OAK); [cyl(s, (.75+.1*i, .2, .835), (.75+.1*i, .2, .87), .035, None, 9, PAINT, DRED) for i in range(4)]; stores.hat(s, 2.3, .2, .8, .3, BLK, .22)
        [(box(s, (0, k*1.05, .45), (4.8, .36, .06), PAINT, WOOD, .01), [box(s, (e*2, k*1.05, .21), (.08, .3, .42), PAINT, OAK) for e in (-1, 1)], box(c, (0, k*1.05, .24), (4.8, .36, .48))) for k in (-1, 1)]
    put(5., YA+2.35, F, 0, long_); sign(wk, (5, YA+.14, F+3.2), YV, 5.6, 2.2, [("TODAY'S TASTING", .4, .72, YEL), ('NOTES OF: NOTHING', .27, .22), ('NOSE: RUNNING', .27, -.12), ('PAIRS WITH: HYDROGEN', .27, -.46), ('PLEASE NOT IN HERE', .2, -.82, YEL)], COAL)
    sign(wk, (-14, YA+.14, F+3.1), YV, 5.6, 2.2, [('NO CANDLES', .5, .62), ('NO MATCHES.  NO TOAST.', .27, .08), ('THIS IS OXYGEN.  THE BUCKET', .2, -.32, YEL), ('OF SAND WOULD BURN', .2, -.58, YEL)], DRED); [put(-17.6+.5*i, YA+.7, F, i, lambda s, c: pods.bucket(s, 0, 0, DRED)) for i in range(3)]
    sign(wk, (10.2, YA+.14, F+3.2), YV, 3.6, 1.3, [('WAY OUT: BEHIND YOU', .24, .34), ('BETWEEN BARRELS 3 AND 4', .19, .02), ('THEN STAIRS P.  36 M UP.  NO LIFT', .13, -.28, YEL)], GO)
    sign(wk, (24, YA+.14, F+3.1), YV, 5.2, 1.8, [('NINE BARRELS', .42, .48), ('THEY ARE STEEL INSIDE', .24, -.02, YEL), ('THE WOOD KEEPS THE COLD IN', .2, -.36), ('AND THE MOOD UP', .2, -.64)], NAVY)
    def keg(s, c, r=.4, h=.95): lathe(s, (0, 0, 0), [(0, .04), (r*.82, .04), (r*.82, 0), (r*.95, h*.25), (r, h*.5), (r*.95, h*.75), (r*.82, h), (r*.82, h-.04), (0, h-.04)], 18, PAINT, OAK, False); [lathe(s, (0, 0, 0), [(r*q-.01, h*z-.03), (r*q+.012, h*z-.03), (r*q+.012, h*z+.03), (r*q-.01, h*z+.03)], 18, MECH, STEEL, False) for q, z in ((.90, .14), (.985, .36), (.985, .64), (.90, .86))]; cyl(c, (0, 0, 0), (0, 0, h), r, None, 8)
    for x, y in ((14.6, -299.2), (15.5, -299.2), (16.4, -299.2), (15.0, -298.3), (-30., -299.2), (-31., -299.2), (-23.6, -299.1)): put(x, y, F, x, keg)
    put(-23.6, -299.1, F+.95, 2.6, lambda s, c: cabin.cat(s, 0, 0, 0)); sign(wk, (-23.6, YA+.14, F+2.6), YV, 2.4, .8, [('HEAD OF SECURITY', .19, .14), ('ASLEEP ON DUTY SINCE 1400', .11, -.16, YEL)], NAVY)
    def shelf_(s, c):                                                                      # rack of small bottles for the lab
        q = random.Random(3); [box(s, (e*1.5, 0, 1.1), (.08, .5, 2.2), PAINT, OAK) for e in (-1, 1)]; [box(s, (0, 0, .25+.45*k), (3., .5, .04), PAINT, WOOD) for k in range(5)]; box(c, (0, 0, 1.1), (3.1, .5, 2.2)); [cyl(s, (-1.35+.18*i, -.24, .34+.45*k), (-1.35+.18*i, .2, .34+.45*k), .055, None, 9, PAINT, q.choice([GO, NAVY, DRED, OAK, ICE])) for k in range(4) for i in range(16) if q.random() < .85]
    [put(x, YA+.55, F, math.pi, shelf_) for x in (30.2, 33.6, -34.6)]
    sign(wk, (32, YA+.14, F+3.1), YV, 5., .8, [('SAMPLES.  ALL THE SAME', .28, .1), ('BUT ONE OF THEM IS PEACH', .16, -.22, YEL)], NAVY)
    SOCK += [(f'Light_Bay_A{i}', V((x, YA+2.3, F+(5.2 if i % 2 else 16)))) for i, x in enumerate((-36, -24, -12, 0, 12, 24, 36))]+[(f'Light_Bay_R{i}', V((x, YB-1., z))) for i, (x, z) in enumerate(((-36.6, -24), (0, -8), (36.6, -24)))]
SOCK += [(f'Light_Room_Way{i}', V((k*(HX+1.5), WY, DZ+2.2))) for i, k in enumerate((-1, 1))]
UPR or masts(pr, SOCK, [(x, -279., F) for x in (-32., -20., -6., 15., 32.)], (0, -330, F), 5.)
escape.fit('oxy_'+SIDE.lower(), [sh, tk, wk, pr], SOCK)

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
tk.fine = wk.fine = pr.fine = (0, 0); sh.fine = (22, 6); root = add('OxyRoom'+SIDE, None); obs = [add(s.name+'_'+SIDE, mesh(s), root) for s in (sh, tk, wk, pr)]; made = [add(n+'_'+SIDE, mesh(s), root, m) for n, s, m in ITEMS]
for n, p in SOCK: add(f'Socket_{n}_{SIDE}', None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; lo = SIDE.lower(); vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, made, 8, 32, .38)
print('tris', {o.name: len(o.data.polygons) for o in vis if o.data and len(o.data.polygons) > 2000}, 'nodes', len(vis), 'lights', len(SOCK)); export(f'{OUT}/interior_oxy_{lo}.glb', vis, export_tangents=True)
croot = add('OxyCollisionRoot'+SIDE, None); cs = [croot, add('OxyCollision'+SIDE, mesh(col, True), croot)]; export(f'{OUT}/interior_oxy_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='oxy_'+lo, label=('Upper' if UPR else 'Lower')+' oxygen room', file=f'interior_oxy_{lo}.glb', collider=f'interior_oxy_{lo}_collider.glb', min=[-WL+.05, F, -YE], max=[WL-.05, C, -YA], lights=[]), open(f'{OUT}/hall_oxy_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .06, .065, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 2000 if 'Bay' in n else 160; l.color = (1, .92, .8); l.shadow_soft_size = .5; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = 1.7; VW = {'door': ((38, WY, G+E), (10, -288, G-3), 13), 'mid': ((13.4, -298.6, G+E), (0, -288, 19), 13), 'fore': ((-13, -280, G+E), (4, -290, 20), 13), 'floor': ((38, -297.5, F+E), (0, -287, F+6), 13), 'pool': ((-11.4, -292.4, F+E), (-14, -287, F+1.5), 15), 'cue': ((-28, -292, F+E), (-35, -281, F+6), 13), 'stair': ((6, -297.6, F+E), (14, -289, F+7), 13), 'outu': ((10.6, -284.6, F+E), (8.2, YB, F+2.6), 16), 'outg': ((5.6, YB-1.9, G+E), (8.6, YB, G+1.5), 16), 'lock': ((8.6, YB+.5, F+1.8+E), (8.1, YL, F+1.8+1.3), 14), 'down': ((8.3, YL+.5, F+1.8+E), (8.3, YE, F+1.0), 14)} if UPR else {'out': ((33, -298.4, F+E), (39, WY, F+1.4), 18), 'door': ((38, WY, F+E), (10, -296, F+6), 13), 'heads': ((-3, -299.6, F+E), (4, -291, F+12), 12), 'table': ((1.4, -299.4, F+E), (7, -297, F+.9), 16), 'cat': ((-19.6, -297, F+E), (-24, -300, F+1.7), 18), 'under': ((7.2, -297.4, F+E), (7.2, -280, F+4), 14), 'end': ((-37.6, -299, F+E), (-15, -296, F+8), 13), 'outl': ((10.9, YB-.6, F+E), (7.6, YB-.6, F+2.2), 14), 'back': ((-37.4, -279, F+E), (0, -279.4, F+8), 13)}
    VW.update(escape.VIEWS)
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = V(p), V(t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/ox_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
