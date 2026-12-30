"""The vehicle hold: two halls, 63 x 86 x 16 m each, above the hangar on deck 29. Ground vehicles to starboard, fighter spares to port, a road between them. Same origin, axes and deck grid as the shell.
Writes interior_vehicle.glb, its collider and hall_vehicle.json.   usage: python build_vehicle_hold.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import json, halls, deep, mach, cabin, fighter, vehicles as VH
H = halls.VEH; X0, X1, YA, YB, F, C, WY = (H[k] for k in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1', 'way_y')); CA, CB = H['cross']; CZ = F+H['cross_h']; LX0, LX1 = H['lift'][:2]; GT = F+H['gate_h']; KX, KW, KH = (halls.COLD[k] for k in ('way_x', 'way', 'way_h')); SX_ = halls.FORE['way_x']
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); CONC = (.60, .60, .57); OLIVE = (.17, .22, .10); SAND = (.62, .46, .26); SKYB = (.12, .32, .50); DRED = (.6, .05, .03); WOOD = (.46, .28, .13)
sh, pr = [Sec('Vehicle_'+n) for n in ('Shell', 'Props')]; ITEMS = []; SOCK = []; R.seed(29)
def fc(s, p, n, mat, c, coll=False):
    """quad facing n"""
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def paint(x0, y0, x1, y1, c=YEL, k=.010): quad(pr, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), F+k, PAINT, c)
def ftxt(t, size, x, y, c=YEL, d=1): text(pr, t, size, (x, y, F+.014), (d, 0, 0), (0, d, 0), PAINT, c, 2)
MX = {1: M(), -1: M.Scale(-1, 4, (1, 0, 0))}
def side(sx):
    for s in (sh, pr, col): s.mat(MX[sx])
def txt(s, t, size, o, right, c=WHT, up=UP, res=2):
    """writing on a mirrored section, always readable"""
    f = s.flip; s.flip = False; text(s, t, size, o, V(right)*(-1 if f else 1), up, PAINT, c, res); s.flip = f
def put(x, y, z, a, fn): place(pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)
CNT = {}
def park(s, x, y, a, bx, z=F, name=None):
    """stand a shared model on the floor; bx = collision boxes (centre, size) in its own space"""
    m = M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'); CNT[s.name] = CNT.get(s.name, 0)+1; ITEMS.append((name or f'{s.name}_{CNT[s.name]}', s, m)); col.mat(m); [box(col, c, d) for c, d in bx]; col.mat(M())
NORTH_, EAST, WEST_, SOUTH_ = 0., -math.pi/2, math.pi/2, math.pi                          # headings

# ------------------------------------------------------------------ SHELL
LV = [(F, .3, MECH, DARK), (F+.9, .3, PAINT, YEL), (F+1.15, .1, HULL, None), (F+4, .1, HULL, CREAM), (F+8, .1, PAINT, None), (F+8.4, .1, HULL, shade(CREAM, .82)), (F+13, .1, MECH, GREY), (C, .1, HULL, GREY)]
def wall(o, t, n, L, m, c1, c2, holes=(), ribs=True):
    """bays along t; holes = (u0, u1, top above the floor)"""
    o, t, n = V(o), V(t), V(n); w = L/m; at = lambda u, d, z: o+t*u+n*d+UP*z; a, k = V([abs(e) for e in t]), V([abs(e) for e in n]); us = sorted({round(i*w, 3) for i in range(m+1)}|{e for h_ in holes for e in h_[:2]}); zs = sorted({l[0] for l in LV}|{F+h_[2] for h_ in holes})
    for u0, u1 in zip(us, us[1:]):
        q = R.uniform(.93, 1.05)
        for z0, z1 in zip(zs, zs[1:]):
            if any(h_[0]-.01 < u0 and u1 < h_[1]+.01 and z1 < F+h_[2]+.01 for h_ in holes): continue
            i = max(j for j, l in enumerate(LV) if l[0] <= z0+.01); _, d, mat, c = LV[i]; c = c or (c1 if i == 2 else c2); fc(sh, [at(u0, d, z0), at(u1, d, z0), at(u1, d, z1), at(u0, d, z1)], n, mat, shade(c, q)); fc(col, [at(u0, 0, z0), at(u1, 0, z0), at(u1, 0, z1), at(u0, 0, z1)], n, HULL, OFF)
            if i == 1: fc(sh, [at(u0, .3, z1), at(u1, .3, z1), at(u1, .1, z1), at(u0, .1, z1)], UP, PAINT, YEL)
    for i in range(m+1):
        u = i*w
        if any(h_[0]-1.2 < u < h_[1]+1.2 for h_ in holes) or not ribs: continue
        box(sh, at(u, .4, (F+C)/2), a*.9+k*.8+UP*(C-F), HULL, GREY, .08); box(col, at(u, .4, F+4), a*.9+k*.8+UP*8); box(sh, at(u, .82, F+1.7), a*.6+k*.05+UP*2.4, PAINT, YEL); box(sh, at(u, .85, F+1.7), a*.14+k*.03+UP*2.2, PAINT, BLK); box(sh, at(u, .82, F+6), a*.18+k*.07+UP*3, BAY)
    for i in range(m):
        if R.random() < .6 and not any(h_[0]-2 < (i+.5)*w < h_[1]+2 for h_ in holes): box(sh, at((i+.5)*w, .16, F+10.6), a*R.uniform(2, 4)+k*.16+UP*R.uniform(1.2, 2.2), HULL, shade(CREAM, R.uniform(.6, .9)), .05)
LX, LY = X1-X0, YB-YA; TEAM = {1: (shade(OLIVE, 1.9), ORANGE), -1: (shade(NAVY, 3.2), SKYB)}; NX, NY = 16, 22; BEAMS = sorted({q[1] for q in halls.COLS['vehicle']})
for sx in (1, -1):
    side(sx); c1, c2 = TEAM[sx]; dx, dy = LX/NX, LY/NY
    for i in range(NX):
        for j in range(NY): quad(sh, X0+dx*i, YA+dy*j, X0+dx*(i+1), YA+dy*(j+1), F, FLOOR, shade(CONC, R.uniform(.88, 1.04)))
    col.face([(X0, YA, F), (X1, YA, F), (X1, YB, F), (X0, YB, F)])
    for i in range(8):
        for j in range(11): x, y = X0+LX*i/8, YA+LY*j/11; fc(sh, [(x, y, C), (x+LX/8, y, C), (x+LX/8, y+LY/11, C), (x, y+LY/11, C)], -UP, HULL if (i*3+j) % 4 else MECH, shade(STEEL, R.uniform(.45, .62)))
    wall((X0, YA, 0), (1, 0, 0), (0, 1, 0), LX, 6, c1, c2, [(SX_-KW-X0, SX_+KW-X0, KH)]); wall((X0, YB, 0), (1, 0, 0), (0, -1, 0), LX, 6, c1, c2, [(KX-KW-X0, KX+KW-X0, KH)]+([(LX0-X0, LX1-X0, H['gate_h'])] if sx > 0 else []))
    wall((X1, YA, 0), (0, 1, 0), (-1, 0, 0), LY, 8, c1, c2); wall((X0, YA, 0), (0, 1, 0), (1, 0, 0), LY, 8, c1, c2, [(WY-.96-YA, WY+.96-YA, 2.6), (CA-YA, CB-YA, H['cross_h'])])
    for i, y in enumerate(halls.TANK_COLS):                                                  # columns in the wall that carry the water tank above: 0.30 m proud, in a casing 40 mm thick
        y = max(y, YA+.36); box(sh, (X1-.17, y, (F+C)/2), (.34, .68, C-F), HULL, shade(GREY, 1.25), .04); box(col, (X1-.17, y, (F+C)/2), (.34, .68, C-F)); box(sh, (X1-.345, y, F+1.0), (.02, .5, .9), PAINT, YEL)
    for y in BEAMS:
        for z in (C-.35, C-2.1): box(sh, ((X0+X1)/2, y, z), (LX, .5, .32), HULL, GREY)
        for k in range(21): a, b = X0+3*k, X0+3*k+3; cyl(sh, (a, y, C-2 if k % 2 else C-.45), (b, y, C-.45 if k % 2 else C-2), .1, None, 5, HULL, GREY, False)
    for y0, y1 in zip([YA]+BEAMS, BEAMS+[YB]):
        for x in (13, 25, 37, 50, 62): box(sh, (x, (y0+y1)/2, C-.6), (1.3, 5.6, .5), HULL, DARK, .1); box(sh, (x, (y0+y1)/2, C-.89), (.9, 5.1, .1), BAY)
    for x, r, c in ((X0+2.2, .45, ORANGE), (X0+3.3, .3, CREAM), (X1-2.2, .5, TEAL), (27, .25, STEEL)): cyl(sh, (x, YA, C-2.9), (x, YB, C-2.9), r, None, 12, HULL, c, False); [cyl(sh, (x, y-.1, C-2.9), (x, y+.1, C-2.9), r*1.15, None, 12, MECH, STEEL) for y in BEAMS]
    # door from the lift lobby
    quad(sh, X0-.34, WY-.96, X0+.32, WY+.96, F+.002, FLOOR, STEEL); col.face([(X0-.34, WY-.96, F), (X0+.02, WY-.96, F), (X0+.02, WY+.96, F), (X0-.34, WY+.96, F)])
    for a, b, z0, z1 in ((-1.3, -.96, 0, 2.9), (.96, 1.3, 0, 2.9), (-.96, .96, 2.6, 2.9)): box(sh, (X0+.05, WY+(a+b)/2, F+(z0+z1)/2), (.7, b-a, z1-z0), PAINT, OCH)
    box(sh, (X0+.25, WY, F+3.28), (.3, 3.4, .56), PAINT, NAVY); txt(sh, 'LIFTS  STAIRS A', .24, (X0+.41, WY, F+3.28), (0, 1, 0)); box(sh, (X0+.3, WY-1.95, F+3.28), (.12, .12, .5), GREEN); txt(sh, 'DECK 29', .9, (X0+.12, WY+4.0, F+2.4), (0, 1, 0))
    # half of the crossing
    fc(sh, [(0, CA, F), (X0, CA, F), (X0, CB, F), (0, CB, F)], UP, FLOOR, shade(CONC, .85), True); fc(sh, [(0, CA, CZ), (X0, CA, CZ), (X0, CB, CZ), (0, CB, CZ)], -UP, HULL, GREY)
    for y, n in ((CA, 1), (CB, -1)):
        for z0, z1, mat, c in ((F, F+1, PAINT, YEL), (F+1, F+4.5, HULL, c1), (F+4.5, CZ, HULL, CREAM)): fc(sh, [(0, y, z0), (X0-.05, y, z0), (X0-.05, y, z1), (0, y, z1)], (0, n, 0), mat, c)
        fc(col, [(0, y, F), (X0+.8, y, F), (X0+.8, y, CZ), (0, y, CZ)], (0, n, 0), HULL, OFF); box(sh, (X0+.4, y-n*.4, F+4.15), (.9, .8, 8.3), PAINT, YEL, .04); box(col, (X0+.4, y-n*.4, F+4), (.9, .8, 8))
    box(sh, (X0+.4, (CA+CB)/2, CZ+.5), (.9, CB-CA+1.6, 1.0), HULL, NAVY, .05); txt(sh, 'FIGHTER SPARES' if sx > 0 else 'GROUND VEHICLES', .62, (X0+.86, (CA+CB)/2, CZ+.5), (0, 1, 0)); [box(sh, (3.5, y, CZ-.06), (.5, 3, .12), BAY) for y in (CA+3, CB-3)]
    # gallery along the outboard wall, two decks up
    G = -16.; gx, gy = 63., 216.; solid(sh, (gx, YA, G-.3), (X1, gy, G), HULL, GREY); quad(sh, gx+.02, YA+.02, X1-.02, gy, G+.006, FLOOR, STEEL); rail(sh, (gx, YA+.9, G), (gx, gy, G)); rail(sh, (gx+1.7, gy, G), (X1, gy, G)); flight(sh, gx+.2, gx+1.6, gy, gy+12.8, G, F)
    for y in (YA+6, YA+16, YA+26, YA+36): solid(sh, (gx+.1, y-.2, F), (gx+.5, y+.2, G-.3), HULL, c1); cyl(sh, (gx+.3, y, G-2.2), (gx+2.4, y, G-.4), .1, None, 6, PAINT, YEL)
    for i in range(10): box(sh, (gx-.02, YA+2+4*i, G-.15), (.04, 1.4, .22), PAINT, YEL)
    [box(sh, (gx+3.5, y, G-.36), (.4, 4, .1), BAY) for y in (YA+8, YA+20, YA+32)]
side(1)

# ------------------------------------------------------------------ ROADS AND BAYS
for sx in (1, -1):
    side(sx)
    for y in (CA+.5, CB-.5): paint(0, y-.08, X1-1.4, y+.08, WHT)
    for x in range(1, 68, 4): 31 < x < 41 or paint(x, (CA+CB)/2-.08, x+2, (CA+CB)/2+.08)
    for x in (31, 41): paint(x-.08, YA+1.5, x+.08, CA+.5, WHT); paint(x-.08, CB-.5, x+.08, YB-1.5, WHT)
    for y in list(range(179, 218, 4))+list(range(236, 254, 4)): paint(35.92, y, 36.08, y+2)
    for i in range(8): paint(32+1.2*i, CA-1.6, 32.6+1.2*i, CA+.2, WHT, .012); paint(32+1.2*i, CB-.2, 32.6+1.2*i, CB+1.6, WHT, .012)
side(1)
def bay(x0, y0, x1, y1, t='', c=YEL, d=1): [paint(*q, c) for q in ((x0, y0, x1, y0+.12), (x0, y1-.12, x1, y1), (x0, y0, x0+.12, y1))]; t and ftxt(t, .5, (x0+x1)/2, y0+.55 if d > 0 else y1-.55, c, d)
rov = {k: VH.rover('Rover'+k, c, c2, no, kd) for k, c, c2, no, kd in (('Olive', OLIVE, YEL, '01', 'rover'), ('Sand', SAND, DRED, '02', 'rover'), ('White', shade(WHT, 1.), DRED, '03', 'rover'), ('Ice', (.86, .80, .66), (.92, .45, .55), '99', 'ice'))}
bug = {k: VH.buggy('Buggy'+k, c, no) for k, c, no in (('Red', DRED, '7'), ('Blue', SKYB, '13'), ('Orange', ORANGE, '4'), ('Green', (.10, .40, .16), '88'))}
crw = [VH.crawler('CrawlerOchre', (.75, .42, .06), 'DORIS'), VH.crawler('CrawlerTeal', TEAL, 'NIGEL')]; lod = VH.loader('Loader', (.78, .50, .05))
RB, BB, CB_, LB = [((0, 0, 2.4), (4.4, 9.2, 3.4))], [((0, -.1, .9), (2.4, 3.6, 1.8))], [((0, 0, 1.9), (5.7, 9.8, 3.8)), ((0, 6, 1.3), (1.6, 3.4, 2.6))], [((0, .2, 1.6), (3.2, 2.2, 3.2))]

# ------------------------------------------------------------------ STARBOARD: GROUND VEHICLES       every bay opens between two columns
# rovers in the outboard bays, noses to the road
for i, (k, t) in enumerate((('Olive', 'ROVER 1'), ('Sand', 'ROVER 2'), ('White', 'AMBULANCE'), ('Ice', 'MORALE'))):
    y = (184.6, 194.15, 200.85, 210.4)[i]; bay(46, y-3.3, 58, y+3.3, '', YEL); text(pr, t, .62, (45.4, y, F+.014), (0, 1, 0), (-1, 0, 0), PAINT, YEL, 2); park(rov[k], 52, y, WEST_+R.uniform(-.03, .03), RB)
    solid(pr, (59.4, y+2.0, F), (60.0, y+2.6, F+1.9), HULL, WHT, .05); display(pr, 'power', (59.39, y+2.3, F+1.45), (0, -1, 0), UP, .4, .4, 0, .03); pts = [V((59.4, y+2.3, F+.9)).lerp(V((56.4, y+1.0, F+1.8)), q/10)-UP*(.8*math.sin(math.pi*q/10)) for q in range(11)]; [cyl(pr, a, b, .035, None, 6, PAINT, ORANGE, False) for a, b in zip(pts, pts[1:])]; [paint(58.4, y-2.4, 58.7, y+2.4, BLK)]; solid(pr, (58.4, y-2.4, F), (58.7, y+2.4, F+.16), PAINT, YEL, .03)
park(crw[0], 52, 241.4, WEST_, CB_); park(crw[1], 52, 255.6, WEST_+.02, CB_); bay(43.5, 237.4, 60.5, 245.4, ''); bay(43.5, 251.6, 60.5, 259.6, ''); text(pr, 'DORIS   DIGS', .7, (62, 241.4, F+.014), (0, 1, 0), (-1, 0, 0), PAINT, YEL, 2); text(pr, 'NIGEL   ALSO DIGS', .7, (62, 255.6, F+.014), (0, 1, 0), (-1, 0, 0), PAINT, YEL, 2)
# buggies, small bays along the inboard side
for i, (k, t) in enumerate((('Red', 'COMPACT ONLY'), ('Blue', 'COMPACT ONLY'), ('Orange', 'COMPACT ONLY'), (None, 'CAPTAIN'), ('Green', 'VISITORS'))):
    y = (181.6, 185.3, 192.6, 196.3, 200)[i]; bay(23, y-1.7, 28.6, y+1.7); text(pr, t, .36, (22.3, y, F+.014), (0, -1, 0), (1, 0, 0), PAINT, YEL, 2); k and park(bug[k], 25.8, y, EAST+R.uniform(-.1, .1)+(.35 if k == 'Green' else 0), BB)
put(25.6, 196.3, F, 0, lambda s, c: [box(s, (0, 0, .5), (.08, .08, 1), PAINT, STEEL), box(s, (0, -.05, 1.15), (1.3, .05, .6), PAINT, WHT), text(s, 'CAPTAIN ONLY', .12, (0, -.08, 1.28), (1, 0, 0), UP, PAINT, NAVY, 1), text(s, '(DOES NOT DRIVE)', .10, (0, -.08, 1.05), (1, 0, 0), UP, PAINT, DRED, 1)])
[park(lod, 12.4, 209.5+4.2*i, EAST+a, LB) for i, a in enumerate((0, .1, -.55))]; ftxt('LOADERS', .6, 16.6, 206.9)
# tyre wall and tyre stacks
tyre = proto('Tyre'); VH.wheel(tyre, 0, 0, .92, .72, STEEL); flat = proto('TyreFlat'); flat.mat(M.Translation((0, 0, .36)) @ M.Rotation(math.pi/2, 4, 'Y') @ M.Translation((0, 0, -.92))); VH.wheel(flat, 0, 0, .92, .72, STEEL)
for j, (x, y, n) in enumerate(((64.6, 180, 4), (66.8, 180.4, 3), (65.2, 182.3, 4), (67.4, 182.8, 2), (60.8, 219.6, 3))): [park(flat, x+R.uniform(-.06, .06), y+R.uniform(-.06, .06), R.uniform(0, 6), (), F+.72*i) for i in range(n)]; cyl(col, (x, y, F), (x, y, F+.72*n), .92, None, 8)
for lv in range(2):
    solid(pr, (65.6, 188, F+2.2*lv+.1), (69, 212, F+2.2*lv+.25), HULL, ORANGE, 0, lv == 0)
    for i in range(12): i in (4, 9) and lv or park(tyre, 67.2, 189.2+1.95*i, R.uniform(-.05, .05), (), F+2.2*lv+.25)
for y in (188, 196, 204, 212): [box(pr, (x, y, F+2.3), (.16, .16, 4.6), PAINT, SKYB) for x in (65.6, 69)]
box(col, (67.3, 200, F+2.2), (3.4, 24, 4.4)); box(pr, (65.5, 200, F+4.5), (.1, 8, .7), PAINT, NAVY); text(pr, 'ROUND THINGS', .5, (65.44, 200, F+4.5), (0, -1, 0), UP, PAINT, WHT, 2)
# workshop corner: a rover without its wheels, tool chests, legs sticking out
def benches(x, y, n, a=0.):
    def f(s, c):
        for i in range(n): q = (i-(n-1)/2)*3.2; box(s, (q, 0, .44), (3.0, .9, .88), HULL, (DRED, SKYB, TEAL)[i % 3], .03); box(c, (q, 0, .48), (3.0, .95, .96)); box(s, (q, 0, .92), (3.15, 1.0, .07), PAINT, WOOD); [box(s, (q-1+.5*j, -.46, z), (.42, .03, .03), PAINT, STEEL) for j in range(5) for z in (.25, .5, .75)]; [box(s, (q+R.uniform(-1.2, 1.2), R.uniform(-.3, .3), 1.0), (R.uniform(.1, .5), R.uniform(.06, .3), .1), PAINT, R.choice((STEEL, YEL, DRED, GUN)), .01) for j in range(5)]
        cabin.mug(s, .3, .1, .955, WHT)
    put(x, y, F, a, f)
benches(20.4, 178.0, 4, math.pi); side(1)
for q, y in enumerate((244.5, 249.8)):                                                    # road-worthy or not
    [solid(pr, (x-.35, y+e-.35, F), (x+.35, y+e+.35, F+.55), HULL, YEL, .05, False) for x in (19.6, 25.6) for e in (-1.2, 1.2)] if q == 0 else None
park(rov['Olive'], 22.6, 244.5, EAST, [((0, 0, 1.9), (4.6, 9.2, 3.6))], F+.35, 'RoverOnBlocks'); paint(16.2, 241.2, 29, 241.35); paint(16.2, 247.8, 29, 247.95)
put(19.0, 241.9, F, .1, lambda s, c: [box(s, (0, 0, .06), (.55, 1.5, .04), PAINT, WOOD), box(s, (-.12, -.25, .17), (.18, .9, .18), CLOTH, NAVY, .05), box(s, (.12, -.25, .17), (.18, .9, .18), CLOTH, NAVY, .05), box(s, (-.12, -.78, .2), (.16, .14, .3), PAINT, BLK, .04), box(s, (.12, -.78, .2), (.16, .14, .3), PAINT, BLK, .04)])
box(pr, (15.2, 244.5, F+1.6), (.08, 3.4, .9), PAINT, WHT); [box(pr, (15.2, 244.5+e, F+.6), (.08, .08, 1.2), PAINT, STEEL) for e in (-1.4, 1.4)]; text(pr, 'DAYS SINCE LAST PRANG: 0', .22, (15.14, 244.5, F+1.6), (0, -1, 0), UP, PAINT, DRED, 2)
# dispatcher's cabin beside the freight gate
bx0, bx1, by0, by1 = 31.6, 40.2, 256.6, 261.6
quad(pr, bx0, by0, bx1, by1, F+.012, CLOTH, shade(NAVY, 2)); solid(pr, (bx0-.2, by0-.2, F+3), (bx1+.2, by1, F+3.25), HULL, NAVY, .05); [solid(pr, (x-.07, by0, F), (x+.07, by1, F+3), HULL, CREAM) for x in (bx1,)]; solid(pr, (bx0, by0, F), (bx1, by0+.14, F+.95), HULL, CREAM); box(pr, ((bx0+bx1)/2, by0+.07, F+1.9), (bx1-bx0, .03, 1.9), GLASS); box(col, ((bx0+bx1)/2, by0+.07, F+1.9), (bx1-bx0, .1, 1.9))
[solid(pr, (bx0-.07, a, F), (bx0+.07, b, F+3), HULL, CREAM) for a, b in ((by0, by0+1.4), (by0+3.0, by1))]; box(pr, ((bx0+bx1)/2, by0-.12, F+2.7), (6, .1, .5), PAINT, YEL); text(pr, 'KEYS.  ASK NICELY', .34, ((bx0+bx1)/2, by0-.18, F+2.7), (1, 0, 0), UP, PAINT, BLK, 2); box(pr, ((bx0+bx1)/2, (by0+by1)/2, F+2.96), (3, .3, .06), BAY)
solid(pr, (bx0+2, by0+.3, F), (bx1-.3, by0+1.1, F+.78), HULL, WOOD, .03); [display(pr, n, (34.6+1.5*i, by0+.55, F+1.16), (1, 0, 0) if False else (-1, 0, 0), (0, -.2, .98), w, .55, 6, .04) for i, (n, w) in enumerate((('jobs', .55), ('stock', 1.1), ('radar', .55)))]
for i in range(11):
    for j in range(4): k = V((33.2+.6*i, by1-.12, F+2.3-.4*j)); box(pr, k, (.04, .1, .04), PAINT, STEEL); R.random() < .8 and (box(pr, k-V((0, .06, .12)), (.05, .02, .16), PAINT, STEEL), box(pr, k-V((0, .07, .02)), (.13, .02, .1), PAINT, R.choice((DRED, YEL, SKYB, TEAL))))
box(pr, (36.2, by1-.06, F+1.7), (7.2, .08, 2.0), PAINT, WOOD)
# signs over the freight gate and hazard frame
for k in (-1, 1):                                                                            # ways into the cold store
    [box(sh, (k*KX+e*(KW+.17), YB-.16, F+KH/2+.15), (.34, .34, KH+.3), PAINT, SKYB) for e in (-1, 1)]; box(sh, (k*KX, YB-.16, F+KH+.17), (2*KW, .34, .34), PAINT, SKYB); box(sh, (k*KX, YB-.3, F+KH+.95), (4.6, .3, 1.1), PAINT, NAVY, .03)
    text(sh, 'COLD STORE', .46, (k*KX, YB-.46, F+KH+1.12), (1, 0, 0), UP, PAINT, WHT, 2); text(sh, 'CLOSE THE DOOR.  THERE IS NO DOOR', .13, (k*KX, YB-.46, F+KH+.62), (1, 0, 0), UP, PAINT, YEL, 2)
    [box(sh, (k*SX_+e*(KW+.17), YA+.16, F+KH/2+.15), (.34, .34, KH+.3), PAINT, ORANGE) for e in (-1, 1)]; box(sh, (k*SX_, YA+.16, F+KH+.17), (2*KW, .34, .34), PAINT, ORANGE); box(sh, (k*SX_, YA+.3, F+KH+.95), (4.6, .3, 1.1), PAINT, NAVY, .03)
    text(sh, 'FORE STORES', .46, (k*SX_, YA+.46, F+KH+1.12), (-1, 0, 0), UP, PAINT, WHT, 2); text(sh, 'WE HAVE IT.  WE CANNOT FIND IT', .13, (k*SX_, YA+.46, F+KH+.62), (-1, 0, 0), UP, PAINT, YEL, 2)
box(sh, ((LX0+LX1)/2, YB-.5, GT+1.1), (13, .8, 1.5), HULL, NAVY, .06); text(sh, 'FREIGHT LIFT', .95, ((LX0+LX1)/2, YB-.92, GT+1.25), (1, 0, 0), UP, PAINT, YEL, 2); text(sh, 'CARGO HOLD, DECK 22', .32, ((LX0+LX1)/2, YB-.92, GT+.6), (1, 0, 0), UP, PAINT, WHT, 2)
for x, k in ((LX0, -1), (LX1, 1)): solid(sh, (x+k*.02, YB-.9, F), (x+k*.8, YB+.02, GT+.3), HULL, YEL, .05); [box(sh, (x+k*.4, YB-.91, F+.8+1.2*i), (.6, .03, .5), PAINT, BLK) for i in range(6)]; box(sh, (x+k*.4, YB-1., GT+.1), (.3, .3, .3), RED)
ftxt('KEEP CLEAR', 1.3, 23, 258.6); [paint(16+1.0*i, 256.4, 16.5+1.0*i, 256.9) for i in range(14)]
def crate(x, y, w, d, h, c, t='', z=F, a=0.):
    def f(s, c_): box(s, (0, 0, h/2), (w, d, h), PAINT, c, .02); box(c_, (0, 0, h/2), (w, d, h)); [box(s, (k_*(w/2-.09), e_*(d/2+.02), h/2), (.18, .05, h), PAINT, shade(c, .7)) for k_ in (-1, 1) for e_ in (-1, 1)]; t and [text(s, t, min(.3, 1.35*w/len(t)), (0, e_*(d/2+.012), h*.55), (-e_, 0, 0), UP, PAINT, BLK if sum(c) > .7 else WHT, 1) for e_ in (-1, 1)]
    put(x, y, z, a, f)
crate(10.6, 256.6, 3, 2.2, 2, WOOD, 'SPARE SPARE WHEELS'); crate(10.4, 256.5, 2, 1.6, 1.2, (.12, .24, .42), 'HORNS', F+2, .15); crate(10.8, 252.6, 2.4, 2, 1.8, TEAL, 'AIR, TYRE'); crate(11, 248.8, 2, 2, 1.5, WOOD, 'AIR FRESHENERS', F, .2)
put(14.6, 252.4, F, .4, lambda s, c: deep.truck(s, c, 0, 0, 0))
# hill-start practice: a ramp to nowhere
rx0, rx1 = 10., 15.; hz = 2.0
def slope_(y0, z0, y1, z1): fc(pr, [(rx0, y0, z0), (rx1, y0, z0), (rx1, y1, z1), (rx0, y1, z1)], UP, FLOOR, shade(CONC, .7), True)
slope_(182, F, 188, F+hz); slope_(188, F+hz, 191, F+hz); slope_(191, F+hz, 197, F)
for x, n in ((rx0, -1), (rx1, 1)): p = [(x, 182, F), (x, 197, F), (x, 191, F+hz), (x, 188, F+hz)]; fc(pr, p, (n, 0, 0), HULL, ORANGE, True)
[fc(pr, [(x, 182.2, F+.075), (x+.2, 182.2, F+.075), (x+.2, 187.9, F+hz-.02), (x, 187.9, F+hz-.02)], UP, PAINT, YEL) for x in (10.1, 14.7)]; box(pr, (9.5, 189.5, F+1.8), (.06, 3.2, .8), PAINT, WHT); [box(pr, (9.5, 189.5+e, F+.7), (.08, .08, 1.4), PAINT, STEEL) for e in (-1.3, 1.3)]; text(pr, 'HILL START TEST', .24, (9.46, 189.5, F+1.95), (0, -1, 0), UP, PAINT, NAVY, 2); text(pr, 'ONLY HILL FOR 9 LIGHT YEARS', .14, (9.46, 189.5, F+1.6), (0, -1, 0), UP, PAINT, DRED, 2); text(pr, 'HILL START TEST', .24, (9.54, 189.5, F+1.8), (0, 1, 0), UP, PAINT, NAVY, 2)

# ------------------------------------------------------------------ PORT: FIGHTER SPARES
fs, _ = fighter.build()
for x, y, a in ((-52, 183, EAST), (-52, 197.5, EAST), (-52, 254.8, EAST)): park(fs, x, y, a, [((0, 0, 1.4), (8.5, 10, 2.8))]); bay(-60, y-6.4, -44.6, y+6.4, '', WHT); text(pr, {183: 'SPARE', 197.5: 'SPARE SPARE', 254.8: 'DO NOT ASK'}[y], .8, (-43.4, y, F+.014), (0, -1, 0), (1, 0, 0), PAINT, WHT, 2)
# service stands round the last one
for x, y in ((-46, 243.2), (-57, 243.2)): solid(pr, (x-1.2, y-1, F+2.4), (x+1.2, y+1, F+2.5), FLOOR, STEEL, 0); [box(pr, (x+a, y+b, F+1.2), (.09, .09, 2.4), PAINT, YEL) for a in (-1.1, 1.1) for b in (-.9, .9)]; rail(pr, (x-1.2, y-1, F+2.5), (x+1.2, y-1, F+2.5), False); [cyl(pr, (x-1.25, y+k*.3, F), (x-1.25, y+k*.3, F+3.4), .03, None, 6, PAINT, YEL) for k in (-1, 1)]; [cyl(pr, (x-1.25, y-.3, F+.3*i), (x-1.25, y+.3, F+.3*i), .02, None, 5, PAINT, YEL) for i in range(1, 9)]; box(col, (x, y, F+1.3), (2.5, 2.1, 2.6))
# wing panels standing in racks
wing = proto('WingPanel'); hx_ = [(-3.6, 0.), (-2.2, 0), (2.2, 0), (3.6, 0)]; P6 = [(-2.4, .3), (2.4, .3), (3.8, 3.1), (2.4, 5.9), (-2.4, 5.9), (-3.8, 3.1)]; VH.prism(wing, P6, -.09, .09, PAINT, (.12, .13, .15))
for k in (-1, 1):
    c0 = V((k*.1, 0, 3.1)); Q6 = [V((k*.1, *q)) for q in P6]
    for a, b in zip(Q6, Q6[1:]+Q6[:1]):
        cyl(wing, a, b, .11, None, 8, PAINT, GREY); cyl(wing, c0, a, .07, None, 6, PAINT, GREY)
        for r0, r1 in ((.12, .36), (.39, .63), (.66, .95)): p = [c0.lerp(q, r) for q, r in ((a.lerp(b, .04), r0), (b.lerp(a, .04), r0), (b.lerp(a, .04), r1), (a.lerp(b, .04), r1))]; VH.out(wing, [q+V((k*.02, 0, 0)) for q in p], (k, 0, 0), SOLAR, (.02, .05, .14))
    cyl(wing, c0, c0+V((k*.14, 0, 0)), .5, None, 18, PAINT, STEEL)
for g, y0 in enumerate((181.5, 191.)):
    [park(wing, -(14+1.15*i), y0, R.uniform(-.01, .01), ()) for i in range(8) if (g, i) != (1, 3)]; box(col, (-18, y0, F+3), (9.4, 7.4, 6))
    for y in (y0-2.6, y0+2.6): box(pr, (-18, y, F+.16), (10, .3, .32), PAINT, YEL); box(pr, (-18, y, F+6.3), (10, .16, .16), PAINT, SKYB); [box(pr, (x, y, F+3.15), (.16, .16, 6.3), PAINT, SKYB) for x in (-13, -23)]
box(pr, (-12.9, 186.2, F+3.4), (.1, 1.9, 1.5), PAINT, NAVY); [text(pr, t, .3, (-12.84, 186.2, F+3.4+z), (0, 1, 0), UP, PAINT, WHT, 2) for t, z in (('WINGS', .42), ('LEFT', 0), ('RIGHT?', -.42))]
# engine bells on stands
noz = proto('SpareEngine'); noz.mat(M.Translation((0, 0, 1.6))); fighter.nozzle(noz, (0, 0), .6, .75, 1.9); noz.mat(M()); cyl(noz, (0, .55, 1.6), (0, 1.9, 1.6), .42, None, 20, HULL, CREAM); [cyl(noz, (0, y, 1.6), (0, y+.12, 1.6), .5, None, 20, MECH, STEEL) for y in (.6, 1.1, 1.75)]
for a in range(6): t = a*math.pi/3; tube_ = [V((.44*math.cos(t), .7, 1.6+.44*math.sin(t))), V((.52*math.cos(t+.5), 1.3, 1.6+.52*math.sin(t+.5))), V((.3*math.cos(t), 2.0, 1.6+.3*math.sin(t)))]; [cyl(noz, p, q, .045, None, 6, PAINT, ((.72, .30, .12), YEL, STEEL)[a % 3]) for p, q in zip(tube_, tube_[1:])]
for y in (.75, 1.65): box(noz, (0, y, .55), (.9, .14, 1.1), PAINT, YEL); box(noz, (0, y, .08), (1.5, .2, .16), PAINT, YEL)
[wheel_ for wheel_ in ()]
for j in range(2):
    for i in range(5): park(noz, -(25.4-5.*j), 206.5+3.6*i+.4*j, WEST_ if j else EAST, [((0, .6, 1.1), (1.7, 3.2, 2.2))])
ftxt('ENGINES.  THIS WAY UP IS A MATTER OF OPINION', .34, -22.6, 204.0, WHT)
# crew balls on a shelf, one lived in
ball = proto('CrewBall'); lathe(ball, (0, 0, .25), [(0, 0), (.6, .12), (1.15, .5), (1.5, 1.1), (1.55, 1.6), (1.4, 2.2), (1.0, 2.75), (.5, 3.02), (0, 3.1)], 28, HULL, WHT); ring(ball, (0, 0, .25), 1.5, 1.62, 1.45, 1.7, 28, PAINT, GREY, .03); cyl(ball, (0, 1.25, 2.1), (0, 1.62, 2.25), .72, .66, 8, PAINT, GREY); cyl(ball, (0, 1.6, 2.24), (0, 1.66, 2.265), .56, None, 8, SOLAR, (.015, .02, .03)); lathe(ball, (0, 0, 0), [(1.1, 0), (1.1, .3), (.9, .55)], 20, PAINT, YEL, False)
[park(ball, -(12.4+4.2*i), 257.6, 3.14+R.uniform(-.4, .4), [((0, 0, 1.5), (2.6, 2.6, 3))]) for i in range(5)]; box(pr, (-20.8, 255.4, F+.02), (20, .14, .02), PAINT, WHT); put(-16.6, 255.6, F, 0, lambda s, c: [box(s, (0, 0, .02), (.9, .5, .04), CLOTH, DRED), text(s, 'HOME', .2, (0, 0, .045), (1, 0, 0), (0, 1, 0), PAINT, WHT, 1)]); put(-15.2, 255.9, F, 0, lambda s, c: [cyl(s, (0, 0, 0), (0, 0, .32), .16, .2, 12, PAINT, (.6, .28, .14)), [cyl(s, (0, 0, .3), (.22*math.cos(k), .22*math.sin(k), .75), .02, .05, 5, PAINT, (.12, .42, .14)) for k in range(6)]])
# vehicle wash
wx, wy = -52., 211.8; brush = proto('Brush'); cyl(brush, (0, 0, .3), (0, 0, 4.6), .16, None, 10, PAINT, STEEL)
for i in range(22):
    z = .4+.19*i
    for k in range(14): a = 2*math.pi*k/14+i*.23; d = V((math.cos(a), math.sin(a), 0)); obox(brush, V((0, 0, z))+d*.15, V((-d.y, d.x, 0)), UP, d, .07, .085, .62, CLOTH, (SKYB, WHT, DRED)[(k//2+i//4) % 3])
for k, x in enumerate((-3.0, 3.0)): ITEMS.append((f'Spin_Y_{(16, -16)[k]}_Brush{k+1}', brush, M.Translation((wx+(-2.6, 2.4)[k], wy+x, F))))
for x in (wx-5.2, wx+5.2):
    for y in (wy-4.1, wy+4.1): solid(pr, (x-.25, y-.25, F), (x+.25, y+.25, F+5.6), HULL, SKYB, .05)
    box(pr, (x, wy, F+5.8), (.6, 8.8, .6), HULL, SKYB, .06); [cyl(pr, (x, wy-3.9, F+z), (x, wy-3.7, F+z), .05, None, 8, PAINT, STEEL) for z in (1, 2, 3, 4)]
for y in (wy-4.1, wy+4.1): box(pr, (wx, y, F+5.8), (10.4, .4, .5), HULL, WHT, .04); [fc(pr, [(wx-5+2*i, y, F+.2), (wx-3+2*i, y, F+.2), (wx-3+2*i, y, F+5.5), (wx-5+2*i, y, F+5.5)], (0, sg, 0), GLASS, OFF) for i in range(5) for sg in (1,)]; box(col, (wx, y, F+1.5), (10, .3, 3))
box(pr, (wx+5.6, wy, F+6.7), (.2, 7.4, 1.2), PAINT, NAVY); text(pr, 'VEHICLE WASH', .62, (wx+5.72, wy, F+6.9), (0, 1, 0), UP, PAINT, WHT, 2); text(pr, 'NO SWIMMING', .3, (wx+5.72, wy, F+6.36), (0, 1, 0), UP, PAINT, YEL, 2); quad(pr, wx-5, wy-4, wx+5, wy+4, F+.008, GLASS, OFF); park(rov['Sand'], wx, wy, EAST, RB, F, 'RoverInTheWash')
R2 = random.Random(5)
for i in range(46): a, b = R2.uniform(-5.5, 7.5), R2.uniform(-3.8, 3.8); q = R2.uniform(.1, .3); lathe(pr, (wx+a, wy+b, F-q*.3), [(q, 0), (q*.9, q*.5), (q*.5, q*.85), (0, q)], 9, PAINT, WHT)
# parts shelves under the gallery
for i in range(5):
    y0 = 178+7*i
    for lv in range(3):
        box(pr, (-67.6, y0+3, F+.3+2.1*lv), (3.4, 6.2, .12), PAINT, ORANGE)
        for k in range(4): R.random() < .85 and box(pr, (-67.5+R.uniform(-.3, .3), y0+.8+1.5*k, F+.36+2.1*lv+(h_ := R.uniform(.5, 1.5))/2), (R.uniform(1.4, 2.6), 1.2, h_), PAINT, R.choice((WOOD, CREAM, TEAL, SKYB, shade(WOOD, .7))), .03)
    [box(pr, (x, y, F+2.9), (.14, .14, 5.8), PAINT, SKYB) for x in (-66, -69.2) for y in (y0, y0+6.1)]; box(col, (-67.6, y0+3, F+2.9), (3.4, 6.3, 5.8)); box(pr, (-65.88, y0+3, F+4.86), (.06, 2.6, .45), PAINT, WHT); text(pr, ('NOSES', 'TAILS', 'BITS IN BETWEEN', 'LEFT OVER', 'BEEPS')[i], .26, (-65.84, y0+3, F+4.86), (0, 1, 0), UP, PAINT, NAVY, 2)
# the grand prix: pit board, trophies, podium, a barrier of tyres
for i in range(9): park(flat, -(12+1.95*i), 224.0 if False else 241.4, 0, (), F); park(flat, -(12.9+1.95*i), 241.4, 0, (), F+.72) if i < 8 else None
box(col, (-19.8, 241.4, F+.7), (17.4, 1.8, 1.4)); bx = -20.5
for x, w, h, t in ((bx, 1.6, .9, '1'), (bx-1.7, 1.6, .6, '2'), (bx+1.7, 1.6, .4, '3')): solid(pr, (x-w/2, 246.4, F), (x+w/2, 247.8, F+h), PAINT, WHT, .02); text(pr, t, .36, (x, 246.39, F+h-.24), (1, 0, 0), UP, PAINT, DRED, 2)
box(pr, (bx, 249.2, F+2.7), (7.6, .14, 1.9), PAINT, BLK); [solid(pr, (bx+k*3.6-.08, 249.12, F), (bx+k*3.6+.08, 249.28, F+1.8), PAINT, STEEL) for k in (-1, 1)]; [text(pr, t, .34, (bx, 249.12, F+z), (1, 0, 0), UP, PAINT, c, 2) for t, z, c in (('VEHICLE HOLD GRAND PRIX', 3.3, YEL), ('1  MEDBAY   0:58.2', 2.78, WHT), ('2  GALLEY   0:58.9  (ON FIRE)', 2.36, WHT), ('NIGEL IS BANNED', 1.98, ORANGE))]
for i in range(12):
    for j in range(2): paint(-(31.4+.8*i), 243+.8*j, -(32.2+.8*i), 243.8+.8*j, BLK if (i+j) % 2 else WHT, .014)
park(bug['Red'], -34, 247.6, .05, BB, F, 'RacerOne'); park(bug['Green'], -38.2, 249.0, -.04, BB, F, 'RacerTwo')
def cone(x, y): put(x, y, F, 0, lambda s, c: [s.mat(M.Translation((x, y, F)) @ M.Scale(1.8, 4)), mach.cone(s, 0, 0)])
[cone(x, y) for x, y in ((-31.6, 218), (-41, 218.4), (30, 220.6), (42.4, 220.4), (17, 249.6), (28.6, 249.4), (44.8, 188.9), (8.8, 181), (-42.6, 243.6), (-30.2, 251))]
benches(-20.6, 178.0, 4, math.pi) if False else benches(-10.0, 214, 4, -math.pi/2)
for x, y in ((9.4, 219.5), (-9.4, 206)): solid(pr, (x-.5, y-.35, F), (x+.5, y+.35, F+2), HULL, DRED, .04); text(pr, 'COLA 2', .2, (x+(.505 if x > 0 else .505)-0*x, y, F+1.6), (0, 1, 0), UP, PAINT, WHT, 2) if x > 0 else None
# lookout chairs on the galleries
for sx in (1, -1): side(sx); [(box(pr, (64.4, y, -15.55), (.6, .6, .1), CLOTH, YEL, .03), box(pr, (64.72, y, -15.2), (.08, .6, .7), CLOTH, YEL, .03), cyl(pr, (64.4, y, -16), (64.4, y, -15.6), .05, None, 8, PAINT, STEEL)) for y in (196, 197, 198)]; [solid(pr, (69.05, y-.4, -16), (69.7, y+.4, -14), HULL, (TEAL, CREAM, ORANGE)[i % 3], .02) for i, y in enumerate((205, 205.8, 206.6, 207.4, 208.2))]
side(1)
# overhead cranes, one with a wheel on the hook
for sx, y in ((1, 218), (-1, 232)):
    side(sx); [box(sh, (x, 219, C-3.7), (.4, 62, .7), HULL, OCH) for x in (29.75, 42.85)]; [box(sh, (x, q, C-4.2), (.5, .7, .4), HULL, GREY) for x in (29.7, 42.9) for q in BEAMS]; [box(sh, (36.3, y+e, C-2.9), (13.5, .5, .9), HULL, YEL, .05) for e in (-1.1, 1.1)]; box(sh, (36, y, C-2.6), (3, 3, .8), HULL, DARK, .08); txt(sh, '20 T' if sx > 0 else '19 T', .6, (32.4, y-1.36, C-2.9), (1, 0, 0), BLK)
side(1)
for n, s_, x, y, dr in (('Swing_X_5_3_CraneWheel', tyre, 36, 218, 4.6), ('Swing_X_4_2_CraneHook', None, -36, 232, 4.0)):
    p = proto(n); [cyl(p, (d, 0, 0), (d, 0, -dr), .03, None, 5, PAINT, STEEL, False) for d in (-.2, .2)]; box(p, (0, 0, -dr-.2), (.7, .4, .5), PAINT, YEL, .05); cyl(p, (0, 0, -dr-.9), (0, 0, -dr-.4), .06, None, 6, PAINT, STEEL)
    if s_: p.mat(M.Translation((0, 0, -dr-2.7))); VH.wheel(p, 0, 0, .92, .72, STEEL); p.mat(M())
    ITEMS.append((n, p, M.Translation((x, y, C-3.0))))
SOCK += [(f'Light_Bay_{i}', V((sx*x, y, C-3.4))) for i, (sx, x, y) in enumerate((sx, x, y) for sx in (1, -1) for x in (24, 54) for y in (192, 219, 247))]+[('Light_Room_Keys', V((36, 258.6, F+2.6)))]

JOKES = [('NOT A PARKING', 'SPACE'), ('IT WAS HERE', 'FIRST'), ('PLEASE DO NOT', 'HONK AT IT'), ('HOLDS UP', 'THE GARDEN'), ('REVERSE', 'GENTLY'), ('HAS NEVER', 'MOVED'), ('YOUR INSURANCE', 'KNOWS ME'), ('LOOK', 'BEHIND YOU'), ('I SAW THAT',), ('LAST ONE.', 'WELL DONE'), ('MIND', 'THE COLUMN'), ('NOT', 'MOVING'), ('BIGGER', 'THAN YOU'), ('HOLDS UP', 'THE POND'), ('NO HUGGING',), ('OUT OF ORDER?', 'NO.  WORKING'), ('COUNT ME',), ('SPARE PART:', 'NO'), ('LEAN HERE', 'ON BREAKS'), ('THE END',)]
for i, (x, y) in enumerate(halls.COLS['vehicle']): column(sh, x, y, F, C, shade(TEAM[1 if x > 0 else -1][0], .9), i+1, JOKES[i], (1 if x > 0 else -1)*(1 if abs(x) < 36 else -1))      # the numbers face the road between the rows

for k in (1, -1):                        # casing round the shaft of stairs E, which leans 0.2 m into the hold
    solid(sh, (k*69.45, 214.7, F), (k*70, 219.9, C), HULL, CREAM); box(sh, (k*69.43, 217.3, F+.5), (.06, 5.2, 1.), PAINT, YEL); text(sh, 'STAIRS E', .7, (k*69.4, 216.6, F+4), (0, -k, 0), UP, PAINT, NAVY, 2)
import escape; escape.fit('vehicle', [sh, pr], SOCK)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sh.fine = (24, 6); root = add('VehicleHold', None); obs = [add(s.name, mesh(s), root) for s in (sh, pr)]; cache = {}
for n, s, m in ITEMS: cache.get(s.name) or cache.__setitem__(s.name, mesh(s)); add(n, cache[s.name], root, m)
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, [o for o in vis if o.name.startswith(('Swing_', 'Spin_'))], 7, 32, .36)
print('tris', sum(len(o.data.polygons) for o in vis if o.data), {k: (len(v.polygons), CNT.get(k)) for k, v in cache.items()}, 'nodes', len(vis))
export(f'{OUT}/interior_vehicle.glb', vis, export_tangents=True)
croot = add('VehicleHoldCollision', None); cs = [croot, add('VehicleCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_vehicle_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='vehicle_hold', file='interior_vehicle.glb', collider='interior_vehicle_collider.glb', min=[-X1, F, -YB], max=[X1, C, -YA], lights=[]), open(f'{OUT}/hall_vehicle.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.06, .065, .07, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 5000 if 'Bay' in n else 160; l.color = (1, .92, .8); l.shadow_soft_size = 1. if 'Bay' in n else .2; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = F+1.7; VW = {'cols': ((52, 226, E), (70, 200, F+6), 14), 'shaft': ((60, 232, E), (70, 217, F+5), 15), 'drill': ((58, 262, E), (55, 252, F+2.3), 20), 'jamb': ((-13, 230, E), (-7.5, 239, F+2), 18), 'keys': ((36, 252, E), (36, 262, F+1.8), 22), 'enter': ((8.2, WY, E), (50, 206, F+3), 14), 'rovers': ((38, 180, E), (54, 204, F+1.5), 15), 'ice': ((44, 214, E), (54, 210, F+3), 16), 'crawler': ((40, 243, E), (55, 252, F+2), 15), 'gate': ((30, 240, E), (25, 262, F+4), 14), 'high': ((66, 178, -14.2), (25, 235, F), 14), 'loader': ((18, 204, E), (11, 214, F+2), 16), 'port': ((-8.2, WY, E), (-50, 196, F+3), 14), 'wash': ((-40, 205.2, E), (-52, 212.2, F+2.5), 15), 'race': ((-33, 238, E), (-24, 250, F+1.5), 15), 'wings': ((-9, 197, E), (-20, 184, F+3), 15), 'phigh': ((-66, 178, -14.2), (-25, 235, F), 14), 'cross': ((-12, 233, E), (20, 231, F+2.5), 15), 'balls': ((-28, 252, E), (-12, 258, F+1), 15), 'hill': ((18.6, 199, E), (11, 189, F+1), 16)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/vh_{k}.png'; bpy.ops.render.render(write_still=True)
