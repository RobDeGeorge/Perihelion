"""The drive hall of one nacelle, 275 x 48 x 38 m, and the stepped way to it from the heat exchanger hall down through the aft pylon. SIDE=S or P.
Ten coil rings stand round a core of plasma, one behind each clamp on the outside of the nacelle. Same origin, axes and deck grid as the shell. Walkways on deck 26, floor on deck 32.
Writes interior_nacelle_<s|p>.glb, its collider and hall_nacelle_<s|p>.json.   usage: SIDE=S python build_nacelle.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import os, json, halls, mach, cabin, stores, pods, escape
SIDE = os.environ.get('SIDE', 'S'); sx = 1 if SIDE == 'S' else -1; STAR = sx > 0; H = halls.NAC; XC, ZC, YA, YB, F, W, C = (H[k] for k in ('x', 'z', 'y0', 'y1', 'floor', 'walk', 'top'))
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); COPPER = (.72, .30, .12); BRASS = (.62, .42, .12); LAG = (.66, .67, .64); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.80, .32, .38); SEA = (.10, .34, .36); GRASS = (.10, .30, .08); CARD = (.52, .36, .20); LILAC = (.42, .34, .60)
TINT = SEA if STAR else LILAC; ONE = 'DRIVE ONE' if STAR else 'DRIVE TWO'
MATS[40] = mk('PlasmaCore', None, (0, 0, 0), 1, 0, (.12, .50, 1) if STAR else (.50, .18, 1), 1.8); MATS[41] = mk('PlasmaRibbon', None, (0, 0, 0), 1, 0, (.55, .88, 1) if STAR else (.95, .62, 1), 5.); CORE, RIB = 40, 41
sh, wy, gal, mc, pr = [Sec('Nacelle_'+n) for n in ('Shell', 'Way', 'Gallery', 'Machine', 'Props')]; ITEMS = []; SOCK = []; R.seed(61 if STAR else 62)
IN, OUT_, NORTHW, SOUTHW = V((-sx, 0, 0)), V((sx, 0, 0)), V((0, 1, 0)), V((0, -1, 0)); A_IN = -sx*math.pi/2; P3 = lambda r, y, z: V((sx*(XC+r), y, z)); TM = M(halls.nac_way(sx)); _ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[2]-p[0]).cross(p[3]-p[1]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def bx(s, x0, y0, z0, x1, y1, z1, mat=HULL, c=GREY, ch=0., coll=False): solid(s, P3(x0, y0, z0), P3(x1, y1, z1), mat, c, ch, coll)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n (any level direction); lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n); obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def ly(s, y, prof, n=48, mat=HULL, c=GREY, smooth=False, coll=False):
    """turned shape about the axis of the drive; profile (radius, distance forward of y)"""
    m = M.Translation(P3(0, y, ZC)) @ M.Rotation(-math.pi/2, 4, 'X')
    for t in ([s, col] if coll else [s]): old = t.M; t.mat(m); lathe(t, (0, 0, 0), prof, 12 if t is col else n, mat, c, smooth); t.mat(old)

# ================================================================== SHELL OF THE HALL
SEC = [(0, 22), (12.6, 22), (24.1, 11.9), (24.1, 4.7), (19.2, 4.7), (19.2, -4.7), (24.1, -4.7), (24.1, -11.9), (19.55, -16), (0, -16)]      # half section round the axis; the step in the wall is the back of the field coils outside
RY = [-401.5+25*i for i in range(10)]; NB = 22; DY = (YB-YA)/NB; MID = V((0, 0, 0))
for k in (-1, 1):
    for e, (a, b) in enumerate(zip(SEC, SEC[1:])):
        q = lambda p, y: P3(k*p[0], y, ZC+p[1]); d = V((b[0]-a[0], 0, b[1]-a[1])); n = V((d.z, 0, -d.x)).normalized(); n = V((sx*k*n.x, 0, n.z))
        m = max(1, round(d.length/6))
        for j in range(NB):
            y0, y1 = YA+DY*j, YA+DY*(j+1)
            for i in range(m):
                p0, p1 = [(a[0]+(b[0]-a[0])*u/m, a[1]+(b[1]-a[1])*u/m) for u in (i, i+1)]; g = R.uniform(.88, 1.06)
                mat, c = ((FLOOR, shade(STEEL, g)) if e == 8 else (MECH, shade(OFF, .5*g)) if e == 0 and (i+j) % 3 == 0 else (HULL, shade(OFF, .55*g)) if e in (0, 1) else (PAINT, shade(TINT, .9)) if e in (3, 5) else (HULL, shade(STEEL, g)) if e == 4 else (HULL, shade(LAG, .8*g)) if e > 5 else (HULL, shade(CREAM, g)))
                fc(sh, [q(p0, y0), q(p1, y0), q(p1, y1), q(p0, y1)], -V((0, 0, 1)) if e in (0, 5) else UP if e in (3, 8) else -n if n.dot(P3(k*(a[0]+b[0])/2, 0, ZC+(a[1]+b[1])/2)-P3(0, 0, ZC)) > 0 else n, mat, c)
        fc(col, [q(a, YA), q(b, YA), q(b, YB), q(a, YB)], -V((0, 0, 1)) if e in (0, 5) else UP if e in (3, 8) else -n if n.dot(P3(k*(a[0]+b[0])/2, 0, ZC+(a[1]+b[1])/2)-P3(0, 0, ZC)) > 0 else n, HULL, OFF)
        if e < 8:                                                                           # a frame of the hull at every ring, a lighter one between
            for y, h, w in [(y, .5, .55) for y in RY]+[(y+12.5, .3, .25) for y in RY[1:-1]]:
                h = .12 if e == 4 else h; o = (q(a, y)+q(b, y))/2; t = (q(b, y)-q(a, y)).normalized(); nn = V((0, 1, 0)).cross(t); nn = nn if nn.dot(P3(0, y, ZC)-o) > 0 else -nn
                if e in (3, 5): nn = UP if e == 3 else -UP
                obox(sh, o, t, V((0, 1, 0)), nn, d.length/2+(.1 if e in (1, 6) else 0), w, h, HULL, shade(GREY, .9)); e == 2 and obox(col, o, t, V((0, 1, 0)), nn, d.length/2, w, h, HULL, OFF)
BANDS = [(-16, -11.9, 19.55, 24.1), (-11.9, -4.7, 24.1, 24.1), (-4.7, 4.7, 19.2, 19.2), (4.7, 11.9, 24.1, 24.1), (11.9, 22, 24.1, 12.6)]
for y, n in ((YA, NORTHW), (YB, SOUTHW)):
    for z0, z1, w0, w1 in BANDS:
        for i in range(8): a, b = -1+i/4, -1+(i+1)/4; fc(sh, [P3(a*w0, y, ZC+z0), P3(b*w0, y, ZC+z0), P3(b*w1, y, ZC+z1), P3(a*w1, y, ZC+z1)], n, HULL, shade(LAG, R.uniform(.7, .9)))
        fc(col, [P3(-w0, y, ZC+z0), P3(w0, y, ZC+z0), P3(w1, y, ZC+z1), P3(-w1, y, ZC+z1)], n, HULL, OFF)
DOOR = escape.frame((sx*(XC-H['half']), H['door_y'], W), (sx, 0)); print('door cut', [escape.cut(s, DOOR, (-1.2, -.7, .012), (1.2, .3, 2.7)) for s in (sh, col)])
for y in [a+12.5 for a in RY[:-1]]+[-414., -164.]:                                       # lamps
    for r in (-8.5, 8.5): box(sh, P3(r, y, C-.16), (1., 6, .3), PAINT, STEEL); box(sh, P3(r, y, C-.33), (.7, 5.7, .04), WHITE)
    for r in (-1, 1): box(sh, P3(r*24.02, y+5.5, ZC+8.4), (.12, .5, 3.6), BAY); box(sh, P3(r*19.1, y, ZC), (.16, 9, .5), CORE); box(sh, P3(r*19.1, y, ZC-2.6), (.16, 5, .25), BAY)

# ================================================================== THE CORE, THE RINGS AND THEIR ROTORS
ly(mc, YA, [(1.5, 1.2), (1.5, YB-YA-1.2)], 24, CORE, OFF, True); cyl(col, P3(0, YA, ZC), P3(0, YB, ZC), 3.4, None, 8)
for i in range(8): a = math.pi*(i+.5)/4; q = V((3.2*math.cos(a), 0, 3.2*math.sin(a))); cyl(mc, P3(0, YA, ZC)+q, P3(0, YB, ZC)+q, .09, None, 6, MECH, STEEL, False)
for j in range(1, 44): ly(mc, YA+6.25*j, [(3.1, -.12), (3.35, -.12), (3.35, .12), (3.1, .12), (3.1, -.12)], 24, MECH, STEEL if j % 4 else YEL)
rib = proto('Flow'); N = 620; L = YB-YA-3; K = 2*math.pi/12.5                              # two ribbons wound round the core; as they turn the light seems to run aft
for h in (0, math.pi):
    p = lambda i, w: V((2.35*math.cos(K*(L*i/N+w)+h), L*i/N-L/2+w, 2.35*math.sin(K*(L*i/N+w)+h)))
    for i in range(N): q = [p(i, -.28), p(i+1, -.28), p(i+1, .28), p(i, .28)]; rib.face(q, RIB, OFF); rib.face(q[::-1], RIB, OFF)
ITEMS.append(('Spin_Z_26_Flow', rib, M.Translation(P3(0, (YA+YB)/2, ZC))))
NAMES = ['BERYL', 'MAUREEN', 'DORIS', 'AGNES', 'SMALL AGNES', 'BRENDA', 'GLADYS', 'JOAN', 'THE NEW ONE', 'EDNA'] if STAR else ['CHEDDAR', 'BRIE', 'GOUDA', 'EDAM', 'FETA', 'STILTON', 'HALLOUMI', 'PARMESAN', 'THE SMELLY ONE', 'SWISS']
STAIR = lambda e, y: any(s == e and t-5 < y < t+37 for s, t in H['stairs'])
rot = proto('Rotor'); old = rot.M; rot.mat(M.Rotation(-math.pi/2, 4, 'X')); lathe(rot, (0, 0, 0), [(6.0, -1.1), (8.1, -1.1), (8.4, -.8), (8.4, .8), (8.1, 1.1), (6.0, 1.1), (6.0, -1.1)], 48, HULL, LAG, False); lathe(rot, (0, 0, 0), [(8.42, -.2), (8.42, .2)], 48, CORE, OFF); rot.mat(old)
for i in range(16): a = math.pi*i/8; u, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a))); [obox(rot, u*7.1+V((0, e*1.08, 0)), u, t, V((0, e, 0)), .75, .5 if i % 2 else .18, .14, PAINT if i % 2 else RIB, (TINT, YEL)[i % 4 == 1]) for e in (-1, 1)]; i % 2 and obox(rot, u*4.6, V((0, 1, 0)), t, u, .8, .12, 1.45, MECH, STEEL)
for i, y in enumerate(RY):
    c = (COPPER, BRASS)[i % 2]; ly(mc, y, [(9.1, -2.4), (13, -2.4), (13, -1.8), (12.2, -1.8)], 48, HULL, shade(TINT, 1.5)); ly(mc, y, [(12.2, 1.8), (13, 1.8), (13, 2.4), (9.1, 2.4)], 48, HULL, shade(TINT, 1.5))
    for k in range(9): z = -1.8+.4*k; ly(mc, y, [(12.0, z), (12.3, z+.08), (12.3, z+.32), (12.0, z+.4)], 48, MECH, shade(c, 1.1 if k % 2 else .85), True)
    ly(mc, y, [(9.1, 2.4), (9.1, .5), (9.0, .45), (9.0, -.45), (9.1, -.5), (9.1, -2.4)], 48, MECH, GUN); ly(mc, y, [(8.98, .4), (8.98, -.4)], 48, CORE, OFF); ly(col, y, [(9.1, -2.4), (13, -2.4), (13, 2.4), (9.1, 2.4), (9.1, -2.4)], 16)
    for k in range(16):
        a = 2*math.pi*(k+.5)/16; u, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a))); o = P3(0, y, ZC); obox(mc, o+u*12.2, V((0, 1, 0)), t, u, 2.0, .42, 1.15, HULL, GREY, .06)
        for e in (-1, 1): [cyl(mc, o+u*r+V((0, e*2.38, 0)), o+u*r+V((0, e*2.56, 0)), .16, None, 6, MECH, STEEL) for r in (9.7, 12.4)]; k % 2 and box(mc, o+u*11.05+V((0, e*2.43, 0)), (.5, .08, .5), CORE)
    ITEMS.append((f'Spin_Z_{(5, -7, 4, -6, 8)[i % 5]}_Rotor{i+1}', rot, M.Translation(P3(0, y, ZC))))
    for e in (-1, 1):
        p = [P3(e*11.9, y, F), P3(e*7.2, y, F)]; bx(mc, e*7.2, y-2.2, F, e*12.2, y+2.2, F+.5, HULL, GREY, .08, True); bx(mc, e*7.8, y-1.7, F+.5, e*11.8, y+1.7, ZC-7.4, HULL, shade(LAG, .8), .15, True); [bx(mc, e*7.7, y+f*1.72-.03, F+1+q, e*11.9, y+f*1.72+.03, F+1.35+q, PAINT, YEL if q % 1.4 < .1 else BLK) for f in (-1, 1) for q in (0, .7, 1.4)]
        cyl(mc, P3(e*6, y, ZC+11.2), P3(e*6, y, C), .4, None, 12, HULL, GREY); cyl(mc, P3(e*6, y, C-.5), P3(e*6, y, C), 1., None, 16, MECH, STEEL)
        sign(mc, P3(e*9.8, y+1.72, F+4.3), NORTHW, 3.6, 1., [(f'RING {i+1}', .5, .12), ('PLEASE DO NOT HUM ALONG', .16, -.33, YEL)], NAVY)
        for n in (-1, 1): sign(mc, P3(e*8.3, y+n*2.6, ZC+8.4), V((0, n, 0)), 4.4, 1.3, [(NAMES[i], .62, .2), (f'RING {i+1} OF 10', .24, -.4, YEL)], shade(TINT, .5))
        if not STAIR(e, y):                                                                 # power comes in from the coils in the wall
            for q in (-.9, 0, .9): cyl(mc, P3(e*19.25, y+q, ZC-.6), P3(e*12.9, y+q, ZC-.6), .2, None, 10, MECH, COPPER); [cyl(mc, P3(e*(14.6+1.1*k), y+q, ZC-.6), P3(e*(14.8+1.1*k), y+q, ZC-.6), .38, None, 14, PAINT, CREAM) for k in range(4)]
            box(mc, P3(e*18.9, y, ZC-.6), (.6, 3.4, 1.8), HULL, ORANGE, .08)
# forward end: the intake fan. Aft end: the back of the thruster
ly(mc, YB, [(11.4, 0), (11.4, -1.4), (12.6, -1.4), (12.6, 0)], 48, HULL, YEL); ly(mc, YB, [(11.4, -.03), (0, -.03)], 48, PAINT, BLK); fan = proto('Fan')
for i in range(18): a = 2*math.pi*i/18; u, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), .55, math.cos(a))).normalized(); q = [u*2.6-t*.5, u*11-t*1.5, u*11+t*1.5, u*2.6+t*.5]; fan.face(q, MECH, STEEL); fan.face(q[::-1], MECH, STEEL)
fan.mat(M.Rotation(math.pi/2, 4, 'X')); lathe(fan, (0, 0, 0), [(2.8, -.5), (2.8, .5), (2.2, 1.1), (1.2, 1.5), (0, 1.6)], 32, PAINT, DRED); fan.mat(M()); ITEMS.append(('Spin_Z_-9_Fan', fan, M.Translation(P3(0, YB-1.1, ZC))))
for i in range(7): r = 2.2+1.5*i; ly(mc, YB-2.4, [(r, -.04), (r+.1, -.04), (r+.1, .04), (r, .04), (r, -.04)], 40, MECH, GUN)
for i in range(6): a = math.pi*i/6; u = V((math.cos(a), 0, math.sin(a))); cyl(mc, P3(0, YB-2.4, ZC)-u*12.3, P3(0, YB-2.4, ZC)+u*12.3, .1, None, 6, MECH, GUN)
[cyl(mc, P3(0, YB-2.4, ZC)+V((math.cos(a), 0, math.sin(a)))*12.2, P3(0, YB, ZC)+V((math.cos(a), 0, math.sin(a)))*12.2, .16, None, 8, MECH, GUN) for a in [math.pi*i/6 for i in range(12)]]; cyl(col, P3(0, YB-2.5, ZC), P3(0, YB, ZC), 12.6, None, 12)
sign(sh, P3(0, YB, ZC+16.6), SOUTHW, 15, 3.4, [('INTAKE FAN', 1.4, .45), ('THERE IS NO AIR IN SPACE.  WE ASKED TOO', .5, -.95, YEL)], NAVY)
ly(mc, YA, [(14.4, 0), (14.4, .8), (13.6, 1.2), (12.4, 1.2), (11.8, .8), (8, 1.6), (4.6, 4.2), (3.7, 6.2), (3.7, 7.), (0, 7.)], 48, HULL, LAG); ly(mc, YA, [(13.4, 1.24), (12.6, 1.24)], 48, CORE, OFF); cyl(col, P3(0, YA, ZC), P3(0, YA+4, ZC), 9., None, 12)
for i in range(12): a = 2*math.pi*(i+.5)/12; u, t = V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a))); o = P3(0, YA, ZC); cyl(mc, o+u*13+V((0, 1.2, 0)), o+u*4.2+V((0, 5.4, 0)), .34, None, 10, HULL, ORANGE); cyl(mc, o+u*13+V((0, .8, 0)), o+u*13+V((0, 1.7, 0)), .7, None, 14, MECH, STEEL)
sign(sh, P3(0, YA, ZC+17.4), NORTHW, 15, 3.4, [('THRUSTER', 1.5, .45), ('BEHIND THIS WALL.  DO NOT PUSH.  IT PUSHES', .5, -.95, YEL)], DRED)
for e in (-1, 1): sign(sh, P3(e*20.2, YA, W+3.5), NORTHW, 5.4, 1.6, [(ONE, .62, .25), ('THE FRONT IS THE OTHER WAY', .24, -.42, YEL)], shade(TINT, .5)); e > 0 and sign(sh, P3(e*20.2, YB, W+3.5), SOUTHW, 5.4, 1.6, [('END OF THE WALK', .5, .25), ('WELL DONE.  NOW BACK', .24, -.42, YEL)], shade(TINT, .5))

# ================================================================== WALKWAYS ON DECK 26, BRIDGES, STAIRS
def deck(x0, y0, x1, y1, z=W): bx(gal, x0, y0, z-.16, x1, y1, z, FLOOR, (1., .99, .95), 0, True)
def rl(x0, y0, x1, y1, z=W): rail(gal, P3(x0, y0, z), P3(x1, y1, z))
HA, HB, HC, HD = -22.83, -21.93, -379.55, -377.85                                            # hole of 0.9 x 1.7 m for the jump lead in the inboard walkway (sheet A-299C)
for e in (-1, 1):
    if e > 0: deck(16, YA, 24.1, YB)
    else: deck(-16, YA, -24.1, HC); deck(-16, HD, -24.1, YB); deck(-16, HC, HB, HD); deck(HA, HC, -24.1, HD); [bx(gal, x-.06, -384.25, W-.5, x+.06, -371.75, W-.16, HULL, GREY) for x in (HA-.07, HB+.07)]
    gaps = [(b-1.2, b+1.2) for b in H['bridges']]+[(t-1.6, t) for s, t in H['stairs'] if s == e]; y = YA
    for a, b in sorted(gaps): rl(e*16, y, e*16, a); y = b
    rl(e*16, y, e*16, YB)
    for j in range(1, 44): y = YA+6.25*j; [bx(gal, a, y-.09, W-.5, b, y+.09, W-.16, HULL, GREY) for a, b in ([(e*16, HB+.07), (HA-.07, e*24.1)] if e < 0 and HC < y < HD else [(e*16, e*24.1)])]; j % 2 and cyl(gal, P3(e*16.4, y, W-.4), P3(e*19.4, y, ZC+4.7), .14, None, 6, PAINT, TINT)
    for y, t in ((-405.5, 'AFT'), (-342., 'STILL GOING'), (-280., 'HALF WAY.  ISH'), (-206., 'KEEP LEFT.  OR RIGHT')): sign(sh, P3(e*24.1, y, W+2.45), P3(0, 0, 0)-P3(e, 0, 0), 4.2, .7, [(t, .32, 0)], shade(TINT, .5))
for b in H['bridges']:
    deck(-16, b-1.2, 16, b+1.2); [rl(-16, b+e*1.2, 16, b+e*1.2) for e in (-1, 1)]; [bx(gal, -16, b+e*1.1-.1, W-.75, 16, b+e*1.1+.1, W-.16, HULL, TINT) for e in (-1, 1)]
for e, t in H['stairs']:
    x0, x1 = e*14.3, e*16; X = sorted((sx*(XC+e*14.45), sx*(XC+e*15.85))); deck(x0, t-1.6, x1, t); rl(x0, t-1.6, x1, t-1.6); rl(x0, t-1.6, x0, t)
    for i in range(4):
        y0, z0 = t+9*i, W-6*i; flight(gal, *X, y0+7.5, y0, z0-6, z0)
        if i < 3: deck(x0, y0+7.5, x1, y0+9, z0-6); [rl(x, y0+7.5, x, y0+9, z0-6) for x in (x0, x1)]; [bx(gal, x-.08, y-.08, F, x+.08, y+.08, z0-6.16, PAINT, TINT, 0, True) for x in (x0+e*.1, x1-e*.1) for y in (y0+7.6, y0+8.9)]
    sign(gal, P3(e*16.02, t+3.5, W+.62), P3(e, 0, 0)-P3(0, 0, 0), 2.6, .7, [('DOWN TO THE FLOOR', .24, .1), ('120 STEPS.  NO TRAM HERE EITHER', .12, -.18, YEL)], GO)

# ================================================================== THE WAY THROUGH THE PYLON. Axes of its own: v across (+ forward), u out from the ship, z up
V0, V1 = H['v']; ST = H['steps']; SV = (-1.4, V1-.1)
for s in (wy, gal, col): s.mat(TM)
def fl(p, n, mat, c, coll=True): p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; wy.face(p, mat, c); coll and col.face(p)
FL = [(H['u1'], 90., 0.), (90., 109., -4.), (109., 131., -8.), (131., 141.9, -12.)]; CUT = sorted({H['u1'], 141.9, *[u for a, b, _, _ in ST for u in (a, b)], 87.2, 98., 101.5, 105., 118., 122.2, 126.5, 139.})
fz = lambda u: next(z for a, b, z in FL if a <= u < b); cz = lambda u: next(z for a, b, z in H['ceil'] if a <= u < b)
for a, b in zip(CUT, CUT[1:]):
    m = (a+b)/2; z0, z1 = fz(m), cz(m); g = R.uniform(.92, 1.05); fl([(V0, a, z0), (V1, a, z0), (V1, b, z0), (V0, b, z0)], UP, FLOOR, shade(STEEL, g)); fl([(V0, a, z1), (V1, a, z1), (V1, b, z1), (V0, b, z1)], -UP, HULL, shade(OFF, .6*g), False)
    for v, n in ((V0, (1, 0, 0)), (V1, (-1, 0, 0))):
        for p, q, mat, c in ((z0, z0+1.1, PAINT, TINT), (z0+1.1, z0+1.3, PAINT, YEL), (z0+1.3, z1, HULL, shade(CREAM, g))): fl([(v, a, p), (v, b, p), (v, b, q), (v, a, q)], n, mat, c, False)
        col.face([(v, a, z0), (v, b, z0), (v, b, z1), (v, a, z1)] if v < 0 else [(v, a, z1), (v, b, z1), (v, b, z0), (v, a, z0)])
    for v in (V0+.09, V1-.09): solid(wy, (v-.09, a-.12, z0), (v+.09, a+.12, z1), HULL, GREY, 0, False) if a > H['u1'] else None
    solid(wy, (.1, m-.9, z1-.12), (.5, m+.9, z1), PAINT, STEEL, 0, False); solid(wy, (.16, m-.84, z1-.15), (.44, m+.84, z1-.11), WHITE, OFF, 0, False)
for a, b, z0, z1 in ST: fl([(V0, a, z1), (V1, a, z1), (V1, a, z0), (V0, a, z0)], (0, 1, 0), HULL, shade(LAG, .8)); flight(gal, *SV, b, a, z1, z0); rail(gal, (V0, a-.05, z0), (SV[0], a-.05, z0))
for (_, u, z), (_, _, q) in zip(H['ceil'], H['ceil'][1:]): fl([(V0, u, q), (V1, u, q), (V1, u, z), (V0, u, z)], (0, -1, 0), PAINT, YEL)
for (_, u, z), (_, _, q), w_ in zip(H['ceil'], H['ceil'][1:], ('MIND YOUR HEAD', 'AND AGAIN', 'WE DID SAY')): WORDS = globals().get('WORDS', [])+[(w_, u, (z+q)/2)]
for u, z, h, w, n, top in ((H['u1'], 0., 2.6, .95, 1, 4.2), (141.9, W, 2.7, 1.2, -1, -7.4)):
    for a, b, c, d in ((V0, -w, z, top), (w, V1, z, top), (-w, w, z+h, top)): fl([(a, u, c), (b, u, c), (b, u, d), (a, u, d)], (0, n, 0), HULL, CREAM)
for v, r, c in ((-3.75, .26, COPPER), (-3.1, .2, LAG), (-2.6, .14, DRED)):                    # pipes keep to the aft side, over the heads
    z = 2.55; pipe(wy, [(v, H['u1'], z), (v, 93, z), (v, 95.6, z-3.6), (v, 110.5, z-3.6), (v, 114.6, z-7.6), (v, 132.5, z-7.6), (v, 136.6, z-11.6+.05), (v, 141.9, z-11.6+.05)], r, c, PAINT, 12, 6)
fl([(V0, 98., -3.988), (V1, 98., -3.988), (V1, 98.25, -3.988), (V0, 98.25, -3.988)], UP, PAINT, YEL, False)
for s in (wy, gal, col): s.mat(M())
a, b, w, y = sx*H['u0'], sx*H['u1'], .95, H['way_y']                                        # the short straight piece behind the door
fc(wy, [(a, y-w, 0), (b, y-w, 0), (b, y+w, 0), (a, y+w, 0)], UP, FLOOR, STEEL, True); fc(wy, [(a, y-w, 2.6), (b, y-w, 2.6), (b, y+w, 2.6), (a, y+w, 2.6)], -UP, HULL, GREY); [fc(wy, [(a, y+e*w, 0), (b, y+e*w, 0), (b, y+e*w, 2.6), (a, y+e*w, 2.6)], (0, -e, 0), PAINT, OCH, True) for e in (-1, 1)]
def onwall(v, u, z, w, h, lines, bg): n = V((sx*H['k'], -1, 0)).normalized()*(1 if v > 0 else -1); sign(wy, TM @ V((v, u, z)), n, w, h, lines, bg)
onwall(V1, 87.4, 2.5, 3.6, 1.2, [(ONE, .5, .2), ('61 M TO GO.  ALL DOWNHILL', .18, -.3, YEL)], shade(TINT, .5)); onwall(V1, 99.8, -1.6, 2.6, 1.1, [('EDGE OF THE SHIP', .28, .22), ('FROM HERE ON YOU ARE', .15, -.08, YEL), ('INSIDE THE WING.  WAVE', .15, -.32, YEL)], DRED)
onwall(V1, 106.9, -1.6, 3., 1.1, [('NO WINDOWS', .34, .2), ('YOU WOULD ONLY LOOK DOWN', .17, -.25, YEL)], NAVY); onwall(V1, 120.1, -5.6, 3.4, 1.1, [('HEAR THAT HUM?', .36, .2), ('IT IS B FLAT.  THE BAND INSISTS', .17, -.25, YEL)], NAVY); onwall(V1, 128.6, -5.6, 3.2, 1.1, [('MIND YOUR FILLINGS', .3, .2), ('STRONG MAGNETS AHEAD', .18, -.25, YEL)], DRED); onwall(V1, 139.8, -9.6, 2.2, .7, [('LAST STEP.  PROMISE', .2, 0)], NAVY)
for w_, u, z in WORDS: n = V((-sx, 0, 0)); text(wy, w_, .62, TM @ V(((V0+V1)/2, u, z-.2))+n*.02, UP.cross(n), UP, PAINT, BLK, 2)
FAC = lambda u, v, z: M.Translation(TM @ V((v, u, z))) @ M.Rotation(math.atan2(H['k']*sx, 1)*1.+(math.pi if sx < 0 else 0)*0, 4, 'Z')
place(pr, FAC(103.4, -3.4, -4.), lambda s, c: mach.chest(s, 0, 0, 0)); place(pr, FAC(120., -3.3, -8.), lambda s, c: (box(s, (0, 0, .43), (2.4, .5, .08), PAINT, WOOD, .02), [box(s, (e, 0, .2), (.08, .42, .4), PAINT, STEEL) for e in (-1, 1)], box(c, (0, 0, .24), (2.4, .5, .48)))); place(pr, FAC(127.6, -3.4, -8.), lambda s, c: cabin.plant(s, 0, 0, 0, 1.5, R)); place(pr, FAC(86.4, -3.4, 0.), lambda s, c: pods.bucket(s, 0, 0, YEL))
sh.mat(DOOR); [solid(sh, (a, -.35, 0), (b, 0, h), PAINT, YEL) for a, b, h in ((-1.45, -1.2, 2.7), (1.2, 1.45, 2.7))]; solid(sh, (-1.45, -.35, 2.7), (1.45, 0, 2.95), PAINT, YEL); sh.mat(M()); sign(sh, DOOR @ V((0, -.02, 3.32)), OUT_, 3.4, .66, [('PYLON  WAY OUT', .3, .08), ('UPHILL.  SORRY', .13, -.2, YEL)], GO)

# ================================================================== BETWEEN THE RINGS. Own axes: x along the ship, y outboard, z up, front at -y; origin on the floor under the core
def T_(s, t, z, p, c=WHT): text(s, t, z, p, (1, 0, 0), UP, PAINT, c, 2)
def hbox(s, c, lo, hi, mat=PAINT, k=GREY, ch=0.): lo, hi = V(lo), V(hi); box(s, (lo+hi)/2, hi-lo, mat, k, ch); box(c, (lo+hi)/2, hi-lo)
def plate_(s, x0, y0, x1, y1, c, z=.012): quad(s, x0, y0, x1, y1, z, PAINT, c)
def notice(s, x, y, *l, w=3.): [cyl(s, (x+e*w*.4, y+.05, 0), (x+e*w*.4, y+.05, 1.9), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]; box(s, (x, y, 1.5), (w, .06, 1.), PAINT, NAVY, .01); [T_(s, t, min(z, .86*w/len(t)*1.5), (x, y-.04, 1.5+d), k) for t, z, d, k in zip(l, (.3, .17, .15), (.24, -.08, -.32), (WHT, YEL, WHT))]
def stool(s, c, x, y, k): cyl(s, (x, y, 0), (x, y, .5), .04, None, 8, PAINT, STEEL); cyl(s, (x, y, .5), (x, y, .58), .2, None, 16, PAINT, k)
def caps(words):
    def fn(s, c):
        for i in range(7):
            for j in (-1, 1):
                x, y = -7.2+2.4*i, j*3.4; lathe(s, (x, y, 0), [(1., 0), (1., .3), (.85, .4), (.85, 4.6), (.7, 4.9), (.2, 5.)], 24, PAINT, (TINT, LAG)[(i+(j > 0)) % 2]); lathe(s, (x, y, 5.), [(.16, 0)]+[(r, .12+.16*k) for k in range(8) for r in [(.34, .16)[k % 2]]]+[(.12, 1.5)], 14, PAINT, CREAM, False); cabin.blob(s, (x, y, 6.65), (.3, .3, .3), MECH, COPPER, 1, 14); cyl(c, (x, y, 0), (x, y, 6), 1., None, 8); lathe(s, (x, y, 0), [(.87, 3.6), (.87, 3.8)], 24, YEL and PAINT, YEL); T_(s, f'{i*2+(j > 0)+1}', .5, (x, y-1.02, .0+2.6), WHT) if j < 0 else None
                if i: cyl(s, (x-2.4, y, 6.65), (x, y, 6.65), .07, None, 8, MECH, COPPER)
        notice(s, 0, -8., *words); [box(s, (x, -5.6, .01), (.2, 1.2, .02), PAINT, YEL) for x in range(-9, 10)]
    return fn
def trafo(words):
    def fn(s, c):
        for x in (-4.4, 4.4):
            hbox(s, c, (x-2.4, -2.4, .4), (x+2.4, 2.4, 4.2), HULL, shade(TINT, 1.2), .1); [box(s, (x+e*2.2, y, .2), (.4, 4.4, .4), PAINT, BLK) for e in (-1, 1) for y in (0,)]
            for q in range(11): [box(s, (x-2.2+.44*q, e*2.85, 2.3), (.1, .8, 3.2), MECH, STEEL) for e in (-1, 1)]
            for q in (-1.4, 0, 1.4): lathe(s, (x+q, 0, 4.2), [(.3, 0)]+[((.42, .22)[k % 2], .1+.2*k) for k in range(10)]+[(.1, 2.2)], 16, PAINT, DRED, False); cyl(s, (x+q, 0, 6.4), (x+q*.5, 0, 10.6), .08, None, 8, MECH, COPPER)
            T_(s, 'HUMS', .5, (x, -3.28, 3.2), YEL)
        hbox(s, c, (-1., -5.6, 0), (1., -5., 1.9), PAINT, CREAM, .03); display(s, 'power', (0, -5.62, 1.35), (1, 0, 0), UP, 1.4, .8, 6, .03); notice(s, 5, -8, *words); mach.chest(s, -5, -5.6, .3)
    return fn
def chill(words):
    def fn(s, c):
        for i in range(4):
            x = -6.6+4.4*i; m = M.Translation((x, -3, 1.9)) @ M.Rotation(-math.pi/2, 4, 'X'); old = s.M; s.mat(old @ m); lathe(s, (0, 0, 0), [(0, -.6), (.8, -.45), (1.3, 0), (1.3, 7), (.8, 7.45), (0, 7.6)], 26, HULL, (.80, .86, .90)); [lathe(s, (0, 0, 0), [(1.32, z), (1.32, z+.25)], 26, PAINT, SEA) for z in (.8, 5.9)]; s.mat(old); cyl(c, (x, -3.4, 1.9), (x, 4.4, 1.9), 1.35, None, 8); [hbox(s, c, (x-1, y-.25, 0), (x+1, y+.25, .9), PAINT, GREY) for y in (-1.6, 3)]; handwheel(s, (x, -3.55, 1.9), (0, -1, 0), .5); T_(s, ('COLD', 'COLDER', 'BRR', 'PENGUIN')[i], .3, (x, -3.47, 2.75), NAVY)
        pipe(s, [(-6.6, 2, 3.1), (-6.6, 2, 5), (6.6, 2, 5), (6.6, 2, 3.1)], .3, (.62, .78, .88), HULL, 14, 3); [cyl(s, (x, 2, 3.), (x, 2, 5), .3, None, 14, HULL, (.62, .78, .88)) for x in (-2.2, 2.2)]; notice(s, 0, -8, *words)
    return fn
def band(s, c):
    hbox(s, c, (-5, -4, 0), (5, 3, .6), PAINT, WOOD, .02); box(s, (0, 3.2, 3), (10, .1, 5), CLOTH, DRED, .02); T_(s, 'THE B FLATS', .9, (0, 3.13, 4.4), YEL); T_(s, 'TUNED BY THE ENGINE', .3, (0, 3.13, 3.6), WHT)
    lathe(s, (0, 1, .6), [(0, .0), (.35, .02), (.35, .5), (0, .52)], 20, PAINT, WHT); m = M.Translation((0, .2, 1.05)) @ M.Rotation(-math.pi/2, 4, 'X'); old = s.M; s.mat(old @ m); lathe(s, (0, 0, 0), [(0, 0), (.45, 0), (.45, .6), (0, .6)], 26, PAINT, DRED, False); lathe(s, (0, 0, 0), [(0, -.01), (.42, -.01)][::-1], 26, PAINT, WHT, False); s.mat(old)
    for x, y, z in ((-.75, .5, 1.55), (.75, .5, 1.65), (.95, 1., 1.4)): cyl(s, (x, y, .6), (x, y, z), .02, None, 6, PAINT, STEEL); lathe(s, (x, y, z), [(.32, -.03), (.05, .03), (0, .03)], 22, MECH, BRASS); lathe(s, (x, y, z), [(0, -.035), (.32, -.035)], 22, MECH, BRASS)
    [(box(s, (x, 1.6, 1.3), (1.5, .7, 1.4), PAINT, BLK, .04), [cyl(s, (x+e*.36, 1.24, 1.3), (x+e*.36, 1.2, 1.3), .3, None, 18, PAINT, GREY) for e in (-1, 1)], box(c, (x, 1.6, 1.3), (1.5, .7, 1.4))) for x in (-3.8, 3.8)]; stores.guitar(s, -2.4, .4, .6, .2); stores.guitar(s, 2.4, .3, .6, -.3); cyl(s, (0, -2.6, .6), (0, -2.6, 2.15), .02, None, 6, PAINT, STEEL); cabin.blob(s, (0, -2.6, 2.2), (.06, .06, .08), PAINT, BLK, 1, 10); cabin.cat(s, 3.8, 1.6, 2.)
    for i in range(3):
        for j in range(4): x, y = -3+2*j+(i % 2)*.4, -5.6-1.1*i; stool(s, c, x, y, (SEA, DRED, YEL)[i])
    notice(s, 6.8, -5, 'THE B FLATS', 'ALL SONGS IN ONE KEY', 'THURSDAYS, UNTIL IT STOPS')
def spare(s, c):
    old = s.M; s.mat(old @ M.Translation((0, 0, 1.4)))
    lathe(s, (0, 0, 0), [(4.2, 0), (6.6, 0), (6.6, .3), (6.1, .3), (6.1, 2.1), (6.6, 2.1), (6.6, 2.4), (4.2, 2.4), (4.2, 0)], 44, HULL, shade(TINT, 1.5), False)
    for i in range(26): a = 2*math.pi*i/44; u, t = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); obox(s, u*6.1+UP*.32, t, u, UP, .40, .2, 1.76, MECH, shade(COPPER, 1.1 if i % 2 else .85))
    s.mat(old); [hbox(s, c, (5.3*math.cos(a)-.6, 5.3*math.sin(a)-.6, 0), (5.3*math.cos(a)+.6, 5.3*math.sin(a)+.6, 1.4), PAINT, YEL) for a in [math.pi*(i+.5)/3 for i in range(6)]]; [box(c, (5.4*math.cos(a), 5.4*math.sin(a), 2.6), (2.6, 2.6, 2.4)) for a in [math.pi*i/6 for i in range(12)]]
    lathe(s, (0, 0, 0), [(1.1, 0), (1.1, .1), (.35, .1), (.35, 1.2), (1.1, 1.2), (1.1, 1.3), (0, 1.3)], 26, PAINT, WOOD, False); lathe(s, (0, 0, 0), [(.9, .12), (.9, 1.18)], 26, MECH, COPPER, False); cyl(c, (0, 0, 0), (0, 0, 1.3), 1.1, None, 8); cyl(s, (.9, 0, .7), (5.2, 3.2, 2.4), .05, None, 6, MECH, COPPER)
    notice(s, 0, -8, 'RING ELEVEN', 'WOUND BY HAND SINCE 2379', '26 TURNS DONE.  FEWER TO GO'); mach.chest(s, 3.6, -8.4, .2); mach.radio(s, -.4, .3, 1.3, .3); [mach.cone(s, x, -7.2) for x in (-7, 7)]
def golf(s, c):
    for i, (x, y, L) in enumerate(((-5.6, -3, 8), (0, 1, 9), (5.6, -2, 8))):
        plate_(s, x-1.3, y-L/2, x+1.3, y+L/2, GRASS); [box(s, (x+e*1.35, y, .08), (.12, L+.2, .16), PAINT, WOOD) for e in (-1, 1)]; [box(s, (x, y+e*(L/2+.05), .08), (2.8, .12, .16), PAINT, WOOD) for e in (-1, 1)]; plate_(s, x-.12, y+L/2-1.2, x+.12, y+L/2-.96, BLK, .02); cyl(s, (x, y+L/2-1.08, 0), (x, y+L/2-1.08, 1.7), .02, None, 6, PAINT, WHT); box(s, (x+.28, y+L/2-1.08, 1.5), (.5, .02, .34), PAINT, DRED); cabin.blob(s, (x-.3, y-L/2+.8, .05), (.045,)*3, PAINT, WHT, 1, 8)
        T_(s, str(i+1), .26, (x+.28, y+L/2-1.1, 1.5), WHT)
    hbox(s, c, (-1.2, .4, 0), (1.2, 1.6, 2.6), PAINT, CREAM, .04); box(s, (0, .38, .3), (.5, .04, .6), PAINT, BLK); m = proto('Sails'); [obox(m, V((0, -.05*i, 0)), V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a))), V((0, -1, 0)), 1.7, .22, .05, PAINT, DRED) for i, a in enumerate((0, math.pi/2))]; ITEMS.append((f'Spin_X_{9*sx}_Sails', m, FRAME @ M.Translation((0, .25, 2.5)))); lathe(s, (0, 1, 2.6), [(.95, 0), (0, 1.1)], 8, PAINT, DRED, False)
    [mach.cone(s, 5.6+q, -2.) for q in (-.5, .5)]; cabin.blob(s, (-5.6, -2, .3), (.7, .7, .5), PAINT, LAG, 1, 14); notice(s, 3, -8, 'DRIVE GOLF', 'THE BALLS ARE STEEL', 'SO ARE THE MAGNETS.  GOOD LUCK')
def tomato(s, c):
    q = random.Random(7)
    for j in range(3):
        y = -4+4*j; hbox(s, c, (-7.5, y-.5, 0), (7.5, y+.5, .6), PAINT, WOOD, .02); box(s, (0, y, .58), (14.7, .8, .1), CLOTH, (.12, .07, .04))
        for i in range(13):
            x = -7+1.17*i; h = q.uniform(1.6, 2.5); cyl(s, (x, y, .6), (x, y, .6+h), .025, None, 6, PAINT, WOOD); [cabin.blob(s, (x+q.uniform(-.25, .25), y+q.uniform(-.25, .25), .8+h*k/5), (.28, .28, .16), CLOTH, shade(GRASS, q.uniform(.8, 1.5)), 1, 8) for k in range(5)]; [cabin.blob(s, (x+q.uniform(-.32, .32), y-q.uniform(.2, .34), .9+h*q.random()*.8), (.08,)*3, PAINT, DRED if q.random() < .7 else (.7, .5, .05), 1, 8) for _ in range(5)]
    notice(s, 0, -8, 'TOMATOES', 'GROWN IN FREE BLUE LIGHT' if STAR else 'GROWN IN FREE VIOLET LIGHT', 'THEY GLOW A BIT.  EAT EARLY'); [pods.bucket(s, x, -6.2, k) for x, k in ((-6, SEA), (6.3, YEL))]; stores.gnome(s, 3.4, -6.4, 0, .2)
def bowling(s, c):
    for j in range(3):
        y = -6+3.2*j; box(s, (0, y, .06), (17.6, 1.6, .12), PAINT, (.62, .42, .22)); [box(s, (0, y+e*1.0, .04), (17.6, .3, .08), PAINT, BLK) for e in (-1, 1)]; plate_(s, -5.1, y-.78, -5., y+.78, DRED, .13)
        for r_ in range(4):
            for k in range(r_+1): x, yy = 6.9+.4*r_, y+(k-r_/2)*.42; lathe(s, (x, yy, .12), [(.05, 0), (.10, .16), (.09, .26), (.04, .40), (.055, .48), (.03, .54), (0, .55)], 12, PAINT, WHT); lathe(s, (x, yy, .12), [(.055, .36), (.055, .39)], 12, PAINT, DRED)
        hbox(s, c, (8.4, y-1.1, 0), (8.8, y+1.1, 2.2), PAINT, (DRED, SEA, YEL)[j]); cabin.blob(s, (-7.4, y+.3, .23), (.11,)*3, PAINT, (SEA, PINK, ORANGE)[j], 1, 14)
    hbox(s, c, (-4, 3.4, 0), (4, 3.7, 3.4), PAINT, BLK); T_(s, 'DAVE 300    CAPTAIN 41', .42, (0, 3.38, 2.6), YEL); T_(s, 'DAVE LIVES HERE NOW', .3, (0, 3.38, 1.9), WHT); T_(s, 'PINS ARE MAGNETIC.  SO IS DAVE', .26, (0, 3.38, 1.2), ORANGE); notice(s, -5.5, -8.4, 'RING BOWL', 'SHOES: BRING TWO', 'STOP ROLLING WHEN WE TURN')
def modelship(s, c):
    k = .017; q = lambda x, y, z: V((y*k, -x*k, z*k+2.6)); G_ = shade(OFF, .9)
    def b_(x0, y0, z0, x1, y1, z1, cc=G_, ch=.03): p, r = q(x0, y0, z0), q(x1, y1, z1); lo, hi = [V([f(a, b) for a, b in zip(p, r)]) for f in (min, max)]; box(s, (lo+hi)/2, hi-lo, HULL, cc, ch)
    b_(-104, 150, -30, 104, 300, 32, ch=.3); b_(-78, 300, -24, 78, 392, 26, ch=.25); [b_(e*14, 392, -9, e*46, 480, 12, ch=.08) for e in (-1, 1)]; b_(-38, 170, 30, 38, 262, 92, ch=.2); b_(-25, -190, -24, 25, 150, 24, ch=.15); b_(-96, -468, -50, 96, -200, 56, ch=.4); b_(-34, -440, 56, 34, -240, 84, ch=.08); b_(-60, 176, -60, 60, 262, -30, ch=.1)
    for e in (-1, 1):
        for y in range(-150, 120, 50): [b_(e*28, y-21, f*22-9, e*52, y+21, f*22+9, (TINT, ORANGE, SEA)[(y//50+f) % 3], .02) for f in (-1, 1)]
        cyl(s, q(e*166, -452, -20), q(e*166, -80, -20), 25*k, 24*k, 12, HULL, G_); cyl(s, q(e*166, -80, -20), q(e*166, -50, -20), 24*k, 11*k, 12, HULL, G_); cyl(s, q(e*166, -453, -20), q(e*166, -476, -20), 17*k, 15*k, 18, CORE, OFF); cyl(s, q(e*36, -468, 5), q(e*36, -500, 5), 29*k, 26*k, 22, CORE, OFF); [b_(e*92, y, -12, e*146, y+46, 6, ch=.05) for y in (-298, -408)]
    [hbox(s, c, (x-.3, -.9, 0), (x+.3, .9, 1.75), PAINT, WOOD, .02) for x in (-5.4, 3.7)]; box(c, (0, 0, 2.6), (17, 3.6, 1.8)); p = q(166, -290, 12); cyl(s, p, p+UP*1.3, .012, None, 6, PAINT, DRED); box(s, p+UP*1.45, (1.5, .03, .32), PAINT, DRED); T_(s, 'YOU ARE HERE', .17, p+UP*1.45-V((0, .03, 0)), WHT) if not STAR else None
    notice(s, 0, -8, 'TO SCALE', 'MATCHSTICKS USED: 412,000', 'IT HAS A SMALLER ONE INSIDE'); hbox(s, c, (6.6, -5.6, 0), (8.6, -4.6, .9), PAINT, WOOD, .02); [cyl(s, (6.9+.25*i, -5.2, .9), (6.9+.25*i, -5.2, 1.05), .07, None, 10, PAINT, k_) for i, k_ in enumerate((DRED, YEL, SEA, WHT, LILAC, ORANGE))]; cabin.mug(s, 8.3, -5., .9, WHT)
def clocks(s, c):
    hbox(s, c, (-7.5, 2., 0), (7.5, 2.3, 6.4), PAINT, shade(TINT, .6)); q = random.Random(9); n = 0
    for j in range(4):
        for i in range(10):
            x, z, r = -6.7+1.49*i+(j % 2)*.1, 1.1+1.35*j, q.uniform(.38, .6); n += 1; cyl(s, (x, 2.0, z), (x, 1.9, z), r, None, 24, PAINT, q.choice([BRASS, DRED, SEA, WOOD, YEL, BLK])); cyl(s, (x, 1.9, z), (x, 1.88, z), r*.86, None, 24, PAINT, WHT)
            for a, L, w in ((q.uniform(0, 6.28), .5, .03), (q.uniform(0, 6.28), .75, .02)): u = V((math.sin(a), 0, math.cos(a))); obox(s, V((x, 1.875, z))+u*r*L/2, u, V((u.z, 0, -u.x)), V((0, -1, 0)), r*L/2, w, .012, PAINT, BLK)
            [box(s, (x+r*.75*math.sin(a), 1.874, z+r*.75*math.cos(a)), (.03, .01, .03), PAINT, BLK) for a in [math.pi*k/2 for k in range(4)]]
    T_(s, 'SHIP TIME, PROBABLY', .5, (0, 1.98, 5.95), YEL); hbox(s, c, (-1.2, -3.6, 0), (1.2, -2.6, .9), PAINT, WOOD, .02); [cyl(s, (-.8+.4*i, -3.1, .9), (-.8+.4*i, -3.1, .93), .12, None, 14, MECH, BRASS) for i in range(5)]; stool(s, c, 0, -4.4, DRED); notice(s, 4.5, -8, 'CLOCK HOSPITAL', 'THE MAGNETS DID THIS', 'ONE IS RIGHT.  WE LOST TRACK')
def laundry(s, c):
    q = random.Random(4)
    for j in range(4):
        y = -5+3*j; [(cyl(s, (x, y, 0), (x, y, 2.7), .06, None, 8, PAINT, STEEL), box(c, (x, y, 1.3), (.2, .2, 2.6))) for x in (-7.6, 0, 7.6)]; cyl(s, (-7.6, y, 2.6), (7.6, y, 2.6), .012, None, 4, PAINT, WHT)
        x = -7.2
        while x < 6.4:
            w, h = q.choice(((1.9, 1.9), (.7, .9), (.9, .8), (.3, .5), (1.3, 1.6))); k = q.choice([WHT, CREAM, SEA, PINK, YEL, ORANGE, LILAC, DRED])
            if not (x < .15 < x+w+.1 and False): box(s, (x+w/2, y, 2.58-h/2), (w, .035, h), CLOTH, k); [box(s, (x+w*e, y, 2.62), (.03, .06, .12), PAINT, WOOD) for e in (.1, .9)]
            x += w+q.uniform(.12, .4)
    [hbox(s, c, (x-.45, -8.1, 0), (x+.45, -7.5, .55), PAINT, WOOD, .02) for x in (-5, -3.8)]; notice(s, 2, -8, 'WARM AIR, FREE', 'DRY IN NINE MINUTES', 'ALL ZIPS POINT AT THE RING')
Q = [caps(('CAPACITORS', 'FULL.  VERY FULL', 'DO NOT RUB A BALLOON HERE')), band, trafo(('TRANSFORMERS', 'THEY DO NOT TURN INTO ANYTHING', 'STOP ASKING')), spare, chill(('CHILLERS', 'COILS LIKE IT AT MINUS 260', 'SO DO THE ICE LOLLIES')), golf, caps(('MORE CAPACITORS', 'SPARE LIGHTNING', 'SHAKE WELL.  NO.  DO NOT')), tomato, chill(('CHILLERS AGAIN', 'BRING A SCARF', 'THERE IS ONE IN BAY 5')), trafo(('TRANSFORMERS', 'IN: A LOT.  OUT: MORE', 'NOBODY CHECKS THE MATHS'))] if STAR else \
    [chill(('CHILLERS', 'COLDER THAN THE OTHER DRIVE', 'IT IS NOT A CONTEST.  WE WON')), bowling, caps(('CAPACITORS', 'ONE IS A WATER BUTT', 'WE FORGET WHICH')), modelship, trafo(('TRANSFORMERS', 'THE HUM IS FREE', 'REQUESTS AT THE DESK')), clocks, chill(('CHILLERS', 'LUNCH IS IN NUMBER THREE', 'HANDS OFF THE TRIFLE')), laundry, trafo(('TRANSFORMERS', 'WARM ON TOP', 'THE CAT KNOWS')), caps(('CAPACITORS', 'CHARGED WITH NOTHING', 'YET'))]
BY = [y+12.5 for y in RY]; BY = [-414.]+BY[:-1]
for y, fn in zip(BY, Q): FRAME = M.Translation(P3(0, y, F)) @ M.Rotation(A_IN, 4, 'Z'); place(pr, FRAME, fn)
def desk(s, c):                                                                             # the control desk at the door
    hbox(s, c, (-3, -.5, 0), (3, .5, .85), HULL, CREAM, .04); obox(s, V((0, .1, .85)), V((1, 0, 0)), V((0, 1, 0)), UP, 2.95, .35, .1, PAINT, GREY); [display(s, n, (-2.2+1.1*i, .42, 1.42), (1, 0, 0), UP, 1., .62, 5, .03) for i, n in enumerate(('power', 'loop', 'reactor', 'vibes', 'alarms'))]; box(s, (0, .5, 1.42), (5.7, .1, .8), PAINT, BLK); keys(s, (0, -.12, .955), (1, 0, 0), (0, 1, 0), 2.2, .4, 16, 4, .3); cyl(s, (2.4, -.1, .95), (2.4, -.1, 1.05), .16, None, 20, PAINT, DRED); text(s, 'NOT THIS ONE', .08, (2.4, -.38, .957), (1, 0, 0), (0, 1, 0), PAINT, BLK, 2); cabin.mug(s, -2.6, -.2, .95, YEL); stool(s, c, -1, -1.2, SEA); stool(s, c, 1.2, -1.3, SEA); stores.duck(s, 1.6, -.2, .95, .3, 1.6)
place(pr, M.Translation(P3(-17.2, -397.4, W)) @ M.Rotation(A_IN, 4, 'Z'), desk); sign(gal, P3(-16.04, -397.4, W+2.55), IN, 5, .8, [(ONE+' CONTROL', .42, .08), ('ON     ALSO ON', .16, -.27, YEL)], shade(TINT, .5)); [cyl(gal, P3(-16, -397.4+e*2.4, W), P3(-16, -397.4+e*2.4, W+2.95), .05, None, 8, PAINT, STEEL) for e in (-1, 1)]
SOCK += [(f'Light_Bay_{i}', P3((-14, 14)[i % 2], y, -5.)) for i, y in enumerate((-414., -376.5, -339., -301.5, -264., -226.5, -189., -160.))]+[(f'Light_Bay_F{i}', P3(-10.5, y, -26.)) for i, y in enumerate(BY)]+[(f'Light_Room_Way{i}', TM @ V((.3, u, z))) for i, (u, z) in enumerate(((88.5, 3.2), (102, 0.), (122, -4.2), (138.5, -8.2)))]
masts(pr, SOCK, [P3(r, y, z) for r, y, z in ((14, -155.5, F), (-14, -155.5, F), (21.6, -426, W), (-21.5, -156, W), (14, -425, F))], P3(0, -290, F), 5.5)
masts(pr, SOCK, [P3(21.6*e if (e, y) != (1, -316) else 21.2, y, W) for e in (-1, 1) for y in (-408, -350, -316, -284, -250, -212, -176)], lambda p: P3(0, p.y, W), 3.4, tag='Walk')      # along both walkways
import leads; leads.lead(mc, [P3(-17, YB, W-2.4), P3(-17, YB-2., W-2.4), P3(-21.4, YB-8.5, W-2.4), P3(-21.4, -374., W-2.4)], (0, 0, -1), .9)      # jump leads from the energy store, on the ledge under the inboard walkway
UW = halls.HEAT['x1']; leads.lead(mc, [P3(-21.4, -374., W-2.4), P3(-21.4, -376.5, W-2.4), P3(142.4-XC, -381.5, -9.), P3(142.4-XC, -381.5, -4.5), P3(UW+.2-XC, -362-19.5*(UW+.2-77)/65.4, -2-2.5*(UW+.2-77)/65.4)], words=('JUMP LEAD', 'NOBODY WILL EVER READ THIS'))      # up through the edge of the walkway and through the aft pylon to the heat exchanger hall
KA, KB, KC = -21.7, -382.2, -377.5                                                         # its cage on the walkway
for a, b in (((KA, KB), (KA, KC)), ((KA, KC), (-24.05, KC)), ((KA, KB), (-24.05, KB))):
    a, b = P3(*a, W), P3(*b, W); L = (b-a).length; n = round(L/.16); [cyl(gal, a.lerp(b, i/n), a.lerp(b, i/n)+UP*2.1, .035 if i in (0, n) else .012, None, 5, PAINT, YEL if i in (0, n) else STEEL, False) for i in range(n+1)]; [cyl(gal, a+UP*z, b+UP*z, .03, None, 5, PAINT, YEL, False) for z in (.12, 1.1, 2.1)]
box(col, P3((KA-24.1)/2, (KB+KC)/2, W+1.05), (24.1+KA, KC-KB, 2.1)); sign(gal, P3(KA+.05, (KB+KC)/2, W+1.62), P3(1, 0, 0)-P3(0, 0, 0), 2.2, .7, [('190,000 AMPS LIVE HERE', .15, .18), ('DO NOT FEED THE CABLE', .15, -.06, YEL), ('IT WENT UP.  IT IS SHY', .1, -.25)], NAVY)
escape.fit('nacelle', [sh, wy, gal, mc, pr], SOCK, sx)

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
mc.fine = gal.fine = pr.fine = wy.fine = (0, 0); sh.fine = (22, 6); root = add('NacelleDrive'+SIDE, None); obs = [add(s.name+'_'+SIDE, mesh(s), root) for s in (sh, wy, gal, mc, pr)]; made = []; seen = {}
for n, s, m in ITEMS: seen.setdefault(id(s), mesh(s)); made.append(add(n+'_'+SIDE, seen[id(s)], root, m))
for n, p in SOCK: add(f'Socket_{n}_{SIDE}', None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; lo = SIDE.lower(); vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, made, 8, 32, .38)
print('tris', {o.name: len(o.data.polygons) for o in vis if o.data and len(o.data.polygons) > 2000}, 'nodes', len(vis), 'lights', len(SOCK)); export(f'{OUT}/interior_nacelle_{lo}.glb', vis, export_tangents=True)
croot = add('NacelleCollisionRoot'+SIDE, None); cs = [croot, add('NacelleCollision'+SIDE, mesh(col, True), croot)]; export(f'{OUT}/interior_nacelle_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
a, b = sorted((sx*(H['u0']+.2), sx*(XC+24.1))); json.dump(dict(name='nacelle_'+lo, label='Nacelle drive, '+('starboard' if STAR else 'port'), file=f'interior_nacelle_{lo}.glb', collider=f'interior_nacelle_{lo}_collider.glb', min=[a, F, -YB], max=[b, 4.2, -YA], lights=[]), open(f'{OUT}/hall_nacelle_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .06, .065, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 2600 if 'Bay' in n else 160; l.color = (1, .92, .8); l.shadow_soft_size = .5; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    VW = {'long': (P3(-19, -425, W+1.7), P3(-6, -340, -14), 14), 'bridge': (P3(1.5, -390, W+1.7), P3(0, -330, -19), 14), 'desk': (P3(-22.5, -390.6, W+1.7), P3(-14, -400, W+.6), 16), 'fore': (P3(-12, -185, W+1.7), P3(2, -153, -18), 14), 'aft': (P3(-14, -389, W+1.9), P3(0, -428, -18), 14), 'under': (P3(0, -300, F+1.7), P3(0, -250, F+3), 14)}
    VW.update({'cabin': (P3(107.5-XC, -376.2, -2.3), P3(102.1-XC, -376.6, -2.7), 16)}); VW.update({'cage': (P3(-17.2, -375.4, W+1.7), P3(-22.8, -380.4, W+1.3), 15), 'hole': (P3(-15, -372, W-1.9), P3(-22.4, -379, W-1.), 15)}); VW.update({f'p{i}': (TM @ V((.6, u, z+1.7)), TM @ V((-.4, t, q)), 14) for i, (u, z, t, q) in enumerate(((85.2, 0, 96, -1), (96.4, -4, 110, -3.6), (115.5, -8, 132, -8), (140.5, -12, 128, -7)))}); VW.update({f'f{i}': (P3(-13.6, y-6.5, F+2.6), P3(0, y+1, F+2.2), 14) for i, y in enumerate(BY)}); VW.update(escape.VIEWS)
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = V(p), V(t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/nc_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
