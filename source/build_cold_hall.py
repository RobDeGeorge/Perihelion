"""The cold store: 100 x 60 x 16 m of frozen food forward of the vehicle hold, and the seed vault, 40 x 24 x 12 m, behind a round door at its forward end. Same origin, axes and deck grid as the shell.
Writes interior_cold.glb, its collider and hall_cold.json.   usage: python build_cold_hall.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import json, halls, deep, mach, cabin
H = halls.COLD; X, XD, YA, YD, YB, F, C, KX, KW, KH = (H[k] for k in ('x', 'dock', 'y0', 'yd', 'y1', 'z0', 'z1', 'way_x', 'way', 'way_h')); VX0, VX1, VA, VB = H['vault']; VZ = H['vz']
L0, L1, _, LY = halls.VEH['lift']; NX0, NX1, NY = L0-1.2, L1+1.2, LY+1.6                     # the freight lift's shaft stands in the dock
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); SKYB = (.12, .32, .50); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); ICE = (.55, .74, .84); PALE = (.70, .76, .80); FROST = (.84, .90, .94); CONC = (.60, .64, .68); FUR = (.30, .13, .05)
sh, rk, pr = [Sec('Cold_'+n) for n in ('Shell', 'Racks', 'Props')]; ITEMS = []; SOCK = []; R.seed(41); XV, YV = V((1, 0, 0)), V((0, 1, 0)); ab = lambda v: V([abs(e) for e in v])
ICEB, SEED = 40, 41; MATS[ICEB] = mk('Ice', None, (.45, .70, .85), .08, 0, alpha=.34); MATS[SEED] = mk('SeedLight', None, (0, 0, 0), 1, 0, (.10, .55, 1), 2.2)
def fc(s, p, n, mat, c, coll=False):
    """quad facing n"""
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def put(x, y, z, a, fn): place(pr, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), fn)
def move(name, s, p, parent=None): ITEMS.append((name, s, M.Translation(V(p)), parent))
def paint(x0, y0, x1, y1, c=YEL, k=.010, z=F): quad(pr, min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), z+k, PAINT, c)
SOUTH, NORTH, EAST, WEST = V((0, -1, 0)), V((0, 1, 0)), V((1, 0, 0)), V((-1, 0, 0))
def sign(s, o, n, w, h, lines, bg=NAVY, c=WHT, d=.08):
    """board facing n; lines = (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n); r = UP.cross(n); box(s, o, ab(r)*w+ab(n)*d+UP*h, PAINT, bg, .015)
    for l in lines: text(s, l[0], l[1], o+n*(d/2+.012)+UP*l[2], r, UP, PAINT, l[3] if len(l) > 3 else c, 2)

# ------------------------------------------------------------------ SHELL
LVC = [(F, .3, MECH, DARK), (F+.9, .3, PAINT, YEL), (F+1.15, .1, HULL, SKYB), (F+4, .1, HULL, PALE), (F+9, .1, PAINT, ICE), (F+9.4, .1, HULL, shade(PALE, .8)), (C, .1, HULL, GREY)]
LVV = [(VZ, .3, MECH, DARK), (VZ+.5, .3, PAINT, STEEL), (VZ+.7, .1, HULL, shade(NAVY, 3.4)), (VZ+5.2, .1, SEED, OFF), (VZ+5.32, .1, HULL, shade(NAVY, 2.4)), (C, .1, HULL, GREY)]
def wall(a, b, n, m, LV, holes=(), ribs=True):
    """wall from a to b facing n in m bays; holes = (u0, u1, z0, z1)"""
    a, b, n = V((*a, 0)), V((*b, 0)), V(n); L = (b-a).length; t = (b-a)/L; w = L/m; at = lambda u, d, z: a+t*u+n*d+UP*z; e, k = ab(t), ab(n); z0_, z1_ = LV[0][0], LV[-1][0]
    us = sorted({round(i*w, 3) for i in range(m+1)}|{q for h in holes for q in h[:2]}); zs = sorted({l[0] for l in LV}|{q for h in holes for q in h[2:]})
    for u0, u1 in zip(us, us[1:]):
        q = R.uniform(.94, 1.04)
        for z0, z1 in zip(zs, zs[1:]):
            if any(h[0]-.01 < u0 and u1 < h[1]+.01 and z0 > h[2]-.01 and z1 < h[3]+.01 for h in holes): continue
            i = max(j for j, l in enumerate(LV) if l[0] <= z0+.01); _, d, mat, c = LV[i]; fc(sh, [at(u0, d, z0), at(u1, d, z0), at(u1, d, z1), at(u0, d, z1)], n, mat, shade(c, q)); fc(col, [at(u0, 0, z0), at(u1, 0, z0), at(u1, 0, z1), at(u0, 0, z1)], n, HULL, OFF)
            if i == 1 and abs(z1-LV[2][0]) < .01: fc(sh, [at(u0, .3, z1), at(u1, .3, z1), at(u1, .1, z1), at(u0, .1, z1)], UP, PAINT, LV[1][3])
    for i in range(m+1):
        u = i*w
        if not ribs or any(h[0]-1.2 < u < h[1]+1.2 for h in holes): continue
        box(sh, at(u, .3, (z0_+z1_)/2), e*.8+k*.6+UP*(z1_-z0_), HULL, GREY, .08); box(col, at(u, .3, z0_+4), e*.8+k*.6+UP*8); box(sh, at(u, .63, z0_+6), e*.18+k*.07+UP*3, SEED if LV is LVV else BAY)
