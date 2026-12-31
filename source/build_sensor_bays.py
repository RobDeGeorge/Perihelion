"""The two sensor bays in the bow prongs, 75 m long, narrowing from 29 to 10 m. Starboard listens, port looks. Same origin, axes and deck grid as the shell.
Writes interior_sensors.glb, its collider and hall_sensors.json.   usage: python build_sensor_bays.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import json, halls, deep, mach, cabin, fighter
H = halls.SENSOR; Y0, Y1, F, KN, WX = (H[k] for k in ('y0', 'y1', 'z0', 'knee', 'way_x')); G = 0.; t_ = lambda y: (y-Y0)/(Y1-Y0)
xi = lambda y: lerp(*H['xi'], t_(y)); xo = lambda y: lerp(*H['xo'], t_(y)); zc = lambda y: H['z1'][0] if y <= KN else lerp(*H['z1'], (y-KN)/(Y1-KN))
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); SKYB = (.12, .32, .50); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); PALE = (.70, .74, .76); BRASS = (.72, .48, .14); NIGHT = (.10, .13, .26); BLUE_T = (.10, .25, .55); SEA = (.10, .34, .36)
sh, rk, pr = [Sec('Sensor_'+n) for n in ('Shell', 'Racks', 'Props')]; ITEMS = []; SOCK = []; R.seed(19); XV, YV = V((1, 0, 0)), V((0, 1, 0)); ab = lambda v: V([abs(e) for e in v])
HORN = 42; MATS[HORN] = mk('HornBrass', None, (.78, .50, .16), .26, 1.0)
MIR = 40; MATS[MIR] = mk('Mirror', None, (.86, .90, .94), .04, 1.0)
def fc(s, p, n, mat=HULL, c=OFF, coll=False):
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
def show(s, name, o, n, w, h, case=True):
    """big screen facing n"""
    o, n = V(o), V(n); r = UP.cross(n); case and box(s, o-n*.06, ab(r)*(w+.24)+ab(n)*.12+UP*(h+.24), PAINT, BLK, .03); screen(s, name, o+n*.02, r, UP, w, h)
class On:
    """draw in the plane of a slanting side wall: x to the right, -y into the room, z up"""
    def __init__(q, s, k, outer, y): q.s = s; q.k = k; q.o = outer; q.y = y
    def __enter__(q):
        f = xo if q.o else xi; d = V((q.k*(f(q.y+1)-f(q.y)), 1, 0)).normalized(); n = V((-d.y, d.x, 0)); n = n if n.x*q.k*(-1 if q.o else 1) > 0 else -n; r = UP.cross(n); p = (q.k*f(q.y), q.y, 0)
        q.s.mat(M(((r.x, -n.x, 0, p[0]), (r.y, -n.y, 0, p[1]), (0, 0, 1, 0), (0, 0, 0, 1)))); return q.s
    def __exit__(q, *a): q.s.mat(M())

# ------------------------------------------------------------------ SHELL, the same for both but for its colours
NB = 10; YS = [Y0+(Y1-Y0)*i/NB for i in range(NB+1)]; TINT = {1: (SEA, PALE, ORANGE), -1: (shade(NIGHT, 1.7), shade(NIGHT, 3.2), BRASS)}; CW, YG, YE = 2.6, 402., 444.; PA, PB, PX = 411.5, 417., 28.4; SX0, SX1 = 37.2, 38.8
def side(k, f, outer):
    a, b, c = TINT[k]; LV = [(F, .3, MECH, DARK), (F+.9, .3, PAINT, c), (F+1.15, .1, HULL, a), (F+4, .1, HULL, b), (G+4, .1, PAINT, c), (G+4.35, .1, HULL, shade(b, .8)), (99, 0, 0, 0)]; s = k*(-1 if outer else 1)
    for y0, y1 in zip(YS, YS[1:]):
        q = R.uniform(.94, 1.05); at = lambda y, d, z: V((k*f(y)+s*d, y, z)); C0, C1 = zc(y0), zc(y1); n = V((s, 0, 0))
        for (z0, d, m, col_), (z1, *_) in zip(LV, LV[1:]): z1 < 90 or None; fc(sh, [at(y0, d, z0), at(y1, d, z0), at(y1, d, min(z1, C1)), at(y0, d, min(z1, C0))], n, m, shade(col_, q))
        fc(sh, [at(y0, .3, F+1.15), at(y1, .3, F+1.15), at(y1, .1, F+1.15), at(y0, .1, F+1.15)], UP, PAINT, c); fc(col, [at(y0, 0, F), at(y1, 0, F), at(y1, 0, C1), at(y0, 0, C0)], n, HULL, OFF)
    for y in YS[1:-1]: box(sh, (k*f(y)+s*.4, y, (F+zc(y))/2), (.8, .7, zc(y)-F), HULL, GREY, .08); box(col, (k*f(y)+s*.4, y, F+3.5), (.8, .7, 7)); box(col, (k*f(y)+s*.4, y, G+2), (.8, .7, 4)); [box(sh, (k*f(y)+s*.82, y, z), (.07, .18, 2.6), BAY if k > 0 else BLUE) for z in ((F+5.4,) if outer else ())+(G+6 if zc(y) > 9.4 else G+5.4,)]
BLUE = 41; MATS[BLUE] = mk('NightLamp', None, (0, 0, 0), 1, 0, (.12, .32, 1), 3.)
for k in (1, -1):
    a, b, c = TINT[k]; side(k, xi, False); side(k, xo, True)
    for y0, y1 in zip(YS, YS[1:]):
        for i in range(4):
            q = [(k*lerp(xi(y), xo(y), j/4), y) for y, j in ((y0, i), (y0, i+1), (y1, i+1), (y1, i))]
            m = [tuple((V(e)+V(g))/2) for e, g in ((q[0], q[3]), (q[1], q[2]))]
            for p in ([q[0], q[1], m[1], m[0]], [m[0], m[1], q[2], q[3]]): fc(sh, [(*e, F) for e in p], UP, FLOOR, shade((.50, .52, .52) if k > 0 else (.36, .37, .42), R.uniform(.9, 1.06)))
            fc(sh, [(*e, zc(e[1])) for e in q], -UP, HULL if R.random() < .6 else MECH, shade(STEEL, R.uniform(.4, .6)*(1 if k > 0 else .7)))
        fc(col, [(k*xi(y0), y0, F), (k*xo(y0), y0, F), (k*xo(y1), y1, F), (k*xi(y1), y1, F)], UP, HULL, OFF)
    for y in YS[1:-1]: w = xo(y)-xi(y); box(sh, (k*(xi(y)+xo(y))/2, y, zc(y)-.35), (w, .6, .5), HULL, GREY); box(sh, (k*(xi(y)+xo(y))/2, y, zc(y)-.65), (w, .9, .1), HULL, c if k > 0 else GREY)
    for (y0, y1) in zip(YS, YS[1:]):
        for j in (.3, .7): y = (y0+y1)/2; box(sh, (k*lerp(xi(y), xo(y), j), y, zc(y)-.42), (.9, 4.6, .3), HULL, DARK, .06); (k > 0 or j > .5) and box(sh, (k*lerp(xi(y), xo(y), j), y, zc(y)-.6), (.6, 4.2, .08), BAY if k > 0 else BLUE)
    for y, n in ((Y0, NORTH), (Y1, SOUTH)):                                                  # end walls
        x0, x1 = xi(y), xo(y); us = [x0]+([WX-.96, WX+.96] if n.y > 0 else [])+[x1]; zs = [F, F+1.15, F+4, G, 2.6, G+4, G+4.35, zc(y)]
        for u0, u1 in zip(us, us[1:]):
            for z0, z1 in zip(zs, zs[1:]):
                if u0 > WX-1 and u1 < WX+1 and z0 == G: continue
                p = [(k*u0, y, z0), (k*u1, y, z0), (k*u1, y, z1), (k*u0, y, z1)]; fc(sh, p, n, HULL if z0 != G+4 else PAINT, (shade(c, .5) if z0 == F else a if z0 < F+4 else c if z0 == G+4 else b), False); fc(col, p, n)
    x = k*WX; fc(sh, [(x-.96, Y0-.3, G), (x+.96, Y0-.3, G), (x+.96, Y0+.02, G), (x-.96, Y0+.02, G)], UP, FLOOR, STEEL); fc(col, [(x-1.3, Y0-.4, G), (x+1.3, Y0-.4, G), (x+1.3, Y0+.1, G), (x-1.3, Y0+.1, G)], UP); fc(sh, [(x-.96, Y0-.3, 2.6), (x+.96, Y0-.3, 2.6), (x+.96, Y0, 2.6), (x-.96, Y0, 2.6)], -UP, HULL, GREY)
    for e in (-1, 1): fc(sh, [(x+e*.96, Y0-.3, 0), (x+e*.96, Y0, 0), (x+e*.96, Y0, 2.6), (x+e*.96, Y0-.3, 2.6)], (-e, 0, 0), PAINT, c); box(sh, (x+e*1.13, Y0+.16, 1.45), (.34, .32, 2.9), PAINT, OCH)
    box(sh, (x, Y0+.16, 2.75), (1.92, .32, .3), PAINT, OCH); sign(sh, (x, Y0+.3, 3.45), NORTH, 4.4, .8, [('WAY OUT  DECK 23', .26, .12), ('MIND THE SHIP' if k > 0 else 'EYES NEED A MINUTE', .14, -.22, YEL)], NAVY, WHT, .2); box(sh, (x, Y0+.35, 3.98), (1.4, .12, .12), GREEN)
    # gallery on deck 23: across the aft end, along the inner wall and out to a platform in the middle
    def slab(p):
        n = len(p); fc(sh, [(*q, G) for q in p], UP, FLOOR, STEEL); fc(col, [(*q, G) for q in p], UP); fc(sh, [(*q, G-.28) for q in p], -UP, MECH, GUN); fc(col, [(*q, G-.28) for q in p], -UP); m = sum((V((*q, 0)) for q in p), V())/n
        for q, r in zip(p, p[1:]+p[:1]): e = [(*q, G-.28), (*r, G-.28), (*r, G), (*q, G)]; o = (V((*q, 0))+V((*r, 0)))/2-m; o = V((o.x, 0, 0)) if abs(q[0]-r[0]) < abs(q[1]-r[1]) else V((0, o.y, 0)); fc(sh, e, o, PAINT, c); fc(col, e, o)
    slab([(k*xi(Y0), Y0), (k*xo(Y0), Y0), (k*xo(YG), YG), (k*xi(YG), YG)]); slab([(k*xi(YG), YG), (k*(xi(YG)+CW), YG), (k*(xi(YE)+CW), YE), (k*xi(YE), YE)]); slab([(k*(xi(PA)+CW), PA), (k*PX, PA), (k*PX, PB), (k*(xi(PB)+CW), PB)])
    ed = lambda y: (k*(xi(y)+CW-.05), y, G); rl = lambda p, q: rail(sh, p, q)
    rl(ed(YG-.05), (k*SX0, YG-.05, G)); rl((k*SX1, YG-.05, G), (k*(xo(YG)-.1), YG-.05, G)); rl(ed(YG), ed(PA)); rl(ed(PB), ed(YE-.05)); rl(ed(YE-.05), (k*(xi(YE)+.1), YE-.05, G)); rl(ed(PA), (k*(PX-.05), PA+.05, G)); rl((k*(PX-.05), PA+.05, G), (k*(PX-.05), PB-.05, G)); rl((k*(PX-.05), PB-.05, G), ed(PB))
    flight(sh, *sorted((k*SX0, k*SX1)), YG, YG+12.8, G, F); [solid(sh, (k*PX-k*.4-.15, y-.15, F), (k*PX-k*.4+.15, y+.15, G-.28), HULL, GREY) for y in (PA+.4, PB-.4)]; [solid(sh, (k*(xi(y)+CW-.3)-.12, y-.12, F), (k*(xi(y)+CW-.3)+.12, y+.12, G-.28), HULL, GREY) for y in YS[2:7]]; [solid(sh, (k*x_-.15, YG-.45, F), (k*x_+.15, YG-.15, G-.28), HULL, GREY) for x_ in (24, 31, 36.6)]
    for y in YS[1:7]: box(sh, (k*(xi(y+3)+1.4), y+3, G-.34), (.3, 3, .08), WHITE if k > 0 else BLUE)
    for x_ in (21, 28, 35, 41): box(sh, (k*x_, 398.4, G-.34), (3.2, .3, .08), WHITE)
    for q in (.25, .75): paint(*sorted((k*(lerp(xi(YG), xo(YG), q)-.07), k*(lerp(xi(YG), xo(YG), q)+.07))[:1]), Y0+1.5, sorted((k*(lerp(xi(YG), xo(YG), q)-.07), k*(lerp(xi(YG), xo(YG), q)+.07)))[1], YG-1, c)
def leds(s, x, y0, y1, z0, z1, n, m):
    """little lamps on a face looking along +-x"""
    for _ in range(m): y, z = R.uniform(y0, y1-.05), R.uniform(z0, z1); fc(s, [(x, y, z), (x, y+.05, z), (x, y+.05, z+.03), (x, y, z+.03)], n, R.choice((GREEN, GREEN, EMBER, BLUE, WHITE)), OFF)
def stool(x, y, z=F): cyl(pr, (x, y, z), (x, y, z+.05), .26, None, 16, MECH, GUN); cyl(pr, (x, y, z), (x, y, z+.5), .04, None, 8, MECH, STEEL); cyl(pr, (x, y, z+.5), (x, y, z+.6), .23, None, 18, CLOTH, DRED); cyl(col, (x, y, z), (x, y, z+.6), .25, None, 6)
def desk(x, y, names, c, w=2.6):
    """console, the watch keeper stands on its aft side"""
    solid(pr, (x-w/2, y, F), (x+w/2, y+.8, F+.95), HULL, c, .05); box(pr, (x, y+.35, F+.98), (w+.1, 1.0, .06), PAINT, BLK, .02); W = w/len(names)
    for i, n in enumerate(names): u = x-w/2+W*(i+.5); display(pr, n, (u, y+.45, F+1.42), (1, 0, 0), UP, min(W-.12, 1.1), .56, 6, .03); keys(pr, (u, y+.1, F+1.02), (1, 0, 0), (0, 1, 0), min(W-.3, .8), .22, 12, 3, .35)
    stool(x, y-.55)

# ================================================================== STARBOARD: THE LISTENING BAY
CX, CZ = 25.3, 1.5; hr = lambda y: .20+4.35*((y-417.3)/52.6)**2.3                            # the horn
HY = [417.3+52.6*(i/30) for i in range(31)]; fighter.lathe(pr, [(hr(y), y) for y in HY], 40, HORN, OFF, (CX, CZ)); [fighter.ring(pr, y, hr(y)-.02, .22, .12, 40, PAINT, DRED, (CX, CZ)) for y in (424, 432, 440, 448, 456, 463)]
fighter.lathe(pr, [(4.45, 469.75), (4.75, 469.75)], 40, PAINT, DRED, (CX, CZ), False); fighter.lathe(pr, [(4.75, 469.75), (4.75, 470)], 40, PAINT, DRED, (CX, CZ))
def cradle(cx, y, r, cz, c):
    for e in (-1, 1): solid(pr, (cx+e*r*.62-.2, y-.3, F), (cx+e*r*.62+.2, y+.3, cz-r*.78), HULL, c, .04)
    solid(pr, (cx-r*.62-.6, y-.6, F), (cx+r*.62+.6, y+.6, F+.35), HULL, DARK, .05); N = 14
    for j in range(N):
        a0, a1 = [math.pi*(1.16+.68*i/N) for i in (j, j+1)]; p = lambda q, a, d: V((cx+q*math.cos(a), y+d, cz+q*math.sin(a))); m = (a0+a1)/2; o = V((math.cos(m), 0, math.sin(m)))
        fc(pr, [p(r+.3, a0, -.3), p(r+.3, a1, -.3), p(r+.3, a1, .3), p(r+.3, a0, .3)], o, HULL, c); [fc(pr, [p(r-.02, a0, d), p(r-.02, a1, d), p(r+.3, a1, d), p(r+.3, a0, d)], (0, d, 0), HULL, c) for d in (-.3, .3)]
for y in (428, 440, 452, 464): cradle(CX, y, max(hr(y), .5), CZ, SEA)
cyl(pr, (CX, 417.35, CZ), (CX, 416.3, CZ), .2, .16, 14, MECH, BRASS); cyl(pr, (CX, 416.3, CZ-.02), (CX, 416.3, CZ+.24), .2, None, 16, MECH, BRASS)      # throat, a pair of ear pads and the chair
for e in (-1, 1): cyl(pr, (CX, 416.3, CZ), (CX+e*.42, 415.8, CZ), .06, None, 10, MECH, BRASS); cyl(pr, (CX+e*.42, 415.8, CZ), (CX+e*.42, 415.2, CZ-.12), .06, None, 10, MECH, BRASS); cyl(pr, (CX+e*.44, 415.15, CZ-.14), (CX+e*.24, 415.15, CZ-.14), .2, .15, 18, CLOTH, DRED)
solid(pr, (CX-.4, 414.75, G), (CX+.4, 415.55, G+.5), CLOTH, SEA, .08); box(pr, (CX, 414.72, G+.95), (.8, .2, 1.2), CLOTH, SEA, .08); [box(pr, (CX+e*.45, 415.15, G+.6), (.14, .8, .3), CLOTH, shade(SEA, .7), .04) for e in (-1, 1)]
sign(pr, (CX+2.1, 416.9, G+1.7), SOUTH, 1.7, 1.0, [('BIG EAR', .26, .2), ('SIT.  HUSH.  LISTEN', .12, -.1, YEL), ('DO NOT SNEEZE INTO IT', .1, -.32, YEL)], DRED, WHT, .06); [cyl(pr, (CX+2.1+e*.7, 416.9, G), (CX+2.1+e*.7, 416.9, G+1.3), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]
solid(pr, (22.2, 413.2, G), (22.8, 413.8, G+1.0), HULL, YEL, .05); cyl(pr, (22.5, 413.5, G+1), (22.5, 413.5, G+1.06), .24, None, 22, PAINT, BLK); cabin.blob(pr, (22.5, 413.5, G+1.08), (.19, .19, .12), PAINT, DRED, 1., 20); sign(pr, (22.5, 413.17, G+.62), SOUTH, .56, .5, [('PING', .15, .06), ('NOT A TOY', .06, -.14, YEL)], NAVY, WHT, .02)
# gravity pendulum, from the ceiling to just above the floor
PX_, PY = 24.6, 406.; L = zc(PY)-.7-(F+.9); pd = proto('Pendulum'); cyl(pd, (0, 0, 0), (0, 0, -L+.6), .025, None, 6, MECH, STEEL, False); cabin.blob(pd, (0, 0, -L+.35), (.42, .42, .42), MECH, BRASS, 1., 22); cyl(pd, (0, 0, -L-.06), (0, 0, -L-.32), .06, .005, 8, MECH, STEEL); move('Swing_Z_7_9_Pendulum', pd, (PX_, PY, zc(PY)-.7)); box(pr, (PX_, PY, zc(PY)-.55), (.6, 7.6, .3), HULL, GUN)
ring(pr, (PX_, PY, F), 2.5, 2.8, 0, .3, 36, HULL, BRASS); cyl(pr, (PX_, PY, F), (PX_, PY, F+.03), 2.5, None, 36, PAINT, NAVY); [cyl(pr, (PX_+2.25*math.cos(a), PY+2.25*math.sin(a), F+.03), (PX_+2.25*math.cos(a), PY+2.25*math.sin(a), F+.35), .05, .03, 8, PAINT, (CREAM, DRED)[i % 2]) for i, a in enumerate([2*math.pi*j/36 for j in range(36)])]; cyl(col, (PX_, PY, F), (PX_, PY, F+1), 2.75, None, 16)
sign(pr, (PX_, PY+3.0, F+.75), NORTH, 2.6, .7, [('GRAVITY', .26, .1), ('STILL ON', .16, -.2, GREEN and YEL)], NAVY, WHT, .06); box(pr, (PX_, PY+2.98, F+.2), (.1, .06, .4), PAINT, STEEL)
# the radar, turning in its cage
DX, DY = 34., 424.5; cyl(pr, (DX, DY, F), (DX, DY, F+.5), 1.5, None, 28, HULL, DARK); cyl(pr, (DX, DY, F+.5), (DX, DY, F+3.4), .55, .4, 20, HULL, PALE); cyl(col, (DX, DY, F), (DX, DY, F+3), 1.5, None, 10); d = proto('Radar'); cyl(d, (0, 0, 0), (0, 0, .5), .6, None, 20, HULL, ORANGE); box(d, (0, -.55, 1.5), (.5, .5, 2.4), HULL, PALE, .05); d.mat(M.Translation((0, .1, 2.2)) @ M.Rotation(-.25, 4, 'X')); q = [(2.9*i/8, .95*(i/8)**2) for i in range(9)]
fighter.lathe(d, q[::-1], 36, PAINT, lambda j, i: PALE if (i//3+j) % 2 else WHT); fighter.lathe(d, [(r, y-.07) for r, y in q], 36, HULL, shade(PALE, .7)); fighter.lathe(d, [(2.9, .88), (2.95, .95)], 36, PAINT, ORANGE); fighter.lathe(d, [(2.95, .95), (2.9, .95)], 36, PAINT, ORANGE); [cyl(d, (2.1*math.cos(a), .45, 2.1*math.sin(a)), (0, 2.3, 0), .035, None, 6, PAINT, STEEL) for a in (.5, 2.6, 4.7)]; cyl(d, (0, 2.1, 0), (0, 2.5, 0), .2, .12, 12, PAINT, DRED); d.mat(M()); move('Spin_Y_6_Radar', d, (DX, DY, F+3.4))
RR = 3.5; Q = [(DX+RR*math.cos(math.pi*j/4+.39), DY+RR*math.sin(math.pi*j/4+.39), F) for j in range(8)]; [rail(pr, a, b) for a, b in zip(Q, Q[1:]+Q[:1])]; sign(pr, (DX-3.32, DY, F+.85), WEST, 2.0, .5, [('RADAR.  IT SEES YOU TOO', .12, 0)], DRED, WHT, .04)
for x, n in ((29.6, ('radar', 'comms')), (33.4, ('spectrum', 'scope'))): desk(x, 405., n, SEA)
sign(pr, (31.5, 408.4, F+3.0), SOUTH, 6.4, 3.0, [('TODAY WE HEARD', .4, 1.08, YEL), ("BRENDA'S RADIO     214", .32, .5), ('OUR OWN ECHO        97', .32, .02), ('SPACE                2', .32, -.46), ('ALIENS  0  (THEY ARE SHY)', .32, -.96, ORANGE)], BLK, WHT, .12); [solid(pr, (31.5+e*2.9-.08, 408.42, F), (31.5+e*2.9+.08, 408.58, F+1.6), PAINT, STEEL) for e in (-1, 1)]
with On(sh, 1, True, 436.2) as s: show(s, 'comms', (0, -.35, F+3.2), SOUTH, 3.0, 3.0); sign(s, (0, -.35, F+5.4), SOUTH, 5.4, .8, [('SOUNDS OF THE WEEK', .34, 0)], SEA, WHT, .1)
with On(sh, 1, True, 443.7) as s: sign(s, (0, -.35, F+3.4), SOUTH, 5.2, 3.4, [('SHHH', 1.6, .3), ('SPACE IS QUIET.  SO ARE WE', .26, -1.1, YEL)], DRED, WHT, .14)
with On(sh, 1, True, 420.9) as s: show(s, 'spectrum', (0, -.35, G+6.2), SOUTH, 3.2, 3.2)
with On(sh, 1, False, 428.7) as s: sign(s, (0, -.3, G+2.7), SOUTH, 5, 1.5, [('LISTENING BAY', .56, .22), ('PLEASE WHISPER ON THE STAIRS', .2, -.42, YEL)], SEA, WHT, .14)
for i in range(28):                                                                          # receivers under the gallery
    y = 403.6+1.38*i
    if min(abs(y+.6-q) for q in YS) < 1.0: continue
    x = xi(y)+.35; solid(rk, (x, y, F), (x+.95, y+1.24, F+2.7), HULL, shade((GUN, SEA, STEEL)[i % 3], .9), .03); X_ = x+.957
    for j in range(6): z = F+.2+.41*j; fc(rk, [(X_, y+.08, z), (X_, y+1.16, z), (X_, y+1.16, z+.35), (X_, y+.08, z+.35)], EAST, PAINT, shade(DARK, R.uniform(.6, 1.6))); leds(rk, X_+.004, y+.12, y+1.1, z+.06, z+.28, EAST, 9); j % 3 == 1 and [cyl(rk, (X_, y+.25+.25*e, z+.17), (X_+.05, y+.25+.25*e, z+.17), .06, None, 12, PAINT, PALE) for e in range(4)]
# tin can telephone from the aft gallery to the floor
A_, B_ = V((33, YG+.35, G+1.25)), V((29.6, 432.4, F+1.5)); u = (B_-A_).normalized(); [(cyl(pr, p-w*.45, p+w*.35, .32, None, 22, MECH, STEEL, True), cyl(pr, p-w*.2, p+w*.1, .33, None, 22, PAINT, DRED, False)) for p, w in ((A_, u), (B_, -u))]; cyl(pr, A_, B_, .012, None, 5, PAINT, CREAM, False); solid(pr, (29.45, 432.3, F), (29.75, 432.6, F+1.2), PAINT, STEEL); sign(pr, (29.6, 432.95, F+.8), NORTH, 1.6, .6, [('BACKUP SYSTEM', .15, .1), ('NEVER FAILED YET', .1, -.14, YEL)], NAVY, WHT, .04)
for i, (y, r) in enumerate(((446.5, 1.1), (450, .9), (453, .7), (455.6, .5), (457.6, .3))):      # spare ears by size
    x = xi(y)+1.9; cyl(pr, (x, y, F), (x, y, F+.1), r*.6, None, 18, HULL, DARK); cyl(pr, (x, y, F), (x, y, F+.6+r), .06, None, 8, PAINT, STEEL); pr.mat(M.Translation((x, y, F+1.0+r)) @ M.Rotation(-math.pi/2, 4, 'Z')); g = [(.08+(r-.08)*(j/9)**2, -r*.6+1.4*r*j/9) for j in range(10)]; fighter.lathe(pr, g, 26, HORN, OFF); fighter.lathe(pr, [(a-.02, b) for a, b in g][::-1], 26, PAINT, DRED); pr.mat(M()); cyl(col, (x, y, F), (x, y, F+2), max(.3, r*.7), None, 8)
sign(pr, (xi(452)+.95, 452, F+4.2), EAST, 5, .8, [('SPARE EARS, BY SIZE', .3, 0)], SEA, WHT, .08); [cyl(pr, (xi(452)+.9, 452+e*2, F+4.6), (xi(452)+.1, 452+e*2, F+5.2), .04, None, 6, PAINT, STEEL) for e in (-1, 1)]
with On(sh, 1, True, 451.1) as s: show(s, 'radar', (0, -.35, F+2.8), SOUTH, 2.4, 2.4)
for x, y, a in ((39.4, 397.4, 1.8),): put(x, y, F, a, lambda s, c: deep.truck(s, c, 0, 0, 0))

# ================================================================== PORT: THE OBSERVATORY
TX = -25.3; TP = [(.9, 417.3), (1.0, 417.6), (1.0, 421.4), (1.7, 421.8), (1.7, 434), (2.3, 434.5), (2.3, 452), (2.75, 452.5), (2.75, 469.98)]; fighter.lathe(pr, TP, 40, PAINT, lambda j, i: WHT if j in (3, 5, 7) or j == 1 else BRASS, (TX, CZ), False); fighter.lathe(pr, [(0, 417.3), (.9, 417.3)], 40, MECH, BRASS, (TX, CZ), False)
for y, r in ((419.5, 1.0), (424, 1.7), (428, 1.7), (432.5, 1.7), (438, 2.3), (443, 2.3), (449, 2.3), (456, 2.75), (461, 2.75), (466, 2.75)): fighter.ring(pr, y, r-.02, .3, .13, 40, PAINT, BRASS, (TX, CZ))
for y, r in ((430, 1.7), (446, 2.3), (458.6, 2.75)): cradle(TX, y, r, CZ, NIGHT)
cyl(pr, (TX, 417.35, CZ), (TX, 416.1, CZ), .24, .2, 20, MECH, BRASS); cyl(pr, (TX, 416.1, CZ), (TX, 415.75, CZ), .13, None, 18, PAINT, BLK); cyl(pr, (TX, 415.75, CZ), (TX, 415.68, CZ), .17, .2, 18, CLOTH, BLK); handwheel(pr, (TX+.24, 416.7, CZ), (1, 0, 0), .3); handwheel(pr, (TX-.24, 416.5, CZ), (-1, 0, 0), .22)
for e, t in ((1, 'S'), (-1, 'P')): text(pr, 'PERIHELION  75 M  F/14', .55, (TX+e*2.32, 443+0, CZ), (0, e, 0), UP, PAINT, NAVY, 2)
solid(pr, (TX+1.0, 415.7, G), (TX+1.5, 416.2, G+1.15), HULL, DRED, .04); sign(pr, (TX+1.25, 415.67, G+.75), SOUTH, .46, .6, [('1 CREDIT', .08, .16), ('2 MINUTES', .08, .02), ('NO REFUNDS', .05, -.12, YEL), ('FOR CLOUDS', .05, -.2, YEL)], NAVY, WHT, .02); box(pr, (TX+1.25, 415.8, G+1.17), (.14, .03, .02), PAINT, BRASS); stool(TX, 415.0, G)
sign(pr, (TX-1.9, 416.9, G+1.7), SOUTH, 1.8, 1.0, [('THE BIG LOOK', .22, .22), ('POINT AWAY FROM SUN', .11, -.06, YEL), ('ASK BEN WHY', .11, -.28, YEL)], NAVY, WHT, .06); [cyl(pr, (TX-1.9+e*.7, 416.9, G), (TX-1.9+e*.7, 416.9, G+1.3), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]
# the orrery
OX, OY = -27., 406.4; ring(pr, (OX, OY, F), 4.1, 4.4, 0, .35, 44, HULL, BRASS); cyl(pr, (OX, OY, F), (OX, OY, F+.04), 4.1, None, 44, PAINT, NAVY); cyl(pr, (OX, OY, F), (OX, OY, F+2.2), .28, .12, 18, MECH, BRASS); cabin.blob(pr, (OX, OY, F+2.7), (.62, .62, .62), EMBER, OFF, 1., 26); cyl(col, (OX, OY, F), (OX, OY, F+2.5), 4.3, None, 18); SOCK.append(('Light_Room_Sun', V((OX, OY, F+3.7))))
for r in (1.3, 1.95, 2.7, 3.55): fighter_ring = [V((OX+r*math.cos(2*math.pi*j/48), OY+r*math.sin(2*math.pi*j/48), F+.05)) for j in range(48)]; [fc(pr, [a, b, b.lerp(V((OX, OY, F+.05)), .03/r), a.lerp(V((OX, OY, F+.05)), .03/r)], UP, PAINT, BRASS) for a, b in zip(fighter_ring, fighter_ring[1:]+fighter_ring[:1])]
for i, (r, rate, sz, c, z) in enumerate(((1.3, 9, .14, (.6, .5, .42), 1.2), (1.95, 6, .22, (.80, .55, .25), 1.45), (2.7, -4, .26, (.12, .36, .62), 1.7), (3.55, 2, .46, (.72, .48, .30), 1.95))):
    s = proto(f'Planet{i+1}'); s.mat(M.Rotation(1.1+2.3*i, 4, 'Z')); cyl(s, (0, 0, z-.06), (0, 0, z+.06), .3, None, 18, MECH, BRASS); cyl(s, (0, 0, z), (r, 0, z), .03, None, 8, MECH, BRASS); cyl(s, (r, 0, z), (r, 0, 2.7-sz), .025, None, 8, MECH, BRASS); cabin.blob(s, (r, 0, 2.7), (sz, sz, sz), PAINT, c, 1., 20)
    if i == 3: lathe(s, (r, 0, 2.7), [(.62, 0), (.95, .02)], 30, PAINT, CREAM, False); lathe(s, (r, 0, 2.7), [(.95, .02), (.62, 0)], 30, PAINT, CREAM, False)
    if i == 2: cabin.blob(s, (r+.45, 0, 2.8), (.08, .08, .08), PAINT, PALE, 1., 12)
    s.mat(M()); move(f'Spin_Y_{rate}_Planet{i+1}', s, (OX, OY, F))
sign(pr, (OX, OY+4.65, F+.8), NORTH, 3.2, .8, [('YOU ARE NOT HERE', .24, .12), ('WE LEFT AGES AGO', .15, -.22, YEL)], DRED, WHT, .06); box(pr, (OX, OY+4.63, F+.2), (.1, .06, .4), PAINT, STEEL)
# star globe
GX_, GY_ = -34., 422.; ring(pr, (GX_, GY_, F+1.9), 1.95, 2.25, 0, .16, 40, PAINT, WOOD, .04); [cyl(pr, (GX_+2.1*math.cos(a), GY_+2.1*math.sin(a), F), (GX_+2.1*math.cos(a), GY_+2.1*math.sin(a), F+1.9), .09, .06, 10, PAINT, WOOD) for a in (.8, 2.4, 3.9, 5.5)]; cyl(pr, (GX_, GY_, F), (GX_, GY_, F+.3), .5, None, 16, HULL, BRASS); cyl(col, (GX_, GY_, F), (GX_, GY_, F+3.5), 2.2, None, 12)
s = proto('StarGlobe'); cabin.blob(s, (0, 0, 0), (1.8, 1.8, 1.8), PAINT, (.03, .05, .14), 1., 40); st = []
for i in range(150): e = V((R.gauss(0, 1), R.gauss(0, 1), R.gauss(0, 1))).normalized(); st.append(e); a = e.orthogonal().normalized(); b = e.cross(a); q = R.uniform(.012, .04); o = e*1.812; s.face([o+a*q, o+b*q, o-a*q, o-b*q], WHITE if i % 4 else BLUE, OFF)
for i in range(0, 60, 4):
    e = st[i]; near = sorted(st, key=lambda w: -w.dot(e))[1:4]
    for f, g in zip([e]+near, near): cyl(s, f*1.81, g*1.81, .008, None, 4, PAINT, BRASS, False)
cyl(s, (0, 0, 1.75), (0, 0, 2.0), .05, None, 8, MECH, BRASS); move('Spin_Y_1_StarGlobe', s, (GX_, GY_, F+2.05)); sign(pr, (GX_+2.3, GY_, F+.9), EAST, 2.4, .6, [('ALL KNOWN STARS', .17, .08), ('AND ONE BISCUIT CRUMB', .1, -.15, YEL)], NAVY, WHT, .04)
# grinding a new mirror
MX_, MY_ = -32., 433.5; cyl(pr, (MX_, MY_, F), (MX_, MY_, F+.8), 1.5, 1.2, 28, HULL, NIGHT); cyl(col, (MX_, MY_, F), (MX_, MY_, F+1.2), 2.3, None, 12); s = proto('MirrorBlank'); cyl(s, (0, 0, 0), (0, 0, .28), 2.2, None, 48, PAINT, (.35, .55, .60)); lathe(s, (0, 0, 0), [(2.12, .29), (1.4, .285), (0, .281)], 48, MIR, OFF); text(s, 'NOT A TABLE', .14, (0, -2.215, .06), (1, 0, 0), UP, PAINT, WHT, 2); move('Spin_Y_5_MirrorBlank', s, (MX_, MY_, F+.8))
solid(pr, (MX_-3.0, MY_-.3, F), (MX_-2.4, MY_+.3, F+2.1), HULL, YEL, .05); cyl(pr, (MX_-2.7, MY_, F+1.9), (MX_-.8, MY_+.3, F+1.9), .12, None, 12, HULL, ORANGE); cyl(pr, (MX_-.8, MY_+.3, F+2.0), (MX_-.8, MY_+.3, F+1.2), .09, None, 10, MECH, STEEL); cyl(pr, (MX_-.8, MY_+.3, F+1.22), (MX_-.8, MY_+.3, F+1.1), .42, None, 24, CLOTH, DRED); sign(pr, (MX_, MY_-2.75, F+.7), SOUTH, 3.0, .8, [('NEW MIRROR', .24, .12), ('7 YEARS BAD LUCK PER CHIP', .13, -.2, YEL)], DRED, WHT, .06); box(pr, (MX_, MY_-2.73, F+.15), (.1, .06, .3), PAINT, STEEL)
with On(pr, -1, True, 443.7) as s:                                                           # the lens cap
    cyl(s, (0, -.95, F+2.97), (0, -1.5, F+2.97), 2.95, None, 52, PAINT, BLK); cyl(s, (0, -1.49, F+2.97), (0, -1.55, F+2.97), 2.5, None, 52, PAINT, shade(DARK, 1.5)); text(s, 'LENS CAP', .8, (0, -1.565, F+3.0), (1, 0, 0), UP, PAINT, WHT, 2); sign(s, (0, -2.0, F+.45), SOUTH, 4.2, .8, [('TAKE THIS OFF FIRST', .26, .12), ('IT WAS ON UNTIL MARCH', .17, -.2, YEL)], DRED, WHT, .06)
box(col, (-(xo(443.7)-1.2), 443.7, F+3), (1.8, 5.6, 6))
with On(sh, -1, True, 413.5) as s: show(s, 'atlas', (0, -.35, G+5.9), SOUTH, 5.6, 2.8)
with On(sh, -1, True, 428.7) as s: show(s, 'seen', (-1.5, -.35, F+3), SOUTH, 2.6, 2.6); show(s, 'planet', (1.5, -.35, F+3), SOUTH, 2.6, 2.6); sign(s, (0, -.35, F+5.1), SOUTH, 5.6, .8, [('THINGS WE HAVE SEEN', .34, 0)], NAVY, WHT, .1)
with On(sh, -1, True, 451.1) as s: sign(s, (0, -.35, F+3.2), SOUTH, 5, 3, [('PLANET OR DUST?', .46, .95, YEL), ('DUST   1204', .5, .2), ('PLANET   11', .5, -.5), ('MOTH      1', .4, -1.1, ORANGE)], BLK, WHT, .12)
with On(sh, -1, False, 428.7) as s: sign(s, (0, -.3, G+2.7), SOUTH, 5, 1.5, [('OBSERVATORY', .6, .22), ('LIGHTS LOW.  EXPECTATIONS HIGH', .2, -.42, YEL)], NAVY, WHT, .14)
for i in range(28):                                                                          # drawers of star plates under the gallery
    y = 403.6+1.38*i
    if min(abs(y+.6-q) for q in YS) < 1.0: continue
    x = -xi(y)-.35; solid(rk, (x-.95, y, F), (x, y+1.24, F+2.7), PAINT, shade(WOOD, R.uniform(.6, .8)), .03); X_ = x-.957
    for j in range(9): z = F+.12+.285*j; o = .25 if R.random() < .03 else .0; box(rk, (X_-o/2, y+.62, z+.13), (.03+o, 1.14, .25), PAINT, shade(WOOD, R.uniform(.9, 1.3))); box(rk, (X_-o-.03, y+.62, z+.13), (.03, .2, .04), MECH, BRASS); fc(rk, [(X_-o-.018, y+.12, z+.08), (X_-o-.018, y+.36, z+.08), (X_-o-.018, y+.36, z+.19), (X_-o-.018, y+.12, z+.19)], WEST, PAINT, WHT)
sign(rk, (-xi(420)-1.6, 420.5, F+3.15), WEST, 5.4, .7, [('PHOTOGRAPHS OF THE DARK, A TO Z', .24, 0)], NAVY, WHT, .06)
for i, (y, r) in enumerate(((449, 1.5), (453.5, 1.2), (457, .95), (460, .7))):               # lenses in their stands
    x = -(xi(y)+1.5); cyl(pr, (x-.12, y, F+.5+r), (x+.12, y, F+.5+r), r, None, 36, GLASS, OFF); N = 28; p = lambda q, d, j: V((x+d, y+q*math.cos(2*math.pi*j/N), F+.5+r+q*math.sin(2*math.pi*j/N)))
    for j in range(N): o = p(1, 0, j+.5)-p(0, 0, 0); fc(pr, [p(r+.1, -.16, j), p(r+.1, -.16, j+1), p(r+.1, .16, j+1), p(r+.1, .16, j)], o, PAINT, BRASS); [fc(pr, [p(r-.03, d, j), p(r-.03, d, j+1), p(r+.1, d, j+1), p(r+.1, d, j)], (d, 0, 0), PAINT, BRASS) for d in (-.16, .16)]
    solid(pr, (x-.5, y-r*.8, F), (x+.5, y+r*.8, F+.45), PAINT, WOOD, .03); box(col, (x, y, F+1), (.5, 2*r, 2*r))
sign(pr, (-(xi(454)+2.3), 451.3, F+.8), WEST, 1.6, .6, [('LENSES', .2, .1), ('FINGERS OFF, NORA', .1, -.14, YEL)], DRED, WHT, .04); box(pr, (-(xi(454)+2.28), 451.3, F+.25), (.06, .1, .5), PAINT, STEEL)
desk(-34.4, 404.6, ('nav', 'log'), NIGHT, 3.0); put(-33.2, 405.05, F+1.01, 0, lambda s, c: cabin.mug(s, 0, 0, 0, YEL)); put(-41., 408., F, -2.2, lambda s, c: mach.deckchair(s, 0, 0, 0)); quad(pr, -42.6, 404, -39.6, 410, F+.015, CLOTH, DRED); put(-41.6, 405.4, F, .4, lambda s, c: cabin.cat(s, 0, 0, 0))
sign(pr, (-41.1, 403.4, F+1.4), NORTH, 2.4, .8, [('NIGHT SHIFT', .24, .12), ('IT IS ALWAYS NIGHT', .14, -.2, YEL)], NAVY, WHT, .06); [cyl(pr, (-41.1+e, 403.38, F), (-41.1+e, 403.38, F+1.1), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]
# a refuge near each nose: the stairs are more than 100 m away. And a pressure door in each passage, on the line of the hull plate
RX0, RX1, RY0, RY1, RZ = 28.9, 31.2, 455.6, 461.8, F+2.5; DY0, DY1 = 456.3, 457.4; PDY = 392.
for k in (1, -1):
    def rb(x0, x1, y0, y1, z0, z1, m=HULL, c=ORANGE, hard=True, s=sh): q = ((k*(x0+x1)/2, (y0+y1)/2, (z0+z1)/2), (x1-x0, y1-y0, z1-z0)); box(s, *q, m, c); hard and box(col, *q)
    IN = WEST if k > 0 else EAST; T = .14
    rb(RX0, RX0+T, RY0, DY0, F, RZ); rb(RX0, RX0+T, DY1, RY1, F, RZ); rb(RX0, RX0+T, DY0, DY1, F+2.1, RZ); rb(RX1-T, RX1, RY0, RY1, F, RZ); rb(RX0+T, RX1-T, RY0, RY0+T, F, RZ); rb(RX0+T, RX1-T, RY1-T, RY1, F, RZ); rb(RX0-.05, RX1+.05, RY0-.05, RY1+.05, RZ, RZ+.18, PAINT, WHT)
    rb(RX0-.02, RX1, RY0, RY1, F, F+.03, FLOOR, STEEL, False); rb(RX0-.14, RX0-.03, DY1+.06, DY1+1.26, F+.05, F+2.12, PAINT, WHT); rb(RX0-.2, RX0-.02, DY0-.1, DY1+1.4, F+2.14, F+2.26, MECH, GUN, False); rb(RX0-.18, RX0-.14, DY1+.5, DY1+.8, F+1.05, F+1.13, PAINT, DRED, False)
    sign(sh, (k*(RX0-.05), 460.35, F+1.55), IN, 2.5, 1.2, [('REFUGE', .42, .28), ('8 PEOPLE, 24 HOURS', .16, -.1, YEL), ('SNACKS: ONE.  DISCUSS', .13, -.36, YEL)], DRED, WHT, .06); box(sh, (k*(RX0-.06), (DY0+DY1)/2, F+2.38), (.12, .7, .12), GREEN)
    rb(RX1-.62, RX1-T, 456.2, 461.4, F+.38, F+.48, CLOTH, SEA); rb(RX1-.56, RX1-T, 456.3, 461.3, F, F+.38, PAINT, PALE); [box(sh, (k*(RX1-T-.04), 456.55+.63*i, F+.95), (.08, .5, .6), CLOTH, SEA, .03) for i in range(8)]
    [cyl(pr, (k*(RX0+.42+.32*i), RY1-.36, F+.03), (k*(RX0+.42+.32*i), RY1-.36, F+1.45), .13, None, 14, PAINT, (BLUE_T, WHT)[i % 2]) for i in range(3)]; box(sh, (k*30.0, 458.7, RZ-.03), (.3, 3.2, .06), WHITE); sign(pr, (k*(RX0+T+.02), 459.4, F+1.6), -IN, 2.2, .7, [('SIT DOWN.  SHUT DOOR', .15, .12), ('HELP KNOWS WHERE YOU ARE', .11, -.14, YEL)], NAVY, WHT, .03)
    x = k*WX                                                                                 # the pressure door: a leaf that drops by its own weight, held up by two hooks
    for e in (-1, 1): q = ((x+e*1.24, PDY, 1.45), (.56, .5, 2.9)); box(sh, *q, PAINT, OCH); box(col, *q); [box(sh, (x+e*.965, PDY+g_, 1.2), (.03, .05, 2.4), MECH, DARK) for g_ in (-.13, .13)]; box(sh, (x+e*1.12, PDY-.27, 1.35), (.2, .06, .3), PAINT, DRED); box(sh, (x+e*1.12, PDY-.31, 1.35), (.06, .04, .16), PAINT, YEL)
    q = ((x, PDY, 2.66), (1.94, .5, .48)); box(sh, *q, PAINT, OCH); box(col, *q); box(sh, (x, PDY, 2.36), (1.9, .18, .14), MECH, STEEL)
    for i in range(8): box(sh, (x-.83+.237*i, PDY, 2.36), (.118, .19, .145), PAINT, YEL)
    fc(sh, [(x-.96, PDY-.1, .012), (x+.96, PDY-.1, .012), (x+.96, PDY+.1, .012), (x-.96, PDY+.1, .012)], UP, PAINT, YEL)
    [sign(sh, (x+e*1.12, PDY+n_.y*.26, 1.76), n_, .28, .32, [('PRESSURE', .042, .1), ('DOOR', .042, .04), ('DROPS BY ITSELF', .026, -.04, YEL), ('NO NAPPING', .026, -.09, YEL)], DRED, WHT, .02) for n_ in (SOUTH, NORTH) for e in (-1, 1)]
for k in (1, -1):                                                                            # the nose
    a, b, c = TINT[k]; sign(sh, (k*24.8, Y1-.12, F+1.9), SOUTH, 5.5, 1.3, [('END OF SHIP', .5, .2), ('NEXT STOP: EVERYTHING', .22, -.36, YEL)], DRED, WHT, .1)
    put(k*31.5, 397.2, G, 0, lambda s, c_: cabin.plant(s, 0, 0, 0, 1.4, R)); solid(pr, (k*21-1.2, Y0+.15, G), (k*21+1.2, Y0+.8, G+.45), CLOTH, a, .06); box(pr, (k*21, Y0+.24, G+.8), (2.4, .2, .7), CLOTH, a, .06)
    show(sh, 'ship', (k*37.5, Y0+.2, G+2.2), NORTH, 4.4, 2.2)
SOCK += [(f'Light_{"Work" if i < 4 else "Store"}_{i}', V((x, y, z))) for i, (x, y, z) in enumerate(((30, 406, 7.5), (30, 420, 7.5), (28, 434, 7.), (26, 449, 6.4), (35, 412, -3), (31, 430, -3), (28, 447, -3.6)))]+[(f'Light_Night_{i}', V((x, y, z))) for i, (x, y, z) in enumerate(((-32, 404, 6.5), (-33, 424, 6.5), (-31, 441, 6.), (-33.5, 428, -3)))]+[('Light_Room_NightDesk', V((-36, 402.8, F+3.2))), ('Light_Room_Eye', V((TX+1.6, 413, G+3))), ('Light_Room_Plates', V((-22, 420, F+3.6))), ('Light_Room_Lenses', V((-23.6, 455, F+3.5))), ('Light_Room_Cap', V((-29.5, 443.7, F+3.6))), ('Light_Room_Ears', V((22.6, 451, F+3.6)))]+[(f'Light_Room_Refuge{k}', V((k*30.0, 458.7, F+2.1))) for k in (1, -1)]+[(f'Light_Room_Way{k}', V((k*WX, 398, G+3))) for k in (1, -1)]+[(f'Light_Room_Under{k}', V((k*30, 398.4, G-1))) for k in (1, -1)]

import escape; escape.fit('sensor', [sh, rk, pr], SOCK)      # doors to the stairs, and the refuges

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
sh.fine = (24, 6); root = add('SensorBays', None); obs = [add(s.name, mesh(s), root) for s in (sh, rk, pr)]; cache = {}; made = {}
for n, s, m, p in ITEMS: cache.get(s.name) or cache.__setitem__(s.name, mesh(s)); assert n not in made, n; made[n] = add(n, cache[s.name], made[p] if p else root, m)
for n, p in SOCK: add('Socket_'+n, None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, list(made.values()), 7, 32, .36)
print('tris', sum(len(o.data.polygons) for o in vis if o.data), {k: len(v.polygons) for k, v in cache.items()}, [len(o.data.polygons) for o in obs], 'nodes', len(vis))
export(f'{OUT}/interior_sensors.glb', vis, export_tangents=True)
croot = add('SensorCollisionRoot', None); cs = [croot, add('SensorCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_sensors_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
json.dump(dict(name='sensor_bays', label='Sensor bays', file='interior_sensors.glb', collider='interior_sensors_collider.glb', min=[-xo(Y0), F, -Y1], max=[xo(Y0), H['z1'][0], -Y0], lights=[]), open(f'{OUT}/hall_sensors.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .06, .07, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 2600 if 'Store' in n else 1500 if 'Night' in n else 200; l.color = (.78, .9, 1) if 'Night' in n else (1, .92, .8); l.shadow_soft_size = .3; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 6; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    E = F+1.7; g = G+1.7; VW = {'ref': ((25.8, 454, E), (29.4, 459, F+1.3), 14), 'refin': ((29.6, 456.5, E), (30.4, 461, F+1.1), 11), 'refp': ((-26.6, 453.5, E), (-29.2, 458.5, F+1.3), 14), 'pd': ((26, 388.6, g), (26, 394, 1.6), 13), 'in': ((26, 396.5, g), (27, 440, 1), 13), 'chair': ((22.6, 412.3, g), (26, 418, 1.3), 14), 'horn': ((20.4, 443, g), (27, 466, 1), 14), 'pend': ((30.5, 410.6, E), (24, 405, F+2.6), 13), 'desk': ((31.5, 403.4, E), (31.5, 409, F+2.4), 13), 'radar': ((27.6, 419.6, E), (35, 426, F+4), 13), 'rack': ((20.6, 404, E), (19.5, 425, F+1.6), 14), 'floor': ((31, 440, E), (24, 466, F+5), 13), 'ears': ((25.8, 446, E), (20, 452.5, F+1.8), 14), 'back': ((24, 462, E), (32, 405, F+6), 13), 'pin': ((-26, 396.5, g), (-27, 440, 1), 13), 'eye': ((-23, 412.4, g), (-26, 418, 1.4), 14), 'orr': ((-33, 409.6, E), (-26.6, 406, F+2.4), 13), 'globe': ((-29.6, 418.4, E), (-35, 423, F+2.2), 14), 'mirr': ((-27.6, 429.4, E), (-33, 434.5, F+1.6), 14), 'cap': ((-26.4, 440, E), (-33.6, 444, F+2.8), 14), 'lens': ((-27, 446.5, E), (-21, 455, F+1.8), 14), 'plate': ((-20.8, 404, E), (-19.6, 425, F+1.6), 14), 'night': ((-36.6, 409.8, E), (-41, 404.6, F+1.2), 14), 'pfloor': ((-33, 437, E), (-24.6, 462, F+7), 13), 'pback': ((-24, 463, E), (-32, 405, F+6), 13), 'wall': ((-29, 424, g+1.5), (-38, 430, F+4), 13)}
    VW.update(escape.VIEWS) if len(sys.argv) > 5 else None
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/ns_{k}.png'; bpy.ops.render.render(write_still=True)
