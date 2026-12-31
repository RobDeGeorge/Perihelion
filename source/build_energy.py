"""Energy store of the jump drive in the nose of one nacelle: eight flywheels of 300 t in closed armoured bays on two levels, blow-out panels to space behind them, and a hall 28 m high in front, where a round screen shows each wheel. SIDE=S or P.
Reached from the nacelle drive hall on decks 26 and 32. Same origin, axes and deck grid as the shell. Writes interior_energy_<s|p>.glb, its collider and hall_energy_<s|p>.json.
usage: SIDE=S python build_energy.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import os, halls, cabin, stores, eva, leads, hall_out
SIDE = os.environ.get('SIDE', 'S'); sx = 1 if SIDE == 'S' else -1; STAR = sx > 0; H = halls.ENERGY; XC, HF, YA, YB, F, C, FR, WL, BAY_, SL, RW = (H[k] for k in ('x', 'half', 'y0', 'y1', 'z0', 'z1', 'front', 'wall', 'bay', 'slab', 'R')); ZG, ZT = H['levels']; CR, CY, CZ = H['corner']; W0, W1, W2, W3 = H['well']; L0, L1, M0, M1, SA, SB = H['stair']; pi = math.pi
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); COPPER = (.72, .30, .12); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.80, .32, .38); SKYB = (.12, .32, .50); LILAC = (.46, .32, .62); FUR = (.74, .44, .17); CARBON = (.07, .07, .08)
TINT = (.10, .34, .36) if STAR else (.40, .30, .58); ARC, S0_, S1_, S2_, S3_, S4_ = 40, 41, 42, 43, 44, 45
MATS[ARC] = mk('StoreGlow', None, (0, 0, 0), 1, 0, (.25, .85, 1) if STAR else (.75, .45, 1), 6); 
for k, (n, e, p) in enumerate((('Back', (.02, .10, .12), .5), ('Ring', (.08, .27, .32), .5), ('Metal', (.55, .62, .66), .7), ('Bright', (1., .62, .12), 1.3), ('White', (.9, .95, 1.), 1.2))): MATS[S0_+k] = mk('StoreScreen'+n, None, (0, 0, 0), .4, 0, e, p)
sh, mc, wk, pr = [Sec('Energy_'+n) for n in ('Shell', 'Machine', 'Works', 'Props')]; ITEMS = []; SOCK = []; R.seed(211 if STAR else 212)
XV, YV = V((1, 0, 0)), V((0, 1, 0)); IN, OUT_ = XV*-sx, XV*sx; A_IN = -sx*pi/2; P3 = lambda r, y, z: V((sx*(XC+r), y, z)); _ob = obox
def obox(*a, **k): _ob(*(a if len(a) > 8 else (*a, HULL, OFF)), **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def bx(s, x0, y0, z0, x1, y1, z1, mat=HULL, c=GREY, ch=0., coll=True): solid(s, P3(x0, y0, z0), P3(x1, y1, z1), mat, c, ch, coll)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n); obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def put(r, y, z, a, fn, s=None): place(s or pr, M.Translation(P3(r, y, z)) @ M.Rotation(a, 4, 'Z'), fn)
AXIS = M.Rotation(-sx*pi/2, 4, 'Y')                                                        # turns a shape that stands upright so that its top points inboard

# ================================================================== SHELL
g = lambda c, a=.9, b=1.06: shade(c, R.uniform(a, b))
def wall(at, us, zs, n, holes=(), coll=True):
    """wall in panels; us along, zs up, holes (u0, u1, z0, z1)"""
    for u0, u1 in zip(us, us[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            if any(a < (u0+u1)/2 < b and p < (z0+z1)/2 < q for a, b, p, q in holes): continue
            m, c = (PAINT, TINT) if z1-z0 < 1.3 else (HULL, OFF if z0 > -13 else CREAM if z0 > -25 else (.50, .50, .53)); fc(sh, [at(u0, z0), at(u1, z0), at(u1, z1), at(u0, z1)], n, m, g(c), coll)
ZS = [F, F+1.1, -30.4, -25.2, -24., -20, CZ, -13.2, ZT, C]; US = lambda a, b, n: [lerp(a, b, i/n) for i in range(n+1)]
wall(lambda u, z: P3(-HF, u, z), [YA, CY, *US(CY, YB, 11)[1:]], ZS, OUT_, [(YA, CY, CZ, C)])
wall(lambda u, z: P3(u, YA, z), US(-HF, FR, 5), ZS, YV); wall(lambda u, z: P3(u, YB, z), US(-HF, FR, 5), ZS, -YV)
wall(lambda u, z: P3(FR, u, z), US(YA, YB, 12), [ZT, C], IN); wall(lambda u, z: P3(u, YA, z), [CR, -HF], ZS[6:], YV); wall(lambda u, z: P3(u, CY, z), [CR, -HF], ZS[6:], -YV); wall(lambda u, z: P3(CR, u, z), US(YA, CY, 2), ZS[6:], OUT_)
for r0, r1, y0, y1, z, n in [(a, b, c, d, z, UP if z == F else -UP) for z in (F, C) for a, b in zip(US(-HF, FR, 5), US(-HF, FR, 5)[1:]) for c, d in zip(US(YA, YB, 14), US(YA, YB, 14)[1:])]+[(CR, -HF, YA, CY, CZ, UP), (CR, -HF, YA, CY, C, -UP)]:
    fc(sh, [P3(r0, y0, z), P3(r1, y0, z), P3(r1, y1, z), P3(r0, y1, z)], n, FLOOR if n.z > 0 else HULL, g((.58, .60, .64) if n.z > 0 else (.26, .27, .30)), True)
for y in US(CY, YB, 6)[:-1]:                                                               # frames of the inboard wall, and lamps
    bx(sh, -HF, y-.2, F, -HF+.35, y+.2, C, HULL, GREY)
    for z in (-31.5, -19.6): bx(sh, -HF+.35, y-.07, z-1.4, -HF+.39, y+.07, z+1.4, BAY, OFF, 0, False)
for y in US(YA+3, YB-3, 8):
    bx(sh, -HF, y-.18, C-.7, FR, y+.18, C, HULL, GREY, 0, False)
for y in US(YA+5.9, YB-5.9, 7):
    for r in (-11, 1.4): bx(sh, r-.35, y-1.5, C-.22, r+.35, y+1.5, C, HULL, BLK, 0, False); bx(sh, r-.28, y-1.4, C-.25, r+.28, y+1.4, C-.2, WHITE, OFF, 0, False)
for r, z in H['ways']:                                                                     # the two ways in, through 3 m of wall
    a, b = r-.96, r+.96; y0, y1 = WL, YA
    for p, n, m, c in (([(a, y0, z), (b, y0, z), (b, y1, z), (a, y1, z)], UP, FLOOR, STEEL), ([(a, y0, z+2.6), (b, y0, z+2.6), (b, y1, z+2.6), (a, y1, z+2.6)], -UP, HULL, GREY), ([(a, y0, z), (a, y1, z), (a, y1, z+2.6), (a, y0, z+2.6)], OUT_, HULL, CREAM), ([(b, y0, z), (b, y1, z), (b, y1, z+2.6), (b, y0, z+2.6)], IN, PAINT, TINT)): fc(sh, [P3(*q) for q in p], n, m, c, True)
    bx(sh, r-.15, y0+.6, z+2.54, r+.15, y1-.6, z+2.6, WHITE, OFF, 0, False); print('door cut', [hall_out.escape.cut(s, hall_out.escape.frame(P3(r, YA, z), (0, 1)), (-.955, -.4, .012), (.955, .8, 2.595)) for s in (sh, col)])
    sign(sh, P3(a, (y0+y1)/2, z+1.6), OUT_, 2.3, .8, [('ENERGY STORE', .22, .18), ('HALF A JUMP LIVES HERE', .11, -.08, YEL), ('THE OTHER HALF IS OVER THERE', .11, -.25)], NAVY, WHT, .02)
    sign(sh, P3(b, (y0+y1)/2, z+1.6), IN, 2.3, .95, [('NOBODY INSIDE', .2, .24, YEL), ('WHILE A WHEEL TURNS FAST', .12, .02), ('THE DOOR KNOWS.  IT ASKS THE WHEEL', .085, -.17), ('LOCKED ABOVE A TENTH OF FULL SPEED', .085, -.34, YEL)], DRED, WHT, .02)

# ================================================================== THE BAYS AND THEIR WHEELS
NAMES = ('NIGEL', 'DIZZY', 'KEITH', 'TWIRL', 'WHIZZ', 'GIDDY', 'SPIN DOCTOR', 'AUNTIE JOAN') if STAR else ('COTTON', 'WOOL', 'DELICATES', 'SPIN ONLY', 'ALSO SPIN', 'STILL SPIN', 'MORE SPIN', 'NOT A DRYER')
SUBS = ('HAS NEVER STOPPED', 'DO NOT WATCH FOR LONG', 'WOBBLES ON MONDAYS', 'TURNS LEFT', 'TURNS RIGHT, PROUDLY', 'WAVE BACK', 'EVERY STORY HAS A SPIN', 'KNITS WHILE TURNING') if STAR else ('40 DEGREES.  30,000 REVS', 'SHRINKS SHIPS', 'IT IS NOT', 'NO WATER.  NO SOAP', 'SAME AS SPIN', 'SEE SPIN', 'ASK SPIN', 'STOP ASKING')
GOLD = (.80, .55, .10); AW, RM, RC_ = H['wall_'], H['mid'], 2.                       # armour of the bays: steel skin 10 mm, PBO fibre 2,050, ceramic felt 80, steel 60 towards the wheel; middle of a wheel; corners of a bay
LAY = [(.01, HULL, STEEL)]+[(2.05/8, CLOTH, shade(GOLD, (1., .82)[i % 2])) for i in range(8)]+[(.08, CLOTH, WHT), (.06, HULL, STEEL)]
SK, ZS_ = .78, 6.85; PR = 3.3*SK; YB_ = H['bays']; EDGE = [YA]+[(a+b)/2 for a, b in zip(YB_, YB_[1:])]+[YB]; UP_X = AXIS @ UP
def ring3(s, yc, zc, r, prof, n, mat, c, smooth=False): old = s.M; s.mat(M.Translation(P3(r, yc, zc)) @ AXIS); lathe(s, (0, 0, 0), prof, n, mat, c, smooth); s.mat(old)
def plug(k, y, z0):
    """door for people into a bay: a stepped plug of 9.5 t through the armour, sheet A-299B. It stays shut here; six bolts hold it against a blast"""
    _, sill, w1, h1, w0, h0 = halls.ENERGY['plug']; a, b, z1, z2 = y-w1/2, y+w1/2, z0+sill, z0+sill+h1; q = NAMES[k]
    for ya, yb, za, zb in ((a-.14, a, z1-.14, z2+.14), (b, b+.14, z1-.14, z2+.14), (a, b, z2, z2+.14), (a, b, z1-.14, z1)): bx(mc, FR-.10, ya, za, FR, yb, zb, HULL, YEL, 0, False)
    bx(mc, FR-.012, a, z1, FR, b, z2, MECH, BLK, 0, False); bx(mc, FR-.07, a+.025, z1+.025, FR-.01, b-.025, z2-.025, HULL, shade(CREAM, .95), .02)      # joint all round, face of the plug
    for za in (z1+.35, z1+1.2, z1+2.05):
        for e in (-1, 1): bx(mc, FR-.20, y+e*(w1/2+.07)-.14, za-.11, FR-.07, y+e*(w1/2+.07)+.14, za+.11, MECH, GUN, .02, False); cyl(mc, P3(FR-.14, y+e*.30, za), P3(FR-.14, y+e*(w1/2+.10), za), .05, None, 12, MECH, STEEL)
        bx(mc, FR-.11, y-.34, za-.05, FR-.07, y+.34, za+.05, HULL, STEEL, .01, False)
    o = P3(FR-.07, y, z1+1.62); ring3(mc, y, z1+1.62, FR-.07, [(.24, .10), (.24, .15), (.19, .15), (.19, .10), (.24, .10)], 24, PAINT, DRED); cyl(mc, o, o+IN*.13, .05, None, 12, MECH, GUN); [obox(mc, o+IN*.125, V((0, math.cos(t), math.sin(t))), V((0, -math.sin(t), math.cos(t))), IN, .20, .015, .015, MECH, STEEL) for t in (0, pi/3, 2*pi/3)]
    rt = UP.cross(IN); f = lambda dz: P3(FR-.074, y, z1+dz)
    for t, s_, dz, c in ((f'PLUG {k+1}   9.5 T', .10, 2.20, NAVY), ('ONLY WHEN '+q+' IS ASLEEP', .062, .92, DRED), ('AND HIS BEARINGS ARE LOCKED', .05, .80, NAVY), ('IT IS NOT STUCK.  IT IS HEAVY', .045, .16, NAVY)): text(mc, t, min(s_, 1.0/len(t)*1.5), f(dz), rt, UP, PAINT, c, 2)
    for i, m in enumerate((RED, GREEN)): cyl(mc, P3(FR, b+.34, z1+1.35-.22*i), P3(FR-.07, b+.34, z1+1.35-.22*i), .06, None, 12, m if i == 0 else MECH, GUN)
    n = 6; x = lambda i: FR-1.65+.275*i                                                     # six steps up to the sill, and rails
    for i in range(n): bx(wk, x(i), a+.05, z0+sill*(i+1)/n-.04, x(i+1)+.02, b-.05, z0+sill*(i+1)/n, FLOOR, STEEL); bx(wk, x(i)-.004, a+.05, z0+sill*(i+1)/n-.04, x(i), b-.05, z0+sill*(i+1)/n, PAINT, YEL, 0, False)
    for e in (a+.03, b-.03): fc(wk, [P3(x(0), e, z0), P3(FR-.1, e, z0), P3(FR-.1, e, z0+sill-.04), P3(x(0), e, z0+.14)], YV*(1 if e > y else -1), HULL, GREY, True); fc(wk, [P3(x(0), e, z0), P3(FR-.1, e, z0), P3(FR-.1, e, z0+sill-.04), P3(x(0), e, z0+.14)], YV*(-1 if e > y else 1), HULL, GREY, True); cyl(wk, P3(x(0), e, z0), P3(x(0), e, z0+1.12), .025, None, 8, PAINT, YEL); cyl(wk, P3(x(0), e, z0+1.12), P3(FR-.25, e, z0+sill+.95), .025, None, 8, PAINT, YEL)
    c = y-1.7; bx(mc, FR-1.35, c-.6, z0+.16, FR-.12, c+.6, z0+.62, HULL, ORANGE, .03)       # carriage that carries the plug out and aside, on rails in the floor
    for r in (FR-1.2, FR-.27):
        for e in (-.45, .45): cyl(mc, P3(r, c+e, z0+.09)-XV*.05, P3(r, c+e, z0+.09)+XV*.05, .09, None, 14, MECH, STEEL)
        bx(mc, r-.035, c-.75, z0+.002, r+.035, y+.55, z0+.014, MECH, STEEL, 0, False)
    for e in (-.4, .4): cyl(mc, P3(FR-.7, c+e, z0+.62), P3(FR-.7, c+e, z0+.98), .09, None, 12, MECH, STEEL); bx(mc, FR-1.1, c+e-.10, z0+.98, FR-.3, c+e+.10, z0+1.04, MECH, GUN, .01, False)
    text(mc, 'PLUG TAXI', .15, P3(FR-1.353, c, z0+.40), rt, UP, PAINT, NAVY, 2); r = FR+AW   # inside of the bay
    for ya, yb, za, zb in ((y-w0/2-.1, y-w0/2, z1, z1+h0+.1), (y+w0/2, y+w0/2+.1, z1, z1+h0+.1), (y-w0/2, y+w0/2, z1+h0, z1+h0+.1)): bx(mc, r, ya, za, r+.05, yb, zb, HULL, YEL, 0, False)
    bx(mc, r, y-w0/2, z1, r+.02, y+w0/2, z1+h0, HULL, STEEL, 0, False); bx(mc, r, y+.72, z1+1.1, r+.10, y+.88, z1+1.4, PAINT, DRED, .01, False); cyl(mc, P3(r+.1, y+.8, z1+1.75), P3(r, y+.8, z1+1.75), .07, None, 12, RED); text(mc, 'PULL: IT STAYS OPEN', .07, P3(r+.055, y+.95, z1+1.52), UP.cross(OUT_), UP, PAINT, WHT, 2)
def rotor(k):
    s = proto(f'Wheel{k}'); s.mat(AXIS); cs = ((TINT, YEL), (DRED, WHT), (SKYB, ORANGE), (GO, CREAM))[k % 4]
    lathe(s, (0, 0, 0), [(2.6, -2.25), (RW, -2.25), (RW, 2.25), (2.6, 2.25)], 48, MECH, CARBON, False); lathe(s, (0, 0, 0), [(2.6, 2.25), (2.6, -2.25)], 48, MECH, COPPER, True); lathe(s, (0, 0, 0), [(.8, -2.6), (.8, 2.7), (.55, 2.9), (.55, 3.65), (0, 3.7)], 24, MECH, STEEL); lathe(s, (0, 0, 0), [(0, -4.2), (.55, -4.2), (.55, -2.6)], 24, MECH, STEEL)
    for i in range(6):                                                                     # spokes, and bright curls on the ring so that the turning can be seen
        a = pi*i/3; u, v = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); obox(s, u*1.7+V((0, 0, 1.2)), u, v, UP, .95, .28, .5, HULL, shade(OFF, .8)); obox(s, u*1.7-V((0, 0, 1.7)), u, v, UP, .95, .28, .5, HULL, shade(OFF, .8)); m = 6
        for j in range(m):
            q = [(lerp(2.7, RW-.1, t/m), a+.5*(t/m)**1.5+w) for t, w in ((j, 0), (j+1, 0), (j+1, .34), (j, .34))]; fc(s, [(r*math.cos(b), r*math.sin(b), 2.262) for r, b in q], UP, PAINT, cs[i % 2])
    s.mat(M()); return s
def picture(k):
    """what the screen shows of a wheel, 0.7 of its size; it turns, the wheel itself stands still while people are in the hall"""
    s = proto(f'Picture{k}'); s.mat(AXIS); P_ = lambda r, a, z: V((r*math.cos(a), r*math.sin(a), z)); N = 48; ang = lambda i, n=N: 2*pi*i/n
    def band(r0, r1, a0, a1, z, m, n=1):
        for i in range(n): a, b = lerp(a0, a1, i/n), lerp(a0, a1, (i+1)/n); fc(s, [P_(r0, a, z), P_(r1, a, z), P_(r1, b, z), P_(r0, b, z)], UP, m, OFF)
    band(1.85, 3.08, 0, 2*pi, 0, S1_, N); band(1.78, 1.85, 0, 2*pi, 0, S3_, N); band(0, .55, 0, 2*pi, .012, S2_, 24) if False else [fc(s, [P_(0, 0, .012), P_(.55, ang(i, 24), .012), P_(.55, ang(i+1, 24), .012)], UP, S2_, OFF) for i in range(24)]
    for i in range(6):
        a = pi*i/3; w = .2; u, v = V((math.cos(a), math.sin(a), 0)), V((-math.sin(a), math.cos(a), 0)); q = V((0, 0, .006)); fc(s, [u*.5-v*w+q, u*1.8-v*w+q, u*1.8+v*w+q, u*.5+v*w+q], UP, S2_, OFF); m = 6
        for j in range(m): fc(s, [P_(lerp(1.9, 3.02, t/m), a+.5*(t/m)**1.5+w_, .008) for t, w_ in ((j, 0), (j+1, 0), (j+1, .34), (j, .34))], UP, (S3_, S4_)[i % 2], OFF)
    if not STAR:                                                                           # what people put in
        for i in range(9): a, r = 2*pi*i/9+.3, 1.2+.28*(i % 3); c = P_(r, a, .016+.001*i); fc(s, [c+V((.3*math.cos(ang(j, 10)+0), .2*math.sin(ang(j, 10)), 0)) for j in range(10)], UP, (S4_, S3_)[(i+k) % 2], OFF)
    elif k == 5: fc(s, [V((x, y, .018)) for x, y in ((-.55, .75), (.55, .75), (.55, 1.65), (-.55, 1.65))], UP, S4_, OFF); text(s, 'HELLO', .26, (0, 1.2, .024), XV, YV, PAINT, DRED, 2)
    elif k == 2: [fc(s, [V((x, y, .02)) for x, y in q], UP, m_, OFF) for q, m_ in ((((-.32, -.4), (.32, -.4), (.24, .1), (-.24, .1)), S1_), (((-.2, .1), (.2, .1), (.2, .34), (-.2, .34)), S4_), (((-.26, .34), (.26, .34), (0, .95)), S3_))]
    s.mat(M()); return s
for l, z0 in enumerate((F, ZG)):
    zc = z0+6.; zs = z0+ZS_                                                               # middle of the wheels, and of the pictures of them: these sit higher, over the plug doors
    for b, yc in enumerate(YB_):
        k = 4*l+b; y0, y1 = EDGE[b], EDGE[b+1]; cor = [math.atan2(z-zs, y-yc) for y in (y0, y1) for z in (z0, z0+12)]; an = sorted([2*pi*i/36-pi for i in range(36)]+cor)
        def rim(a):
            c, s_ = math.cos(a), math.sin(a); t = min([(y1-yc)/c if c > 1e-9 else (y0-yc)/c if c < -1e-9 else 1e9, (z0+12-zs)/s_ if s_ > 1e-9 else (z0-zs)/s_ if s_ < -1e-9 else 1e9]); return yc+c*t, zs+s_*t
        for a0, a1 in zip(an, an[1:]+[an[0]+2*pi]):                                        # face of the armour, with the round port in it
            if a1-a0 < 1e-6: continue
            q = lambda a, r: (yc+r*math.cos(a), zs+r*math.sin(a)); (ya, za), (yb, zb), (yp, zp), (yq, zq) = q(a0, PR), q(a1, PR), rim(a1), rim(a0); fc(sh, [P3(FR, ya, za), P3(FR, yb, zb), P3(FR, yp, zp), P3(FR, yq, zq)], IN, HULL, shade(CREAM if l else (.50, .50, .53), .9))
        fc(col, [P3(FR, y0, z0), P3(FR, y1, z0), P3(FR, y1, z0+12), P3(FR, y0, z0+12)], IN, HULL, OFF)
        a, d, e, h = yc-BAY_, yc+BAY_, z0+SL, z0+12-SL; r0, r1 = FR+AW, HF-.1               # inside of the bay, round in the corners so that the fibre runs round without a kink
        ro_ = [(y_+RC_*math.cos(t), z_+RC_*math.sin(t)) for y_, z_, t0 in ((d-RC_, h-RC_, 0), (a+RC_, h-RC_, pi/2), (a+RC_, e+RC_, pi), (d-RC_, e+RC_, 1.5*pi)) for t in [t0+pi/2*i/6 for i in range(7)]]
        for (ya, za), (yb, zb) in zip(ro_, ro_[1:]+ro_[:1]): n = V((0, za-zb, yb-ya)).normalized(); fc(sh, [P3(r0, ya, za), P3(r1, ya, za), P3(r1, yb, zb), P3(r0, yb, zb)], n, HULL, shade((.40, .41, .44), 1-.2*n.z*(n.z > 0))); fc(sh, [P3(r1, ya, za), P3(r1, yb, zb), P3(r1, yc, zc)], IN, HULL, DRED)
        for i in range(6): bx(sh, r1-.06, a+2.05+.98*i, e+.05, r1-.02, a+2.5+.98*i, e+.6, PAINT, YEL, 0, False)
        sign(sh, P3(r1-.02, yc, h-1.1), IN, 7, 1.2, [('THIS SIDE GOES FIRST', .7, 0, WHT)], DRED)
        for t in (-1, 1): bx(sh, r0+.1, yc+t*(BAY_-.08)-.05, zc-2.3, r0+.4, yc+t*(BAY_-.08)+.05, zc+2.3, WHITE, OFF, 0, False)
        ring3(mc, yc, zs, FR, [(4.05*SK, 0), (4.05*SK, .3), (3.8*SK, .5), (3.45*SK, .5), (PR, .3), (PR, 0)], 48, HULL, TINT); ring3(mc, yc, zs, FR, [(3.72*SK, .505), (3.62*SK, .505)], 48, ARC, OFF); ring3(mc, yc, zs, FR, [(PR, .12), (0, .12)], 48, S0_, OFF)
        n_ = IN; rt = UP.cross(n_); o_ = P3(FR-.19, yc, zs); live = ('REPLAY', 'REPLAY', 'REPLAY', 'ALSO REPLAY')[k % 4]      # words of the camera, over the picture
        for t, z, x_, dz, m_ in ((f'CAMERA {k+1}', .24, 0, 2.62, S4_), (live, .3, 0, -2.42, S3_), ('THE REAL ONE IS ASLEEP', .15, 0, -2.78, S4_)): z, dz = z*SK, dz*SK; w_ = len(t)*z*.36+.12; obox(mc, o_+rt*x_+UP*(dz+z*.36-.02), rt, UP, n_, w_, z*.62, .015, PAINT, BLK); text(mc, t, z, o_+rt*x_+UP*dz+n_*.02, rt, UP, m_, OFF, 2)
        ITEMS.append((f'Spin_X_{(1 if b % 2 else -1)*(1 if l else -1)*(9+k)}_Picture{k}', picture(k), M.Translation(P3(FR-.15, yc, zs)) @ M.Scale(SK, 4)))
        cy_ = yc+4.75; cz_ = zc+3.6; cyl(mc, P3(FR, cy_, cz_), P3(FR-.12, cy_, cz_), .36, None, 20, HULL, ORANGE); cyl(mc, P3(FR-.12, cy_, cz_), P3(FR-.62, cy_, cz_), .17, None, 16, MECH, GUN); bx(mc, FR-1., cy_-.24, cz_-.2, FR-.6, cy_+.24, cz_+.2, PAINT, WHT, .03, False); cyl(mc, P3(FR-.8, cy_, cz_-.2), P3(FR-.8, cy_-.5, cz_-.9), .03, None, 6, PAINT, BLK)      # camera on a bent hole of 0.30 m through the armour; its inner end
        cyl(mc, P3(FR+AW, yc+3.9, zc+2.2), P3(FR+AW+.06, yc+3.9, zc+2.2), .22, None, 16, HULL, ORANGE)
        for i in range(24): t = 2*pi*(i+.5)/24; o = P3(FR, yc+3.92*SK*math.cos(t), zs+3.92*SK*math.sin(t)); cyl(mc, o+IN*.3, o+IN*.46, .1, None, 6, MECH, STEEL, False)
        for i in (-1, 1): bx(mc, FR-.7, yc-3.9*SK, zs+i*1.2-.3, FR, yc-4.45*SK, zs+i*1.2+.3, MECH, GUN, .05, False)                    # hinges and the bolt
        bx(mc, FR-.75, yc+3.6*SK, zs-.4, FR-.1, yc+4.5*SK, zs+.4, PAINT, YEL, .06, False); bx(mc, FR-.95, yc+3.9*SK, zs-.1, FR-.7, yc+4.2*SK, zs+.95, PAINT, DRED, .04, False)
        w = rotor(k); ITEMS.append((f'Wheel{k}', w, M.Translation(P3(RM, yc, zc))))
        out_ = lambda q: [(y_+(RC_-q)*math.cos(t), z_+(RC_-q)*math.sin(t)) for y_, z_, t0 in ((d-RC_, h-RC_, 0), (a+RC_, h-RC_, pi/2), (a+RC_, e+RC_, pi), (d-RC_, e+RC_, 1.5*pi)) for t in [t0+pi/2*i/4 for i in range(5)]]; o0, o1 = out_(.02), out_(.42)      # cage FW1 of each wheel, sheet S-142, solids in cad/equipment/flywheel.py
        for r in (5.75, 13.05):
            for i in range(20):
                p0, p1, q0, q1 = o0[i], o0[(i+1) % 20], o1[i], o1[(i+1) % 20]; n = V((0, yc-(q0[0]+q1[0])/2, zc-(q0[1]+q1[1])/2)); fc(mc, [P3(r, *q0), P3(r, *q1), P3(r+.6, *q1), P3(r+.6, *q0)], n, HULL, ORANGE); [fc(mc, [P3(x, *p0), P3(x, *p1), P3(x, *q1), P3(x, *q0)], n, HULL, ORANGE) for x, n in ((r, IN), (r+.6, OUT_))]
            ring3(mc, yc, zc, r+.6, [(1.04, 0), (1.04, .6), (.62, .6), (.62, 0)], 8, HULL, COPPER)
            for i in range(4): L_ = (BAY_ if i % 2 == 0 else 6-SL)-.42; u = V((0, math.cos(i*pi/2), math.sin(i*pi/2))); cyl(mc, P3(r+.3, yc, zc)+u*1.0, P3(r+.3, yc, zc)+u*L_, .203, None, 14, HULL, ORANGE)
        cd = math.hypot(BAY_-RC_, 6-SL-RC_); cy, cz = (BAY_-RC_)/cd, (6-SL-RC_)/cd; cd += RC_-.285
        for i in (-1, 1):
            for j in (-1, 1): u = V((0, i*cy, j*cz)); obox(mc, P3(9.7, yc, zc)+u*cd, XV, u.cross(XV).normalized(), u, 3.35, .225, .225, HULL, ORANGE)      # corner beams between the two rings
        for r in (RM-2.28, RM+2.48): ring3(mc, yc, zc, r, [(RW, 0), (RW, .2), (2.65, .2), (2.65, 0), (RW, 0)], 36, MECH, COPPER)      # discs of the motor
        b % 2 or sign(mc, P3(FR, yc+5.975, z0+10.6), IN, 3.4, .62, [('THEY TURN AGAINST EACH OTHER', .15, .12), ('IT IS NOT PERSONAL', .13, -.13, YEL)], TINT, WHT, .03)
        plug(k, yc+halls.ENERGY['plug'][0], z0)
        yd = yc-5.; sign(wk, P3(FR, yd, z0+3.0), IN, 1.75, 1.15, [(NAMES[k], .30, .3), (f'WHEEL {k+1}   300 TONNES', .12, .02, YEL), (SUBS[k], .12, -.2), ('WALL BEHIND THE SCREEN: 2.2 M', .1, -.42, YEL)], TINT)
        bx(wk, FR-.32, yd-.7, z0+.9, FR, yd+.7, z0+2.2, PAINT, CREAM, .04); bx(wk, FR-.345, yd-.55, z0+1.45, FR-.315, yd+.15, z0+2.05, (SCREEN, SCREEN2)[k % 2], OFF, 0, False)
        for i in range(4): o = P3(FR-.32, yd+.42, z0+2.02-.15*i); cyl(wk, o, o+IN*.04, .05, None, 12, (GREEN, WHITE, ARC, GREEN)[i], OFF)
        o = P3(FR-.32, yd, z0+1.2); cyl(wk, o, o+IN*.06, .17, None, 20, MECH, STEEL); obox(wk, o+IN*.06, YV, UP, IN, .03, .15, .05, PAINT, DRED); text(wk, ('MORE', 'STOP', 'HUM', 'WASH')[k % 4], .1, P3(FR-.335, yd-.42*sx, z0+1.2), UP.cross(IN), UP, PAINT, NAVY, 2)
    leads.duct(mc, [P3(1.5, YB-.6, z0+11.2), P3(1.5, H['switch'][1], z0+11.2)], .42, False, 9., ('JUMP LEADS', '190,000 AMPERES')) if l == 0 else None
    for yc in YB_: bx(mc, 1.1, yc-.3, z0+10.1, FR, yc+.3, z0+10.8, MECH, COPPER, .04, False) if l == 0 else None
GR, GY = H['switch']; BAR = ('TO THE SWITCH', '190,000 AMPERES')
leads.duct(mc, [P3(1.5, YB-.6, ZT-.8), P3(1.5, GY, ZT-.8), P3(1.5, GY, F+1.8), P3(GR+1.95, GY, F+1.8)], .42, True, 9., BAR)
leads.lead(mc, [P3(GR-1., GY, F+2.95), P3(GR-1., GY, ZT-2.4), P3(-17, GY, ZT-2.4), P3(-17, YA-2.9, ZT-2.4)], (0, -1, 0), GY-YA)
put(GR, GY, F, pi, lambda s, c: leads.switch(s, c, 'SWITCH ROOM ONE', -sx*.8, 1, sx), mc)
for yc in YB_: bx(mc, 1.1, yc-.3, ZG+9.6, FR, yc+.3, ZG+10.9, MECH, COPPER, .04, False)

# ================================================================== GALLERIES AND STAIRS
def deck(r0, y0, r1, y1, z, t=.3):
    bx(wk, r0, y0, z-t, r1, y1, z, HULL, GREY); n, m = max(1, round((r1-r0)/3)), max(1, round((y1-y0)/4))
    for i in range(n):
        for j in range(m): fc(wk, [P3(lerp(r0, r1, a/n), lerp(y0, y1, b/m), z+.006) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))], UP, FLOOR, g(STEEL, 1., 1.15))
def rl(r0, y0, r1, y1, z): rail(wk, P3(r0, y0, z), P3(r1, y1, z))
for z in (ZG, ZT):
    deck(-HF, YA, W0, YB, z); deck(W0, YA, W1, W2, z); deck(W0, W3, W1, YB, z); deck(W1, YA, FR, YB, z); l0, l1 = (SB, SB+1.6) if z == ZG else (SA-1.6, SA)
    rl(W0, W2, W1, W2, z); rl(W0, W3, W1, W3, z); rl(W1, W2, W1, W3, z); rl(W0, W2, W0, l0, z); rl(W0, l1, W0, W3, z)
    for y in US(W2, W3, 14): bx(wk, .02, y-.35, z+.01, .3, y+.05, z+.016, PAINT, DRED, 0, False)
    for y in US(YA+4, YB-4, 6): cyl(wk, P3(-HF, y, z-4), P3(W0-.4, y, z-.3), .14, None, 8, PAINT, TINT)
deck(CR, YA, -HF, CY, ZT)
for z in (F, ZG, ZT):                                                                      # keep off
    for i in range(44): bx(wk, -.12 if z == F else .42, YA+4+i, z+.008, .0 if z == F else .54, YA+4.6+i, z+.014, PAINT, (DRED, YEL)[i % 2], 0, False)
    for y in (-137.2, -112.8): text(wk, 'KEEP BEHIND THE LINE WHILE THEY SPIN', .26, P3(.95, y, z+.018), YV*-sx if sx > 0 else YV, OUT_, PAINT, YEL, 2)
JK = [('DECK 31', 'UP.  LIKE THE BILLS'), ('DECK 30', 'LEGS ARE ENERGY STORES TOO'), None, ('DECK 28', 'STILL SPINNING'), ('DECK 27', 'SO ARE YOU'), None]
for i in range(6):
    z0, z1 = F+4.*i, F+4.*(i+1); up = i % 2 == 0; a, b = sorted((sx*(XC+r) for r in ((L0, L1) if up else (M0, M1)))); flight(wk, a, b, *((SA, SB) if up else (SB, SA)), z0, z1)
    y0, y1 = (SB, SB+1.6) if up else (SA-1.6, SA); deck(W0, y0, M1+.1, y1, z1, .2); yo = SB+1.55 if up else SA-1.55; rl(W0, yo, M1+.1, yo, z1); rl(M1+.05, y0, M1+.05, y1, z1)
    if z1 not in (ZG, ZT): rl(W0+.05, y0, W0+.05, y1, z1)
    if i == 5: rl(W0, SA-.05, L1+.1, SA-.05, z1)
    if JK[i]: n = V((0, -1 if up else 1, 0)); sign(wk, P3(M1-.8, yo+n.y*.06, z1+1.75), n, 1.5, .6, [(JK[i][0], .24, .1), (JK[i][1], .12, -.17, YEL)], TINT)
for y in (SA-1.75, SB+1.75):
    for r in (W0+.15, M1+.25): bx(wk, r-.13, y-.13, F, r+.13, y+.13, ZT-.31, HULL, TINT)
for z, t, u in ((F, 'DECK 32', 'WHEELS 1 TO 4'), (ZG, 'DECK 29', 'WHEELS 5 TO 8'), (ZT, 'DECK 26', 'THE WAY OUT IS HERE')): sign(wk, P3(-HF+.36, -128.6, z+2.3), OUT_, 3.4, 1.3, [(t, .55, .2), (u, .24, -.35, YEL)], TINT)
sign(wk, P3(-3.5, YA+.02, ZG+3.2 if False else ZT-4.6), YV, 8.6, 3., [('ENERGY STORE', .95, .72), ('ONE POINT TWO TERAJOULES, SPINNING', .34, -.05, YEL), ('80 METRES FROM THE HYDROGEN, ON PURPOSE', .3, -.6), ('IF YOU HEAR A CLICK: THAT WAS FINE.  TWO CLICKS: RUN', .26, -1.12, YEL)], NAVY)
sign(wk, P3(-2.2, YB-.02, ZT-4.6), -YV, 7.6, 3., [('BEFORE CHARGING', .55, .95, YEL), ('1  EVERYBODY OUT', .34, .35), ('2  YOU TOO, DEREK' if STAR else '2  LAUNDRY OUT', .34, -.05), ('3  SHUT BOTH DOORS', .34, -.45), ('4  THEN PRESS THE BUTTON.  THEN.', .34, -.95, YEL)], DRED)

# ================================================================== TOP LEVEL: DESK, GAUGE, HOIST
def desk(s, c):
    box(s, (0, 0, .5), (3.6, .8, 1.), PAINT, CREAM, .04); box(c, (0, 0, .6), (3.6, .8, 1.2)); obox(s, V((0, -.05, 1.0)), XV, V((0, .92, .38)), V((0, -.38, .92)), 1.7, .38, .05, MECH, GUN)
    for i, x in enumerate((-1.2, -.4, .4, 1.2)): box(s, (x, .32, 1.55), (.74, .06, .5), MECH, GUN, .02); box(s, (x, .285, 1.55), (.68, .02, .44), (SCREEN, SCREEN2)[i % 2], OFF)
    for i in range(8): cyl(s, (-1.4+.4*i, -.12, 1.0), (-1.4+.4*i, -.15, 1.09), .05, None, 10, PAINT, (DRED, YEL, GO, WHT)[i % 4])
    cabin.mug(s, 1.55, .1, 1.05, YEL); text(s, 'DESK OF PATIENCE' if STAR else 'PLEASE TAKE A NUMBER', .13, (0, -.405, .72), XV, UP, PAINT, NAVY, 2); text(s, 'CHARGING TIME: 40 MINUTES.  BRING A BOOK', .075, (0, -.405, .5), XV, UP, PAINT, DRED, 2); stores.duck(s, -1.6, .05, 1.05, .4, 1.4)
put(-4.8, -148.0+.2, ZT, pi, desk); put(-4.4, -146.9-.05, ZT, .3, lambda s, c: (cyl(s, (0, 0, 0), (0, 0, .5), .05, None, 8, MECH, STEEL), lathe(s, (0, 0, .5), [(.24, 0), (.26, .06), (0, .1)], 18, CLOTH, DRED), cyl(s, (0, 0, 0), (0, 0, .04), .26, None, 16, MECH, GUN))) if False else None
o = P3(-HF+.36, -120.5, ZT+2.2); obox(wk, o, YV, UP, OUT_, 2.2, 1.35, .08, PAINT, NAVY); n = OUT_; rt = UP.cross(n); o = o+n*.09+UP*-.75      # charge gauge
for i in range(24): a0, a1 = pi-pi*i/24, pi-pi*(i+1)/24; fc(wk, [o+rt*r*math.cos(a)+UP*r*math.sin(a) for r, a in ((1.2, a0), (1.6, a0), (1.6, a1), (1.2, a1))], n, PAINT, GO if i < 14 else YEL if i < 20 else DRED)
a = .42; cyl(wk, o+n*.04, o+n*.04+rt*1.45*math.cos(a)+UP*1.45*math.sin(a), .05, .015, 8, PAINT, WHT); cyl(wk, o, o+n*.07, .14, None, 16, MECH, STEEL); [text(wk, t, .17, o+rt*x+UP*z+n*.01, rt, UP, PAINT, WHT, 2) for t, x, z in (('NAP', -1.85, .2), ('HUM', 0, 1.78), ('OH', 1.85, .2), ('CHARGE', 0, .42))]
bx(wk, W0+1.5, YA+.1, C-1.25, W0+1.9, YB-.1, C-.7, HULL, YEL, 0, False); bx(wk, W1-1.9, YA+.1, C-1.25, W1-1.5, YB-.1, C-.7, HULL, YEL, 0, False)      # hoist over the well
s = proto('Hoist'); box(s, (0, 0, 0), (6.6, 1.6, .4), HULL, YEL, .04); box(s, (.6, 0, -.1), (1.2, 1.2, .9), MECH, GUN, .05); cyl(s, (0, 0, -.2), (0, 0, -9), .035, None, 6, MECH, STEEL); lathe(s, (0, 0, -9.6), [(0, 0), (.26, .1), (.26, .5), (0, .65)], 16, PAINT, YEL); stores.torus(s, V((0, 0, -9.85)), XV, UP, .22, .05, STEEL); [text(s, 'HOOK.  NOT FOR COATS', .22, (0, e*.81, 0), XV*-e, UP, PAINT, BLK, 2) for e in (-1, 1)]
ITEMS.append(('Slide_Z_1_1500_Hoist', s, M.Translation(P3((W0+W1)/2, -125, C-1.45))))

# ================================================================== FLOOR
def post2(s, c, w, lines, bg, z=2.6):
    for e in (-1, 1): cyl(s, (e*w*.42, 0, 0), (e*w*.42, 0, z), .05, None, 8, PAINT, STEEL); cyl(c, (e*w*.42, 0, 0), (e*w*.42, 0, z), .08, None, 6)
    box(s, (0, 0, z), (w, .08, 1.7), PAINT, bg); [text(s, t, min(q, 1.28*w/len(t)), (0, -e*.047, z+dz), XV*e, UP, PAINT, k, 2) for e in (1, -1) for t, q, dz, k in lines]
if STAR:                                                                                   # the backup: Brian, in his own wheel
    HR, HY, HZ = 3.6, -136.5, F+4.3; o = P3(-4.6, HY, HZ); s = proto('HamsterWheel')
    for y in (-1.1, 1.1): stores.torus(s, V((0, y, 0)), XV, UP, HR, .1, YEL, 48, 8)
    for i in range(40): a = 2*pi*i/40; q = V((HR*math.cos(a), 0, HR*math.sin(a))); cyl(s, q-YV*1.1, q+YV*1.1, .05, None, 6, MECH, STEEL, False)
    for i in range(6): a = pi*i/3; cyl(s, (0, 1.1, 0), (HR*math.cos(a), 1.1, HR*math.sin(a)), .06, None, 8, PAINT, YEL)
    cyl(s, (0, 1.0, 0), (0, 1.5, 0), .25, None, 16, MECH, GUN); ITEMS.append(('Spin_Z_-14_HamsterWheel', s, M.Translation(o))); ft = lambda x, z: o+V((x, 0, z))
    for e in (-1, 1): cyl(mc, o+V((e*2.4, 1.7, F-HZ)), o+V((0, 1.7, 0)), .16, None, 10, PAINT, TINT); cyl(mc, o+V((e*2.4, 1.7, F-HZ)), o+V((e*2.4, -1.7, F-HZ+.12)), .14, None, 8, PAINT, TINT)
    old = col.M; col.mat(M()); box(col, o+V((0, 0, -.2)), (7.4, 3.4, 8.2)); col.mat(old)
    s = proto('Brian'); B = lambda p, r, c=FUR, n=18: cabin.blob(s, p, r, CLOTH, c, 1, n)      # runs towards +x
    B((0, 0, 0), (1.15, .72, .72)); B((.05, 0, -.18), (1.0, .62, .6), WHT); B((1.0, 0, .3), (.62, .56, .54)); B((1.36, 0, .14), (.32, .36, .28), WHT); B((1.66, 0, .22), (.08, .1, .07), PINK, 10); B((-1.18, 0, 0), (.13, .1, .1), PINK, 10); B((-.45, 0, .22), (.62, .66, .56), shade(FUR, .8))
    for e in (-1, 1): B((.78, e*.42, .82), (.16, .1, .2), PINK, 12); B((1.32, e*.4, .44), (.11, .08, .13), BLK, 12); B((1.40, e*.44, .5), (.035, .03, .035), WHT, 8); B((.7, e*.42, -.66), (.3, .13, .15), PINK, 10); B((-.75, e*.45, -.66), (.34, .15, .15), PINK, 10)
    box(s, (.72, 0, .87), (.14, .95, .1), CLOTH, DRED, .03)
    ITEMS.append(('Slide_Y_40_12_Brian', s, M.Translation(o+V((0, 0, -HR+.95)))))
    put(-4.6, -141.6, F, 0, lambda s, c: post2(s, c, 6., [('BACKUP POWER: BRIAN', .42, .42, YEL), ('OUTPUT: ONE LIGHT BULB, SOMETIMES', .24, -.02, WHT), ('MORALE: 1.2 TERAJOULES', .24, -.42, WHT)], NAVY))
    put(-.9+-8.6, -131.5, F, .3, lambda s, c: (lathe(s, (0, 0, 0), [(.9, 0), (1.05, .5), (.95, .5), (.85, .3), (0, .34)], 28, PAINT, DRED), cyl(c, (0, 0, 0), (0, 0, .5), 1., None, 10), [cabin.blob(s, (.7*math.cos(i*2.4)*(i/22)**.5, .7*math.sin(i*2.4)*(i/22)**.5, .42), (.13, .07, .05), PAINT, (WOOD, CREAM)[i % 2], 1, 8, i) for i in range(22)], text(s, 'BRIAN', .26, (0, -1.03, .25), XV, UP, PAINT, WHT, 2)))
    put(-9.6, -128.8, F, 0, lambda s, c: ([(cabin.blob(s, (x, y, z), (.5, .38, .24), CLOTH, CREAM, 1, 14), text(s, 'SEEDS', .16, (x, y-.385, z), XV, UP, PAINT, NAVY, 2)) for x, y, z in ((0, 0, .24), (1.05, .1, .24), (.5, 0, .66))], box(c, (.5, 0, .45), (2.1, .9, .9))))
    put(-10.6, -110.5, F, pi/2, lambda s, c: post2(s, c, 4.6, [('BRIANS TEAM', .4, .42, YEL), ('EMPLOYEE OF THE MONTH: BRIAN', .22, 0, WHT), ('EVERY MONTH', .22, -.4, WHT)], GO, 2.3))
else:                                                                                      # somebody thought these were washing machines
    k = random.Random(5); cols = (DRED, YEL, SKYB, GO, PINK, ORANGE, LILAC, WHT)
    def heap(s, c):
        lathe(s, (0, 0, 0), [(2.6, 0), (1.9, .7), (1.0, 1.4), (0, 1.8)], 20, CLOTH, (.30, .28, .34)); cyl(c, (0, 0, 0), (0, 0, 1.5), 2.2, 1., 10)
        for i in range(150): a, t = k.uniform(0, 2*pi), k.random()**.5; r = 2.65*t; z = 1.85*(1-t)**.9+.08; cabin.blob(s, (r*math.cos(a), r*math.sin(a), z), (.3, .1, .08), CLOTH, k.choice(cols), 1, 8, k.uniform(0, pi)); cabin.blob(s, (r*math.cos(a)+.22, r*math.sin(a), z+.05), (.1, .1, .16), CLOTH, k.choice(cols), 1, 6)
    put(-4.6, -136.5, F, 0, heap); put(-4.6, -140.6, F, 0, lambda s, c: post2(s, c, 6., [('LOST SOCKS', .46, .42, YEL), ('17 JUMPS, 17 SOCKS.  THEN IT GOT WORSE', .24, -.02, WHT), ('ALL LEFT FEET', .24, -.42, WHT)], NAVY))
    def table(s, c):
        box(s, (0, 0, .88), (3., 1.1, .07), PAINT, WOOD, .02); [box(s, (e*1.35, f*.42, .43), (.08, .08, .86), MECH, STEEL) for e in (-1, 1) for f in (-1, 1)]; box(c, (0, 0, .5), (3., 1.1, 1.))
        for i, x in enumerate((-1.1, -.5, .1, .7)): [box(s, (x, 0, .95+.07*j), (.46, .56, .06), CLOTH, cols[(3*i+j) % 8], .02) for j in range(3+i % 3)]
        text(s, 'FOLDING IS FREE', .13, (0, -.552, .885), XV, UP, PAINT, WHT, 2)
    put(-10.4, -131., F, pi/2, table)
    def basket(s, c, q): lathe(s, (0, 0, 0), [(.32, 0), (.42, .5), (.38, .5), (.3, .06)], 20, PAINT, (SKYB, PINK, YEL, WHT)[q]); [cabin.blob(s, (.2*math.cos(2*i), .2*math.sin(2*i), .5+.05*(i % 2)), (.2, .16, .12), CLOTH, cols[(q+i) % 8], 1, 10) for i in range(5)]; cyl(c, (0, 0, 0), (0, 0, .6), .4, None, 8)
    for q, (r, y) in enumerate(((-1.4, -132.), (-1.6, -130.8), (-8.2, -133.4), (-2.2, -120.))): put(r, y, F, 0, lambda s, c: basket(s, c, q))
    put(-10.6, -110.5, F, pi/2, lambda s, c: post2(s, c, 4.6, [('THIS IS NOT A LAUNDRY', .32, .42, YEL), ('YOUR JUMPER IS NOW IN ORBIT', .22, 0, WHT), ('IT IS VERY CLEAN', .22, -.4, WHT)], DRED, 2.3))
    for j, (y, z) in enumerate(((-141, ZT+1.6), (-127, ZG+1.9), (-107.6, ZG+1.9))):          # washing lines across the well
        n = 16; f = lambda t: P3(lerp(W0, W1, t), y, z-1.1*(1-(2*t-1)**2)+.0)
        for i in range(n): cyl(pr, f(i/n), f((i+1)/n), .015, None, 5, PAINT, WHT, False)
        for i in range(6):
            p = f((i+.8)/6.6); c_ = cols[(i*3+j) % 8]; box(pr, p-UP*.42, (.62, .05, .8), CLOTH, c_, .02); [obox(pr, p+V((e*.36, 0, -.12)), V((e*.8, 0, -.6)), YV, V((e*.6, 0, .8)), .26, .024, .16, CLOTH, c_) for e in (-1, 1)]; i % 2 and [box(pr, p-UP*(.3+.2*q), (.625, .056, .07), CLOTH, WHT) for q in range(3)]
def slice_(s, c):                                                                          # a sample of the armour, layer by layer, with a bite in it
    [box(s, (x, 0, .3), (.16, 1.1, .6), MECH, GUN, .02) for x in (-.8, .8)]; box(c, (0, 0, .9), (2.2, 1.2, 1.8)); x = -1.1
    for i, (t, m, k_) in enumerate(LAY): q = .34 if i in (3, 4) else 0; box(s, (x+t/2, 0, .6+(1.2-q)/2), (t, 1.2, 1.2-q), m, k_); x += t
    for e in (-1, 1): sign_ = [('A SLICE OF THE ARMOUR.  2.2 METRES', .078, 0, WHT)]; box(s, (0, e*.62, .44), (2.1, .03, .24), PAINT, NAVY); [text(s, t, q, (0, e*.637, .44+dz), XV*-e, UP, PAINT, k_, 2) for t, q, dz, k_ in sign_]
    for e in (-1, 1): cyl(s, (e*.9, .75, 0), (e*.9, .75, 2.9), .04, None, 8, PAINT, STEEL)
    box(s, (0, .75, 2.5), (2.2, .06, 1.), PAINT, GOLD); [text(s, t, q, (0, .75-e*.034, 2.5+dz), XV*e, UP, PAINT, k_, 2) for e in (1, -1) for t, q, dz, k_ in (('THIS IS NOT CHEESE', .19, .22, NAVY), ('IT IS FIBRE.  IT STOPS A WHEEL', .11, -.08, BLK), ('IT ALSO STOPPED PETERS TOOTH', .11, -.32, DRED))]
put(-3.6, -106.6, F, pi/2 if STAR else -pi/2, slice_)
put(-10.8, -106.2, F, .6, lambda s, c: eva.helm(s, 0, 0, .18, 0, ORANGE)); put(-10.9, -104.8, ZT, 0, lambda s, c: (s.mat(s.M @ M.Scale(2.4, 4)), stores.cactus(s, 0, 0, 0, 0)))
SOCK += [(f'Light_Bay_{i}', P3(r, y, z)) for i, (r, y, z) in enumerate(((-4.5, -140, -10), (-4.5, -112, -10), (-4.5, -140, -21), (-4.5, -108, -21), (-4.5, -128, -29)))]
E = 1.65; hall_out.finish(f'energy_{SIDE.lower()}', 'Energy store, '+('starboard' if STAR else 'port'), [sh, mc, wk, pr], ITEMS, SOCK, tuple(min(sx*(XC+a), sx*(XC+b)) if i == 0 else v for i, (v, a, b) in enumerate(((0, CR, HF), (WL+.05, 0, 0), (F, 0, 0)))), (max(sx*(XC+CR), sx*(XC+HF)), YB, C),
    {'top': (P3(-13, -147, ZT+E), P3(0, -122, -20), 12), 'fore': (P3(-13, -103, ZG+E), P3(2, -130, -26), 12), 'floor': (P3(-12.5, -103, F+E), P3(-1, -132, -30), 13), 'wheel': (P3(-13, -131.5, ZG+E), P3(3, -131.1, ZG+5.6), 15), 'mid': (P3(-12.5, -147, F+E), P3(-3, -130, -31), 13), 'pet': (P3(-10.5, -145, F+E), P3(-4.6, -136.5, F+2.4), 17), 'switch': (P3(-10.5, -142.8, F+E), P3(-6.8, -147, F+2.4), 16), 'lead': (P3(-4, -140, ZG+E), P3(-10, -148, ZT-2.6), 14), 'desk': (P3(-10, -143.5, ZT+E), P3(-4.5, -150, ZT+.8), 16), 'in': (P3(-18, -144, ZT+E), P3(-18, -153, ZT+1.4), 15), 'gauge': (P3(-4, -148.5, ZT+E), P3(-14, -120, ZT+1.6), 18), 'panel': (P3(.2, -139.5, F+E), P3(3, -135.8, F+2.2), 18), 'up': (P3(-10, -124, F+E), P3(1, -128, -14), 11), 'slice': (P3(-7.6, -109.6, F+E), P3(-3.4, -106.5, F+1.5), 18), 'port': (P3(-5.6, -127.6, F+2.6), P3(4.4, -131.0, F+6.2), 16), 'side': (P3(1.4, -147, ZG+E), P3(1, -110, ZG+3), 14)})