def tiles(x0, y0, x1, y1, z, top, c, sz=4.):
    nx, ny = max(1, round((x1-x0)/sz)), max(1, round((y1-y0)/sz)); dx, dy = (x1-x0)/nx, (y1-y0)/ny; col.face([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
    for i in range(nx):
        for j in range(ny): a, b = x0+dx*i, y0+dy*j; quad(sh, a, b, a+dx, b+dy, z, FLOOR, shade(c, R.uniform(.9, 1.06))); fc(sh, [(a, b, top), (a+dx, b, top), (a+dx, b+dy, top), (a, b+dy, top)], -UP, HULL if R.random() < .7 else MECH, shade(STEEL, R.uniform(.42, .6)))
for q in ((-XD, YA, NX0, NY), (NX1, YA, XD, NY), (-XD, NY, XD, YD), (-X, YD, X, YB)): tiles(*q, F, C, CONC)
wall((-XD, YA), (NX0, YA), NORTH, 6, LVC, [(XD-KX-KW, XD-KX+KW, F, F+KH)]); wall((NX1, YA), (XD, YA), NORTH, 2, LVC, [(KX-KW-NX1, KX+KW-NX1, F, F+KH)])
wall((NX0, YA), (NX0, NY), WEST, 1, LVC, ribs=False); wall((NX1, YA), (NX1, NY), EAST, 1, LVC, ribs=False); wall((NX0, NY), (NX1, NY), NORTH, 1, LVC, ribs=False)
DW, DH, DZ = 1.2, 2.75, VZ+1.4                                                               # way into the vault, half width and height, middle of the round door
for k in (-1, 1): n = V((-k, 0, 0)); wall((k*XD, YA), (k*XD, YD), n, 2, LVC); wall((k*XD, YD), (k*X, YD), SOUTH, 1, LVC, ribs=False); wall((k*X, YD), (k*X, YB), n, 4, LVC)
wall((-X, YB), (X, YB), SOUTH, 9, LVC, [(X-DW, X+DW, VZ, VZ+DH)])
tiles(VX0, VA, VX1, VB, VZ, C, shade(NAVY, 5.)); wall((VX0, VA), (VX1, VA), NORTH, 5, LVV, [(-DW-VX0, DW-VX0, VZ, VZ+DH)]); wall((VX0, VB), (VX1, VB), SOUTH, 5, LVV); wall((VX0, VA), (VX0, VB), EAST, 3, LVV); wall((VX1, VA), (VX1, VB), WEST, 3, LVV)
def passage(x, w, y0, y1, z, h, c, lamp=WHITE):
    fc(sh, [(x-w, y0, z), (x+w, y0, z), (x+w, y1, z), (x-w, y1, z)], UP, FLOOR, STEEL, True); fc(sh, [(x-w, y0, z+h), (x+w, y0, z+h), (x+w, y1, z+h), (x-w, y1, z+h)], -UP, HULL, GREY)
    for e in (-1, 1): q = x+e*w; fc(sh, [(q, y0, z), (q, y1, z), (q, y1, z+1.2), (q, y0, z+1.2)], (-e, 0, 0), PAINT, c); fc(sh, [(q, y0, z+1.2), (q, y1, z+1.2), (q, y1, z+h), (q, y0, z+h)], (-e, 0, 0), HULL, PALE); fc(col, [(q, y0, z), (q, y1, z), (q, y1, z+h), (q, y0, z+h)], (-e, 0, 0), HULL, OFF)
    box(sh, (x, (y0+y1)/2, z+h-.03), (w*1.2, .3, .05), lamp)
for k in (-1, 1):                                                                            # ways in, with a curtain of clear strips
    x = k*KX; passage(x, KW, halls.VEH['y1'], YA, F, KH, SKYB)
    for i in range(14): a = x-KW+.02+i*2*KW/14; q = [(a, YA-.12-.03*(i % 2), F+.06), (a+.26, YA-.12-.03*(i % 2), F+.06), (a+.26, YA-.14, F+KH), (a, YA-.14, F+KH)]; fc(sh, q, NORTH, GLASS, OFF); fc(sh, q, SOUTH, GLASS, OFF)
    [box(sh, (x+e*(KW+.2), YA+.32, F+KH/2+.2), (.4, .64, KH+.4), PAINT, YEL) for e in (-1, 1)]; [box(sh, (x+e*(KW+.2), YA+.65, F+.5+.9*i), (.42, .02, .4), PAINT, BLK) for e in (-1, 1) for i in range(4)]
    box(sh, (x, YA+.32, F+KH+.2), (2*KW, .64, .4), PAINT, YEL); sign(sh, (x, YA+.6, F+KH+1.1), NORTH, 5.4, 1.2, [('WAY OUT  VEHICLES', .42, .2), ('WARM PEOPLE THIS WAY', .2, -.36, YEL)], SKYB, WHT, .16); box(sh, (x, YA+.62, F+KH+1.85), (1.6, .12, .12), GREEN)
for z in (C-.3, C-2.0): [box(sh, (0, y, z), (2*X, .5, .3), HULL, GREY) for y in (292.4, 300.8, 309.2, 317.6)]; box(sh, (0, YD, z), (2*XD, .5, .3), HULL, GREY); [box(sh, ((a+b)/2, 275, z), (b-a, .5, .3), HULL, GREY) for a, b in ((-XD, NX0), (NX1, XD))]
for y in (YD, 292.4, 300.8, 309.2, 317.6):
    for i in range(24): a, b = -X+3.5*i, -X+3.5*(i+1); cyl(sh, (a, y, C-1.9 if i % 2 else C-.4), (b, y, C-.4 if i % 2 else C-1.9), .1, None, 5, HULL, GREY, False)
for x in (-38, -30, -14.6, 0, 14.6, 21.8, 29, 38):
    for y in (288.2, 296.6, 305, 313.4, 321.8): box(sh, (x, y, C-.5), (1.1, 5.4, .4), HULL, DARK, .08); box(sh, (x, y, C-.72), (.8, 5., .08), BAY)
for x in (-44, -30, -16, -2, 38, 46): [(box(sh, (x, y, C-.5), (1.1, 5.4, .4), HULL, DARK, .08), box(sh, (x, y, C-.72), (.8, 5., .08), BAY)) for y in (270.6, 279.4)]
for x, r, c in ((-41, .35, FROST), (41, .35, FROST), (-5.4, .3, SKYB), (5.4, .3, ORANGE)): cyl(sh, (x, YD, C-2.6), (x, YB, C-2.6), r, None, 12, HULL, c, False); [cyl(sh, (x, y-.1, C-2.6), (x, y+.1, C-2.6), r*1.2, None, 12, MECH, STEEL) for y in (292.4, 300.8, 309.2, 317.6)]
sign(sh, ((NX0+NX1)/2, NY+.16, F+9.6), NORTH, 14, 3.4, [('COLD STORE', 1.5, .45), ('MINUS 24.  FEELS LIKE MINUS 24', .5, -1.0, YEL)], NAVY, WHT, .2); sign(sh, ((NX0+NX1)/2, NY+.12, F+5.2), NORTH, 9, 1.0, [('BEHIND THIS WALL: A LIFT.  IT IS WARM IN THERE', .27, 0)], SKYB)

# ------------------------------------------------------------------ RACKS and their stacker cranes
Y0, Y1, NB, NL, LH = 288., 318., 10, 6, 2.05
GOODS = (WOOD, shade(WOOD, 1.3), CREAM, SKYB, TEAL, DRED, (.12, .40, .18), YEL, ORANGE, PALE)
def rack(x, no, words):
    bw = (Y1-Y0)/NB; box(col, (x, (Y0+Y1)/2, F+6.2), (3.0, Y1-Y0+.2, 12.4))
    for i in range(NB+1): y = Y0+bw*i; [box(rk, (x+e, y, F+6.2), (.12, .12, 12.4), PAINT, SKYB) for e in (-1.44, 1.44)]; [box(rk, (x, y, F+1+2.4*j), (2.8, .06, .06), PAINT, SKYB) for j in range(5)]
    for l in range(NL):
        z = F+.12+LH*l
        for e in (-1.44, 1.44): box(rk, (x+e, (Y0+Y1)/2, z), (.08, Y1-Y0, .16), PAINT, ORANGE)
        for i in range(NB):
            for e in (-1, 1):
                if R.random() < .12: continue
                y = Y0+bw*(i+.5); xx = x+e*.74; c = R.choice(GOODS); c = shade(c, R.uniform(.8, 1.1)); box(rk, (xx, y, z+.16), (1.3, 2.6, .12), PAINT, WOOD); b = z+.22; k = R.random()
                if k < .5:
                    h = R.uniform(1.0, 1.55); box(rk, (xx, y, b+h/2), (1.25, 2.5, h), PAINT, c); box(rk, (xx, y, b+h+.02), (1.28, 2.53, .05), PAINT, FROST); fc(rk, [(xx+e*.632, y-.5, b+h*.35), (xx+e*.632, y+.5, b+h*.35), (xx+e*.632, y+.5, b+h*.7), (xx+e*.632, y-.5, b+h*.7)], (e, 0, 0), PAINT, WHT)
                elif k < .85:
                    for j in range(3): h = R.uniform(.7, 1.5); yy = y-.85+.85*j; box(rk, (xx, yy, b+h/2), (1.2, .8, h), PAINT, shade(R.choice(GOODS), .95)); box(rk, (xx, yy, b+h+.015), (1.22, .82, .04), PAINT, FROST)
                else:
                    for j in range(3): cyl(rk, (xx, y-.85+.85*j, b), (xx, y-.85+.85*j, b+1.2), .4, None, 12, PAINT, c); cyl(rk, (xx, y-.85+.85*j, b+1.2), (xx, y-.85+.85*j, b+1.25), .38, None, 12, PAINT, FROST)
    for y, n in ((Y0-.12, SOUTH), (Y1+.12, NORTH)): sign(rk, (x, y, F+3.6), n, 2.8, 1.5, [(str(no), .62, .28), (words, .24 if len(words) < 12 else .17, -.42, YEL)], NAVY, WHT, .06); solid(rk, (x-1.5, y-.1, F), (x+1.5, y+.1, F+.5), PAINT, YEL)
for i, (x, w) in enumerate(((-18.2, 'PEAS'), (-11, 'MORE PEAS'), (11, 'CHIPS'), (18.2, 'FISH FINGERS'), (25.4, 'BREAD'), (32.6, 'NOBODY KNOWS'))): rack(x, i+1, w)
def stacker(x, n, rate, reach, z_rate):
    s = proto('Stacker'+n); box(s, (0, 0, .35), (.9, 4.2, .5), HULL, YEL, .05); [cyl(s, (-.3, y, .16), (.3, y, .16), .16, None, 12, MECH, GUN) for y in (-1.7, 1.7)]; [box(s, (0, y, 6.2), (.4, .4, 11.4), HULL, YEL, .04) for y in (-1.3, 1.3)]; box(s, (0, 0, 12.0), (.6, 3.4, .4), HULL, YEL, .04); box(s, (.0, 1.9, 1.5), (.7, .6, 1.6), HULL, CREAM, .04); [text(s, f'STACKER {n}', .34, (e*.21, -1.3, 4+k*4), (0, 0, 1), V((0, e*-1., 0)), PAINT, BLK, 2) for e in (-1, 1) for k in (0, 1)]; box(s, (0, 0, 12.32), (.25, .25, .25), RED)
    nm = f'Slide_Z_{rate}_{reach}_Stacker{n}'; move(nm, s, (x, 303, F)); c = proto('Carriage'+n); box(c, (0, 0, 0), (.8, 2.2, .3), HULL, ORANGE, .04); [box(c, (0, y, .5), (.7, .14, 1.0), HULL, ORANGE) for y in (-1.05, 1.05)]; box(c, (0, 0, .22), (1.3, 1.8, .12), PAINT, WOOD); box(c, (0, 0, .9), (1.2, 1.7, 1.2), PAINT, SKYB if n == 'A' else DRED); box(c, (0, 0, 1.52), (1.22, 1.72, .05), PAINT, FROST); move(f'Slide_Y_{z_rate}_430_Carriage{n}', c, (0, 0, 5.6), nm)
for x, *q in ((-14.6, 'A', 2, 1200, 5), (14.6, 'B', 3, 1200, 4), (29., 'C', 2, 1200, 7)):
    stacker(x, *q); box(rk, (x, 303, F+.05), (.16, 32, .1), MECH, STEEL); box(rk, (x, 303, F+12.45), (.16, 31, .14), MECH, STEEL); [box(rk, (x, y, F+12.45), (4.4, .14, .14), MECH, STEEL) for y in (288.5, 298, 308, 317.5)]
    for y, n in ((Y0-.3, SOUTH), (Y1+.3, NORTH)): rail(rk, (x-2.1, y, F), (x+2.1, y, F)); sign(rk, (x, y+n.y*.06, F+.86), n, 1.8, .42, [('ROBOTS ONLY.  THEY ARE SHY', .1, 0)], DRED, WHT, .04)

# ------------------------------------------------------------------ COLD AIR: ceiling units with three fans each
FAN = proto('ColdFan'); cyl(FAN, (0, -.1, 0), (0, .12, 0), .2, None, 12, PAINT, ORANGE)
for k in range(5): a = 2*math.pi*k/5; e = V((math.cos(a), 0, math.sin(a))); t = V((-e.z, 0, e.x)); u = (t+YV*.5).normalized(); obox(FAN, e*.5, e, u, e.cross(u), .32, .2, .03, PAINT, STEEL, 0, True)
def unit(x, y, z, n, no):
    s = n.y; box(sh, (x, y, z), (6.6, 1.5, 2.1), HULL, PALE, .08); [box(sh, (x+k*2.8, y, (z+1.+C)/2), (.16, .16, C-z-1.), PAINT, STEEL) for k in (-1, 1)]
    for k in range(3):
        o = V((x-2.1+2.1*k, y+s*.76, z)); cyl(sh, o, o+n*.02, .86, None, 22, PAINT, BLK); N = 22; p = lambda r, d, j: o+V((r*math.cos(2*math.pi*j/N), s*d, r*math.sin(2*math.pi*j/N)))
        for j in range(N): fc(sh, [p(.84, 0, j), p(.84, 0, j+1), p(.84, .3, j+1), p(.84, .3, j)], o-p(1, 0, j+.5), PAINT, SKYB); fc(sh, [p(.95, 0, j), p(.95, 0, j+1), p(.95, .3, j+1), p(.95, .3, j)], p(1, 0, j+.5)-o, PAINT, SKYB); fc(sh, [p(.84, .3, j), p(.84, .3, j+1), p(.95, .3, j+1), p(.95, .3, j)], n, PAINT, SKYB)
        move(f'Spin_Z_{(52, -47, 60)[k]}_ColdFan{no}{"abc"[k]}', FAN, o+n*.16)
    for _ in range(16): q = V((x+R.uniform(-3.2, 3.2), y+R.uniform(-.6, .6), z-1.04)); cyl(sh, q, q-UP*R.uniform(.2, .9), .05, .004, 5, PAINT, FROST, False)
for i, (x, y, z, n) in enumerate(((-26, YA+1.2, F+10.4, NORTH), (-2, YA+1.2, F+10.4, NORTH), (38, YA+1.2, F+10.4, NORTH), (-31, YB-1.2, F+11, SOUTH), (31, YB-1.2, F+11, SOUTH), (0, 288.5, F+11.6, SOUTH), (0, 313.5, F+11.6, NORTH))): unit(x, y, z, n, i+1)

# ------------------------------------------------------------------ SAMPLE 9, in the middle of the avenue
MY = 300.; solid(pr, (-3.6, MY-4.8, F), (3.6, MY+4.8, F+.5), HULL, DARK, .06)
for k in range(24): a = -3.6+.3*k; [fc(pr, [(a, y, F+.2), (a+.3, y, F+.2), (a+.3, y, F+.4), (a, y, F+.4)], n, PAINT, YEL if k % 2 else BLK) for y, n in ((MY-4.812, SOUTH), (MY+4.812, NORTH))]
def mammoth(s, c):
    B = lambda o, r, k=1.: cabin.blob(s, o, r, PAINT, shade(FUR, k), 1., 18)
    B((0, .5, 2.35), (1.0, 1.75, 1.05)); B((0, -.55, 2.75), (.92, 1.0, 1.05), 1.15); B((0, -1.85, 3.15), (.62, .68, .78), 1.1); B((0, -1.75, 3.75), (.45, .45, .38), .8)
    for x in (-.62, .62):
        for y in (-.75, 1.5): cyl(s, (x, y, 1.9), (x, y, .12), .36, .28, 12, PAINT, shade(FUR, .85)); cyl(s, (x, y, .0), (x, y, .14), .3, None, 12, PAINT, shade(FUR, .5))
        P = [(x*.55, -2.3, 2.8), (x*.95, -2.85, 2.2), (x*1.25, -3.35, 2.0), (x*1.05, -3.7, 2.3), (x*.6, -3.75, 2.75)]; [cyl(s, p, q, .12-.02*i, .10-.02*i, 9, PAINT, (.86, .80, .66)) for i, (p, q) in enumerate(zip(P, P[1:]))]; cabin.blob(s, (x*1.05, -1.55, 3.2), (.10, .34, .42), PAINT, shade(FUR, .9), 1., 10); cabin.blob(s, (x*.72, -2.36, 3.3), (.06, .06, .06), PAINT, YEL, 1., 8)
    P = [(0, -2.35, 3.0), (0, -2.65, 2.3), (0, -2.7, 1.5), (0, -2.75, .95), (0, -3.0, .75)]; [cyl(s, p, q, .28-.045*i, .235-.045*i, 11, PAINT, shade(FUR, 1.1)) for i, (p, q) in enumerate(zip(P, P[1:]))]; cyl(s, (0, 2.2, 2.6), (0, 2.45, 1.5), .06, .1, 7, PAINT, FUR)
put(0, MY+.7, F+.5, 0, mammoth)
base = [(-2.3, -4.4), (1.9, -4.5), (3.1, -3.3), (3.2, 2.6), (2.2, 4.3), (-1.8, 4.5), (-3.1, 3.1), (-3.2, -3.0)]; top = [(x*.86, y*.9) for x, y in base]; mid = [(x*1.02, y*.99) for x, y in base]; zs = (F+.5, F+2.6, F+5.7)
for A, B, z0, z1 in ((base, mid, *zs[:2]), (mid, top, *zs[1:])): [fc(pr, [(A[i][0], MY+A[i][1], z0), (A[(i+1) % 8][0], MY+A[(i+1) % 8][1], z0), (B[(i+1) % 8][0], MY+B[(i+1) % 8][1], z1), (B[i][0], MY+B[i][1], z1)], (sum(A[j][0] for j in (i, (i+1) % 8)), sum(A[j][1] for j in (i, (i+1) % 8)), 0), ICEB, OFF) for i in range(8)]
pr.face([(x, MY+y, zs[2]) for x, y in top], ICEB, OFF); box(col, (0, MY, F+3.), (6.2, 9, 5.4))
sign(pr, (0, MY-5.6, F+1.2), SOUTH, 3.6, 1.2, [('SAMPLE 9', .4, .22), ('FOUND IN ICE.  STAYS IN ICE', .18, -.3, YEL)], NAVY); sign(pr, (0, MY+5.6, F+1.2), NORTH, 3.6, 1.2, [('IT WAS FACING THE', .22, .2), ('OTHER WAY YESTERDAY', .22, -.2, YEL)], DRED); [box(pr, (e, MY+k*5.6, F+.3), (.08, .08, .6), PAINT, STEEL) for e in (-1.5, 1.5) for k in (-1, 1)]

# ------------------------------------------------------------------ PORT SIDE: ice cream, fish, igloo
def tub(x, y, z, c, name, r=1.35, h=1.8, open_=False):
    cyl(pr, (x, y, z), (x, y, z+h), r*.92, r, 26, PAINT, WHT); cyl(pr, (x, y, z+.45), (x, y, z+1.3), r*.945+.012, r*.98+.012, 26, PAINT, c, False); cyl(col, (x, y, z), (x, y, z+h), r, None, 10)
    if open_: cabin.blob(pr, (x, y, z+h-.06), (r*.94, r*.94, .34), PAINT, shade(c, 1.25), 1., 20)
    else: cyl(pr, (x, y, z+h), (x, y, z+h+.12), r*1.04, None, 26, PAINT, c)
    dark = sum(c) > 1.3; [text(pr, name, .30 if len(name) < 9 else .2, (x+e.x*(r+.03), y+e.y*(r+.03), z+.88), UP.cross(e), UP, PAINT, BLK if dark else WHT, 2) for e in (EAST, SOUTH)]
FL = (('VANILLA', (.86, .78, .52)), ('CHOC', (.24, .11, .05)), ('STRAWBERRY', (.82, .34, .40)), ('MINT', (.40, .72, .55)), ('PEA', (.30, .50, .14)), ('CARAMEL', (.70, .40, .12)), ('SPARE', (.45, .47, .50)))
for i in range(4): tub(-39.4+2.85*i, 323, F, FL[i][1], FL[i][0]); i < 3 and tub(-37.9+2.85*i, 323, F+1.92, FL[(i+4) % 7][1], FL[(i+4) % 7][0])
tub(-27.4, 320.6, F, FL[2][1], 'STAFF ONLY', open_=True); tub(-38.8, 319.6, F, FL[4][1], 'PEA'); cyl(pr, (-27.1, 320.4, F+1.7), (-26.2, 319.6, F+3.0), .035, None, 7, PAINT, WOOD); box(pr, (-27.2, 320.5, F+1.9), (.34, .3, .4), PAINT, STEEL)
sign(sh, (-34, YB-.85, F+6.2), SOUTH, 9, 1.8, [('ICE CREAM', .9, .25), ('11 TONNES.  MEDICAL USE', .32, -.58, YEL)], SKYB, WHT, .2)
def fishes(n):
    s = proto('Fish'); 
    for i in range(8):
        y = -4.9+1.4*i; k = R.uniform(.8, 1.2); c = shade((.30, .40, .48), R.uniform(.8, 1.3)); cyl(s, (0, y, 0), (0, y, -.6), .02, None, 5, PAINT, STEEL, False); cabin.blob(s, (0, y, -1.75*k-.25), (.17, .33*k, 1.05*k), PAINT, c, 1., 12); cabin.blob(s, (0, y-.13, -1.75*k-.25), (.15, .26*k, .95*k), PAINT, FROST, 1., 10)
        for e in (-1, 1): p = [V((0, y, -1.0*k)), V((0, y+e*.40*k, -.36*k)), V((0, y, -.62*k))]; s.face(p, PAINT, c); s.face(p[::-1], PAINT, c)
        for e in (-1, 1): cyl(s, (e*.10, y+.06, -2.5*k-.2), (e*.135, y+.06, -2.5*k-.2), .05, None, 8, PAINT, WHT); cyl(s, (e*.135, y+.06, -2.5*k-.2), (e*.142, y+.06, -2.5*k-.2), .025, None, 8, PAINT, BLK)
    return s
FISH = fishes(8)
for i, x in enumerate((-38, -33.5, -29)):
    for y in (289.6, 302.4): solid(pr, (x-.1, y-.1, F), (x+.1, y+.1, F+4.4), PAINT, STEEL)
    box(pr, (x, 296, F+4.4), (.16, 13, .2), MECH, STEEL); move(f'Swing_Z_{(5, 7, 6)[i]}_{(4, 6, 3)[i]}_Fish{i+1}', FISH, (x, 296, F+4.3)); quad(pr, x-1, 290, x+1, 302, F+.012, PAINT, (.56, .62, .66))
sign(pr, (-33.5, 289.2, F+4.9), SOUTH, 5.2, .9, [('FISH', .42, .12), ('THE THIRD ONE IS CALLED KEVIN', .15, -.3, YEL)], SKYB)
IX, IY = -23.5, 273.5; rings = [(2.4*math.cos(math.pi/2*i/7), 2.4*math.sin(math.pi/2*i/7)) for i in range(8)]      # igloo the night shift built
for i, ((r0, z0), (r1, z1)) in enumerate(zip(rings, rings[1:])):
    n = 18 if i < 5 else 9
    for k in range(n):
        a, b = 2*math.pi*(k+.5*(i % 2)+.03)/n, 2*math.pi*(k+.5*(i % 2)+.97)/n; m = (a+b)/2
        if i < 4 and abs((m-math.pi/2+math.pi) % (2*math.pi)-math.pi) < (.45 if i < 3 else .3): continue
        p = lambda r, z, t: V((IX+r*math.cos(t), IY+r*math.sin(t), F+z)); fc(pr, [p(r0, z0+.03, a), p(r0, z0+.03, b), p(max(r1, .02), z1-.03, b), p(max(r1, .02), z1-.03, a)], p(r0, z0+.5, m)-V((IX, IY, F-.5)), PAINT, shade(FROST, R.uniform(.92, 1.06))); fc(pr, [p(r0*.88, z0*.9, a), p(r0*.88, z0*.9, b), p(max(r1*.88, .02), z1*.9, b), p(max(r1*.88, .02), z1*.9, a)], V((IX, IY, F))-p(r0, z0, m), PAINT, ICE)
lathe(pr, (IX, IY, F), [(2.36*math.cos(math.pi/2*i/7), 2.36*math.sin(math.pi/2*i/7)) for i in range(4, 8)], 18, PAINT, shade(ICE, .8), False)
for e in (-1, 1): solid(pr, (IX+e*.75, IY+1.9, F), (IX+e*1.05, IY+3.3, F+1.35), PAINT, FROST, .06)
solid(pr, (IX-1.05, IY+1.9, F+1.35), (IX+1.05, IY+3.3, F+1.65), PAINT, FROST, .08); [box(col, (IX+2.1*math.cos(a), IY+2.1*math.sin(a), F+1), (1.2, 1.2, 2)) for a in [2*math.pi*k/10 for k in range(10) if k not in (2, 3)]]; box(pr, (IX, IY, F+.06), (1.6, 2.4, .12), CLOTH, ORANGE, .04); SOCK.append(('Light_Room_Igloo', V((IX, IY-.4, F+1.4))))
sign(pr, (IX+2.2, IY+3.0, F+.8), NORTH, 1.7, .8, [('NIGHT SHIFT', .2, .14), ('KNOCK FIRST', .14, -.18, YEL)], NAVY); box(pr, (IX+2.2, IY+2.98, F+.2), (.08, .06, .4), PAINT, WOOD)

# ------------------------------------------------------------------ DOCK: warm booth, trucks, pallets, robot penguins
bx0, bx1, by0, by1, bh = -40.2, -31.8, YA+.5, YA+6.4, 3.0; ww = .14
quad(pr, bx0, by0, bx1, by1, F+.02, CLOTH, DRED); solid(pr, (bx0-.2, by0-.2, F+bh), (bx1+.2, by1+.2, F+bh+.25), HULL, ORANGE, .05)
for x in (bx0, bx1): solid(pr, (x-ww/2, by0, F), (x+ww/2, by1, F+1), HULL, CREAM); [fc(pr, [(x, by0, F+1), (x, by1, F+1), (x, by1, F+bh), (x, by0, F+bh)], (k, 0, 0), GLASS, OFF) for k in (-1, 1)]; box(col, (x, (by0+by1)/2, F+2), (.1, by1-by0, 2)); [box(pr, (x, by0+(by1-by0)*i/3, F+2), (.12, .12, 2), PAINT, ORANGE) for i in range(4)]
for a, b in ((bx0, -36.9), (-35.4, bx1)): solid(pr, (a, by1-ww/2, F), (b, by1+ww/2, F+1), HULL, CREAM); [fc(pr, [(a, by1, F+1), (b, by1, F+1), (b, by1, F+bh), (a, by1, F+bh)], n, GLASS, OFF) for n in (NORTH, SOUTH)]; box(col, ((a+b)/2, by1, F+2), (b-a, .1, 2)); [box(pr, (x, by1, F+bh/2), (.14, .14, bh), PAINT, ORANGE) for x in (a, b)]
fc(pr, [(bx0, by0+.02, F), (bx1, by0+.02, F), (bx1, by0+.02, F+bh), (bx0, by0+.02, F+bh)], NORTH, HULL, CREAM); sign(pr, (-36, by1+.24, F+bh+.7), NORTH, 7.4, 1.1, [('WARM ROOM', .5, .16), ('MAXIMUM 3 PEOPLE AND 1 CAT', .17, -.34, YEL)], DRED, WHT, .12)
solid(pr, (-39.8, by0+.1, F), (-37.2, by0+.9, F+.76), HULL, DARK, .03); box(pr, (-38.5, by0+.5, F+.79), (2.7, .9, .05), PAINT, WOOD)
for i, n in enumerate(('life', 'log')): display(pr, n, (-39.1+1.15*i, by0+.35, F+1.2), (-1, 0, 0), UP, 1.0 if n != 'life' else .66, .56, 6, .03); keys(pr, (-39.1+1.15*i, by0+.72, F+.82), (-1, 0, 0), (0, -1, 0), .7, .2, 12, 3, .3)
solid(pr, (-35, by0+.1, F), (-32.3, by0+1.0, F+.45), CLOTH, TEAL, .08); box(pr, (-33.65, by0+.2, F+.8), (2.7, .24, .7), CLOTH, TEAL, .08); put(-33, by0+.6, F+.46, 0, lambda s, c: cabin.cat(s, 0, 0, 0)); solid(pr, (-32.9, by1-1.5, F), (-32.2, by1-.5, F+.8), HULL, GUN, .04); [box(pr, (-32.93, by1-1.35+.14*i, F+.45), (.04, .07, .5), EMBER, OFF) for i in range(6)]; put(-32.6, by1-1., F+.8, 0, lambda s, c: cabin.mug(s, 0, 0, 0, YEL)); SOCK += [('Light_Room_Warm', V((-36, by0+3, F+2.6)))]
for x, y, a in ((37.4, 271, 2.7), (39.6, 276.5, 1.9), (-9, 272.4, .4), (22, 285.2, -1.4)): put(x, y, F, a, lambda s, c: deep.truck(s, c, 0, 0, 0))
def pallets(s, c, n=6):
    for i in range(n): z = .16*i; [box(s, (0, k*.45, z+.13), (1.2, .28, .03), PAINT, shade(WOOD, .8+.1*(i % 4))) for k in (-1, 0, 1)]; [box(s, (k*.5, 0, z+.06), (.1, 1.2, .1), PAINT, shade(WOOD, .7)) for k in (-1, 0, 1)]
    box(c, (0, 0, .08*n), (1.2, 1.2, .16*n))
for x, y, a, n in ((33.4, 268.4, .1, 9), (34.9, 268.3, -.05, 6), (33.6, 270.1, .2, 3), (-12.6, 268.4, .05, 8), (-14.1, 268.3, -.1, 5), (8, 268.5, 0, 7)): put(x, y, F, a, lambda s, c, n=n: pallets(s, c, n))
def penguin(s, no):
    cabin.blob(s, (0, 0, .62), (.30, .27, .50), PAINT, BLK, 1., 16); cabin.blob(s, (0, -.07, .56), (.24, .235, .42), PAINT, WHT, 1., 14); cabin.blob(s, (0, 0, 1.14), (.20, .20, .20), PAINT, BLK, 1., 14); cyl(s, (0, -.17, 1.12), (0, -.38, 1.08), .06, .01, 8, PAINT, ORANGE); [cyl(s, (k*.09, -.165, 1.2), (k*.09, -.195, 1.2), .035, None, 10, GREEN, OFF) for k in (-1, 1)]; [cyl(s, (k*.16-.04, 0, .12), (k*.16+.04, 0, .12), .12, None, 14, PAINT, ORANGE) for k in (-1, 1)]; cyl(s, (0, 0, 1.32), (0, 0, 1.55), .01, None, 5, PAINT, STEEL); cabin.blob(s, (0, 0, 1.57), (.04, .04, .04), PAINT, DRED, 1., 8)
    for k in (-1, 1): obox(s, V((k*.31, 0, .72)), V((0, 1, 0)), V((k*.35, 0, -1)).normalized(), V((k, 0, .35)).normalized(), .11, .28, .04, PAINT, BLK, 0, True)
    text(s, str(no), .2, (0, -.315, .60), (1, 0, 0), UP, PAINT, NAVY, 2)
P1 = proto('Penguin'); penguin(P1, 1); move('Slide_X_4_450_Penguin1', P1, (-2, 281.6, F)); put(6.4, 286.6, F, .5, lambda s, c: penguin(s, 2)); put(7.3, 286.4, F, -.4, lambda s, c: penguin(s, 3)); put(-6.6, 319.4, F, 2.8, lambda s, c: penguin(s, 4)); put(-24.8, 318.6, F, 2.2, lambda s, c: penguin(s, 5))
sign(pr, (6.9, 287.62, F+1.9), SOUTH, 2.6, .8, [('STOCK ROBOTS', .22, .14), ('PLEASE DO NOT FEED', .15, -.18, YEL)], NAVY); 
for k in (-1, 1):
    for x in (9.0,): paint(k*x-.08, YD, k*x+.08, YB-9, WHT)
    paint(k*(KX-KW), YA+1, k*(KX-KW)+.12*k, YD-1.5); paint(k*(KX+KW), YA+1, k*(KX+KW)-.12*k, YD-1.5); paint(k*(KX-KW), 281.9, k*4, 282.02)
for x, y, r in ((-2.6, 292, 1.3), (4.8, 304, .9), (-6.5, 309, 1.1), (22, 300, 1.2), (37.5, 296, 1.6), (38, 312, 1.1), (-25.5, 311, 1.5), (-44.5, 279, 1.2), (3, 276, 1.4), (-34, 308, 1.8)): N = 11; pr.face([(x+r*(1+.25*math.sin(5*j+x))*math.cos(2*math.pi*j/N), y+r*(.8+.2*math.cos(3*j+y))*math.sin(2*math.pi*j/N), F+.013) for j in range(N)], PAINT, (.56, .62, .66))
sign(sh, (X-.4, 305, F+7), WEST, 9, 2.2, [('IF YOU CAN READ THIS', .5, .4), ('YOU HAVE STOPPED MOVING.  KEEP MOVING', .28, -.45, YEL)], SKYB, WHT, .2)

sign(sh, (38, YA+.85, F+5.6), NORTH, 9.5, 3.4, [('FORK TRUCK LEAGUE', .6, 1.1, YEL), ('1  BRENDA    212 PALLETS', .4, .3), ('2  STACKER B    211', .4, -.35), ('3  PENGUIN 4    1  (IT WAS A FISH)', .4, -1.0, ORANGE)], BLK, WHT, .2)
TY_ = 273.; box(sh, (NX1+.18, TY_, F+6.4), (.16, 2.6, 7.2), PAINT, WHT, .02); cyl(sh, (NX1+.34, TY_, F+4.2), (NX1+.34, TY_, F+9.4), .26, None, 16, PAINT, PALE); cyl(sh, (NX1+.40, TY_, F+3.8), (NX1+.40, TY_, F+5.1), .24, None, 16, PAINT, DRED); cabin.blob(sh, (NX1+.42, TY_, F+3.7), (.34, .6, .6), PAINT, DRED, 1., 18)
for i, t in enumerate(('-30', '-24', '-10', '0', 'HEAVEN')): z = F+4.5+1.15*i; box(sh, (NX1+.28, TY_-.5, z), (.04, .4, .06), PAINT, BLK); text(sh, t, .3 if i < 4 else .2, (NX1+.28, TY_+.85, z-.1), (0, 1, 0), UP, PAINT, DRED if i == 1 else BLK, 2)
# ------------------------------------------------------------------ THE ROUND DOOR
PY = YB-6; solid(sh, (-9, PY, F), (9, YB, VZ), HULL, shade(PALE, .8)); quad(sh, -8.98, PY+.02, 8.98, YB-.02, VZ+.006, FLOOR, STEEL); flight(sh, -2.4, 2.4, PY-6, PY, F, VZ)
for a, b in (((-9, PY, VZ), (-2.4, PY, VZ)), ((2.4, PY, VZ), (9, PY, VZ)), ((-9, PY, VZ), (-9, YB, VZ)), ((9, PY, VZ), (9, YB, VZ))): rail(sh, a, b)
for i in range(30): a = -9+.6*i; abs(a+.3) > 2.5 and fc(sh, [(a, PY-.012, VZ-.3), (a+.6, PY-.012, VZ-.3), (a+.6, PY-.012, VZ-.05), (a, PY-.012, VZ-.05)], SOUTH, PAINT, YEL if i % 2 else BLK)
for k in (-1, 1): sign(sh, (k*5.7, PY-.05, F+2.), SOUTH, 5.4, 1.7, [('SEED VAULT', .62, .28), ('EVERY PLANT WE MIGHT MISS' if k < 0 else 'WIPE YOUR FEET, ALL OF THEM', .2, -.48, YEL)], NAVY)
passage(0, DW, YB, VA, VZ, DH, STEEL, SEED)
[box(sh, (e*(DW+.17), VA+.18, VZ+DH/2+.15), (.34, .36, DH+.3), PAINT, STEEL) for e in (-1, 1)]; box(sh, (0, VA+.18, VZ+DH+.15), (2*DW, .36, .3), PAINT, STEEL); fc(sh, [(-DW, VA, VZ+.004), (DW, VA, VZ+.004), (DW, VA+.36, VZ+.004), (-DW, VA+.36, VZ+.004)], UP, FLOOR, STEEL); sign(sh, (0, VA+.3, VZ+DH+.75), NORTH, 3.4, .7, [('BACK TO THE COLD', .24, 0)], SKYB, WHT, .3)
def hoop(o, r0, r1, d0, d1, n, c, m=40, s=sh):
    """ring round an axis along y, from o.y+n*d0 out to o.y+n*d1"""
    o = V(o); p = lambda r, d, j: o+V((r*math.cos(2*math.pi*j/m), n*d, r*math.sin(2*math.pi*j/m)))
    for j in range(m): out_ = p(1, 0, j+.5)-o; fc(s, [p(r0, d1, j), p(r0, d1, j+1), p(r1, d1, j+1), p(r1, d1, j)], (0, n, 0), HULL, c); fc(s, [p(r1, d0, j), p(r1, d0, j+1), p(r1, d1, j+1), p(r1, d1, j)], out_, HULL, shade(c, .8)); fc(s, [p(r0, d0, j), p(r0, d0, j+1), p(r0, d1, j+1), p(r0, d1, j)], -out_, HULL, shade(c, .7))
O = V((0, YB, DZ)); hoop(O, 1.95, 3.0, 0, .75, -1, STEEL); hoop(O, 2.25, 2.7, .75, .9, -1, ORANGE)
for a, b, z0, z1 in ((-2.1, -DW, VZ, VZ+3.6), (DW, 2.1, VZ, VZ+3.6), (-DW, DW, VZ+DH, VZ+3.6)): fc(sh, [(a, YB-.32, z0), (b, YB-.32, z0), (b, YB-.32, z1), (a, YB-.32, z1)], SOUTH, MECH, GUN); box(col, ((a+b)/2, YB-.35, (z0+z1)/2), (b-a, .6, z1-z0))
for e in (-1, 1): fc(sh, [(e*DW, YB-.32, VZ), (e*DW, YB, VZ), (e*DW, YB, VZ+DH), (e*DW, YB-.32, VZ+DH)], (-e, 0, 0), PAINT, STEEL)
fc(sh, [(-DW, YB-.32, VZ+DH), (DW, YB-.32, VZ+DH), (DW, YB, VZ+DH), (-DW, YB, VZ+DH)], -UP, PAINT, STEEL)
for j in range(20): a = 2*math.pi*(j+.5)/20; q = O+V((2.85*math.cos(a), -.75, 2.85*math.sin(a))); q.z > VZ and cyl(sh, q, q-YV*.1, .08, None, 6, MECH, GUN)
lx, ly = 3.75, YB-3.1                                                                        # the leaf, swung open on its hinge
for x0, x1, r, c in ((-.35, .3, 1.9, STEEL), (.3, .5, 1.6, shade(STEEL, .8)), (-.42, -.35, 1.5, ORANGE)): cyl(sh, (lx+x0, ly, DZ+.52), (lx+x1, ly, DZ+.52), r, None, 40, HULL, c)
for j in range(12): a = 2*math.pi*j/12; e = V((0, math.cos(a), math.sin(a))); q = V((lx+.05, ly, DZ+.52)); cyl(sh, q+e*1.85, q+e*2.12, .1, None, 10, MECH, GUN); cyl(sh, V((lx+.52, ly, DZ+.52))+e*.3, V((lx+.52, ly, DZ+.52))+e*1.5, .045, None, 6, MECH, STEEL)
handwheel(sh, (lx-.42, ly, DZ+.52), (-1, 0, 0), .8); handwheel(sh, (lx-.40, ly, DZ+.52), (-1, 0, 0), .55); box(col, (lx, ly, DZ+.5), (1.0, 3.8, 3.8))
for z in (DZ-.6, DZ+1.5): box(sh, (3.5, YB-.9, z), (.6, 1.4, .5), HULL, GUN, .05)
sign(sh, (0, YB-.5, VZ+5.7), SOUTH, 7.6, 1.5, [('SEED VAULT', .75, .2), ('DOOR WEIGHS 9 TONNES.  LEFT OPEN FOR THE CAT', .19, -.5, YEL)], NAVY, WHT, .3)

# ------------------------------------------------------------------ INSIDE THE VAULT
def cabinet(x, y0, y1, no, kind):
    solid(pr, (x-.62, y0, VZ), (x+.62, y1, VZ+3.3), HULL, shade(NAVY, 3.), .03); box(pr, (x, (y0+y1)/2, VZ+3.36), (.9, y1-y0-.1, .08), SEED); ny = int((y1-y0-.2)/.62); d = (y1-y0-.2)/ny
    for e in (-1, 1):
        for i in range(ny):
            for j in range(9): y, z = y0+.1+d*i, VZ+.2+.335*j; X_ = x+e*.632; fc(pr, [(X_, y+.03, z+.02), (X_, y+d-.03, z+.02), (X_, y+d-.03, z+.31), (X_, y+.03, z+.31)], (e, 0, 0), PAINT, shade(PALE, R.uniform(.62, 1.0))); R.random() < .34 and fc(pr, [(X_+e*.006, y+.08, z+.22), (X_+e*.006, y+.16, z+.22), (X_+e*.006, y+.16, z+.27), (X_+e*.006, y+.08, z+.27)], (e, 0, 0), SEED if R.random() < .8 else GREEN, OFF)
        box(pr, (x+e*.66, (y0+y1)/2, VZ+1.72), (.03, y1-y0-.2, .03), PAINT, STEEL)
    for y, n in ((y0-.03, SOUTH), (y1+.03, NORTH)): sign(pr, (x, y, VZ+2.3), n, 1.1, .8, [(no, .34, .12), (kind, .1, -.22, YEL)], NAVY, WHT, .04)
for i, (x, k) in enumerate(((-17, 'TREES'), (-13.4, 'BIGGER TREES'), (-9.8, 'WHEAT'), (9.8, 'BEANS'), (13.4, 'FLOWERS'), (17, 'WEEDS, JUST IN CASE'))):
    for a, b, q in ((331., 339., 'A'), (341.4, 349.4, 'B')): cabinet(x, a, b, f'{i+1}{q}', k)
TX, TY = 0., 341.5; lathe(pr, (TX, TY, VZ), [(2.6, 0), (2.6, .5), (2.4, .6), (2.4, .9), (2.0, .9)], 36, HULL, shade(NAVY, 3.), False); lathe(pr, (TX, TY, VZ), [(1.95, .9), (0, .95)], 28, PAINT, (.14, .08, .04), False); lathe(pr, (TX, TY, VZ), [(2.42, .66), (2.42, .74)], 36, SEED, OFF, False)
lathe(pr, (TX, TY, VZ), [(2.0, .9), (2.0, 5.6)], 32, GLASS, OFF); lathe(pr, (TX, TY, VZ), [(2.0, 5.6), (2.3, 5.6), (2.3, 6.1), (1.6, 6.4), (0, 6.5)], 36, HULL, shade(NAVY, 3.), False); lathe(pr, (TX, TY, VZ), [(1.9, 5.59), (0, 5.59)][::-1], 28, WHITE, OFF, False); cyl(pr, (TX, TY, VZ+6.4), (TX, TY, C), .35, None, 14, HULL, STEEL, False); cyl(col, (TX, TY, VZ), (TX, TY, VZ+4), 2.6, None, 14)
P = [V((TX, TY, VZ+.9)), V((TX+.1, TY, VZ+1.8)), V((TX-.05, TY+.08, VZ+2.8)), V((TX+.05, TY, VZ+3.7))]; [cyl(pr, a, b, .16-.03*i, .13-.03*i, 9, PAINT, (.26, .16, .09)) for i, (a, b) in enumerate(zip(P, P[1:]))]
for i in range(16): a = i*2.4; r = .35+.055*i % .75; z = VZ+2.7+1.9*((i*7) % 16)/16; q = V((TX+r*math.cos(a), TY+r*math.sin(a), z)); cyl(pr, (TX, TY, z-.35), q, .03, None, 4, PAINT, (.26, .16, .09), False); cabin.blob(pr, q, (.42, .42, .32), PAINT, shade((.12, .36, .10), R.uniform(.8, 1.4)), 1., 9)
for i in range(5): a = 1.3*i; cabin.blob(pr, (TX+1.05*math.cos(a), TY+1.05*math.sin(a), VZ+2.8+.3*i), (.09, .09, .09), PAINT, DRED, 1., 10)
sign(pr, (TX, TY-2.75, VZ+1.35), SOUTH, 2.9, .9, [('THE LAST APPLE TREE', .2, .2), ('IT IS NOT.  THERE ARE TWELVE UPSTAIRS.', .1, -.06, YEL), ('THIS SIGN KEEPS PEOPLE OFF IT', .1, -.26, YEL)], NAVY)
sign(sh, (0, VB-.5, VZ+7.6), SOUTH, 16, 3.0, [('1,204,118 SEEDS', 1.2, .45), ('1,204,119 BEFORE LUNCH', .5, -.9, YEL)], NAVY, WHT, .3); screen(sh, 'life', (-4, VB-.4, VZ+3.4), (1, 0, 0), UP, 3, 3); screen(sh, 'nav', (3, VB-.4, VZ+3.4), (1, 0, 0), UP, 5.4, 2.7)
solid(pr, (-3, VA+2.2, VZ), (-6.4, VA+3.1, VZ+.95), HULL, PALE, .04); box(pr, (-4.7, VA+2.65, VZ+.98), (3.6, 1.1, .05), PAINT, WOOD); display(pr, 'log', (-5.3, VA+2.6, VZ+1.35), (-1, 0, 0), UP, 1., .56, 6, .03); put(-3.7, VA+2.6, VZ+1.01, 0, lambda s, c: cabin.books(s, 0, 0, 0, 6, R)); sign(pr, (-4.7, VA+2.17, VZ+.5), SOUTH, 2.6, .5, [('SEED LIBRARY.  RETURNS IN TREES ONLY', .1, 0)], NAVY, WHT, .04)
for y in (334, 340, 346): box(sh, (0, y, C-.3), (40, .5, .4), HULL, GREY)
for x in (-15.2, -11.6, 0, 11.6, 15.2):
    for y in (331, 337, 343, 349): x and box(sh, (x, y, C-.5), (.3, 4.6, .12), SEED)
for x in (-6.2, 6.2): [box(sh, (x, y, C-.5), (.8, 4., .12), BAY) for y in (331, 337, 343, 349)]
SOCK += [(f'Light_Cold_{i}', V(p)) for i, p in enumerate(((-34, 276, F+12), (0, 277, F+12), (40, 275, F+12), (0, 291.5, F+9.6), (0, 309, F+9.6), (-32, 298, F+12), (-32, 316, F+12), (22, 303, F+13), (38, 296, F+12), (38, 314, F+12)))]+[('Light_Room_VaultA', V((0, 332, VZ+6))), ('Light_Room_VaultB', V((-11.6, 340, VZ+5))), ('Light_Room_VaultC', V((11.6, 340, VZ+5))), ('Light_Room_Tree', V((0, TY-3.6, VZ+4.5))), ('Light_Room_Door', V((-3, YB-3, VZ+4.6)))]

JOKES = [('DO NOT LICK',), ('HOLDS UP', 'DECK 24'), ('COLD', 'SHOULDER'), ('STAND BY ME',), ('MINUS 24', 'EVERY DAY'), ('ALMOST', 'THE END'), ('REALLY.', 'DO NOT LICK'), ('NOT', 'A FREEZER'), ('MIND', 'THE COLUMN'), ('ICE TO', 'MEET YOU'), ('FROZEN', 'TO THE SPOT'), ('SOMEBODY', 'LICKED THIS')]
for i, (x, y) in enumerate(halls.COLS['cold']): column(sh, x, y, F, C, shade(FROST, .8), i+1, JOKES[i], -1 if x > 0 else 1)      # the numbers face the avenue
import escape; escape.fit('cold', [sh, rk, pr], SOCK)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sh.fine = (24, 6); root = add('ColdStore', None); obs = [add(s.name, mesh(s), root) for s in (sh, rk, pr)]; cache = {}; made = {}
for n, s, m, p in ITEMS: cache.get(s.name) or cache.__setitem__(s.name, mesh(s)); assert n not in made, n; made[n] = add(n, cache[s.name], made[p] if p else root, m)
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, list(made.values()), 7, 32, .36)
print('tris', sum(len(o.data.polygons) for o in vis if o.data), {k: len(v.polygons) for k, v in cache.items()}, [len(o.data.polygons) for o in obs], 'nodes', len(vis))
export(f'{OUT}/interior_cold.glb', vis, export_tangents=True)
croot = add('ColdCollisionRoot', None); cs = [croot, add('ColdCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_cold_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='cold_store', label='Cold store', file='interior_cold.glb', collider='interior_cold_collider.glb', min=[-XD, F, -VB], max=[XD, C, -halls.VEH['y1']], lights=[]), open(f'{OUT}/hall_cold.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .065, .08, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 5000 if 'Cold' in n else 260; l.color = (1, .92, .8); l.shadow_soft_size = 1. if 'Cold' in n else .2; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 6; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = F+1.7; G = VZ+1.7; VW = {'way': ((KX, 263, E), (30, 290, F+3), 14), 'dock': ((40, 281, E), (0, 272, F+4), 13), 'ave': ((-3, 283, E), (0, 305, F+4), 14), 'beast': ((-6.5, 291, E), (0, 301, F+3), 15), 'beast2': ((6.8, 310, E), (0, 299, F+3), 15), 'crane': ((14.6, 286, E), (14.6, 310, F+5), 13), 'aisle': ((21.8, 287, E), (22.4, 310, F+4), 14), 'ice': ((-22, 312, E), (-34, 322, F+2.4), 14), 'fish': ((-24.5, 288.5, E), (-34, 297, F+2.6), 14), 'igloo': ((-20, 281, E), (-24, 273, F+1.4), 16), 'warm': ((-36, 279.5, E), (-36, 268, F+1.8), 16), 'warmin': ((-32.6, 271.6, E), (-38.5, 267, F+1), 14), 'door': ((-5, 312, E), (0.6, 326, VZ+2), 15), 'door2': ((-2.5, 321.4, G), (1.5, 326, VZ+1.6), 13), 'vault': ((0, 328.8, G), (0, 345, VZ+3.6), 13), 'tree': ((5.5, 333, G), (-2, 343, VZ+2.6), 14), 'cabs': ((-15.2, 330, G), (-14.6, 345, VZ+1.8), 14), 'outb': ((39, 287, E), (36, 315, F+5), 14), 'top': ((-40, 268, F+12), (15, 310, F), 13)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/cs_{k}.png'; bpy.ops.render.render(write_still=True)
