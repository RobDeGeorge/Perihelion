"""Reactor control: status boards either side of the door, operators' desks in two arcs facing them, a raised supervisor's desk under the windows,
the core's sight column at one end, and switchgear, valves and hot suits at the other. Room space as in mess.py, x from -14.25 to 14.25.
Three settings (A steady running, B emergency drill, C maintenance) share one room."""
import mess
from mess import *
from bridge import chair, station, part, frame_of, CASE
HX = 14.25; WINX = [1.6*(i-6.5) for i in range(14)]; WALL_Y = -HY+.06; NAVY = NAVY_; HOT, COLD = (.62, .14, .05), (.08, .26, .50); REDP = (.60, .06, .04); SAGE = (.38, .46, .40)
CORE = (-11.2, .2); PAD = (.20, .24, .22)
COLOUR = {'w': [1, .90, .76], 'c': [.45, .74, 1]}
def gauge(s, o, right, up, r, k, c=GREEN_):
    """round dial, needle at k (0..1), coloured arc for the safe range"""
    o, a, b = V(o), V(right), V(up); n = a.cross(b); cyl(s, o, o+n*.022, r, None, 18, PAINT, CASE); disc(s, o+n*.0235, a, b, r*.86, PAINT, WHT, 18); d = lambda t: a*math.cos(t)+b*math.sin(t); T = lambda q: math.radians(215-250*q)
    for i in range(6): t0, t1 = T(.35+i*.07), T(.35+(i+1)*.07); s.face([o+n*.0245+d(t1)*r*.66, o+n*.0245+d(t0)*r*.66, o+n*.0245+d(t0)*r*.78, o+n*.0245+d(t1)*r*.78][::-1], PAINT, c)
    for i in range(0, 11, 2): t = T(i/10); obox(s, o+n*.0245+d(t)*r*.70, d(t), n.cross(d(t)), n, r*.09, r*.018, .002, PAINT, BLK)
    t = T(k); obox(s, o+n*.026+d(t)*r*.28, d(t), n.cross(d(t)), n, r*.42, r*.024, .003, PAINT, REDP); cyl(s, o+n*.024, o+n*.034, r*.10, None, 10, PAINT, BLK)
def handle(s, o, right, up, c=BLK, L=.05):
    """rotary switch"""
    o, a, b = V(o), V(right), V(up); n = a.cross(b); cyl(s, o, o+n*.012, L*.62, None, 12, PAINT, STEEL); obox(s, o+n*.012, a, b, n, L*.18, L*.55, .022, PAINT, c)

def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None); windows(s, col, HX, WINX); ceiling(s, HX, 12.6, [-12, -7.2, -2.4, 2.4, 7.2, 12]); W = lambda x, z: V((x, WALL_Y, z))
    board(s, col, -1); board(s, col, 1); core_map(s); loops(s)
    for sx in (-1, 1):
        for i, (x, y, a) in enumerate(((2.75, -.62, -.16), (5.05, -.44, 0), (7.35, -.62, .16))): desk(s, col, sx*x, y, math.pi+sx*a, i if sx < 0 else i+3)
    supervisor(s, col); column(s, col); core_end(s, col); plant_end(s, col); under_windows(s, col)
    # beacons: housings here, lit domes in the settings
    for x, y in BEACONS: cyl(s, (x, y, 2.96), (x, y, 3.32), .02, None, 6, PAINT, BLK, False); cyl(s, (x, y, 2.90), (x, y, 2.97), .11, .10, 16, PAINT, GUN); [cyl(s, (x+.10*math.cos(a), y+.10*math.sin(a), 2.72), (x+.10*math.cos(a), y+.10*math.sin(a), 2.92), .006, None, 5, PAINT, STEEL) for a in (.8, 2.4, 3.9, 5.5)]; cyl(s, (x, y, 2.71), (x, y, 2.725), .108, None, 14, PAINT, STEEL)
    import notices; notices.lead_loops(s, (1.10, WALL_Y, 1.84), F_N)
    text(s, 'REACTOR CONTROL', .15, (0, WALL_Y+.004, 2.82), F_N, UP, PAINT, GUN, 2)
BEACONS = [(-8.9, -1.5), (0, -1.6), (8.9, -1.5)]

BX0, BX1 = 1.45, 8.75
def board(s, col, sx):
    """status board: upright panel over a sloping switch shelf, all along the wall beside the door"""
    a, b = sorted((sx*BX0, sx*BX1)); m = (a+b)/2; y = WALL_Y; L = b-a
    solid(s, col, (a, y, 0), (b, y+.42, .72), HULL, SAGE); box(s, (m, y+.20, .03), (L, .46, .06), PAINT, BLK); box(s, (m, y+.13, 1.90), (L, .26, 2.0), PAINT, SAGE, .02); cbox(col, (a, y, .7), (b, y+.30, 2.9))
    for x in (a, b): box(s, (x, y+.17, 1.45), (.07, .36, 2.92), PAINT, GUN, .015)
    box(s, (m, y+.20, 2.90), (L+.07, .42, .07), PAINT, GUN); box(s, (m, y+.32, 2.862), (L-.3, .10, .02), BAY)
    P0, P1 = V((0, y+.52, .76)), V((0, y+.26, .93)); up = (P1-P0).normalized()       # shelf
    s.face([(b, P0.y, P0.z), (a, P0.y, P0.z), (a, P1.y, P1.z), (b, P1.y, P1.z)], PAINT, (.16, .18, .17)); s.face([(b, P0.y, .70), (a, P0.y, .70), (a, P0.y, P0.z), (b, P0.y, P0.z)], PAINT, GUN); s.face([(a, P0.y, .70), (b, P0.y, .70), (b, y+.42, .70), (a, y+.42, .70)][::-1], PAINT, GUN)
    for x, k in ((a, 1), (b, -1)): s.face([(x, P0.y, .70), (x, P0.y, P0.z), (x, P1.y, P1.z), (x, P1.y, .70)][::k], PAINT, GUN)
    N = 9
    for i in range(N):
        x = a+(i+.5)*L/N; o = V((x, (P0.y+P1.y)/2, (P0.z+P1.z)/2)); n = F_N.cross(up)
        if i % 3 == 0: keys(s, o+n*.001, F_N, up, .60, .20, 14, 4, .22)
        elif i % 3 == 1: [handle(s, o+F_N*(q-2)*.13+up*.05, F_N, up, REDP if (q+i) % 5 == 0 else BLK) for q in range(5)]; [box(s, o+F_N*(q-2)*.13-up*.09+n*.004, (.05, .012, .012), GREEN if (q+i) % 4 else RED) for q in range(5)]
        else: [gauge(s, o+F_N*(q-1)*.22+n*.001, F_N, up, .085, .42+.07*((q*3+i) % 5)) for q in range(3)]
        box(s, (x, y+.424, .36), (L/N-.04, .012, .56), SKIN, (.44, .52, .46), .004); box(s, (x+.28, y+.436, .52), (.03, .02, .12), PAINT, GUN); [box(s, (x, y+.432, .16+q*.03), (.4, .004, .010), PAINT, BLK) for q in range(4)] if i % 2 else None

def core_map(s):
    """port board: 340 channel lamps in a circle, rod positions, trends"""
    f = WALL_Y+.26; X, Z, c_ = -5.1, 1.92, .088; k = random.Random(17); cyl(s, (X, f, Z), (X, f+.02, Z), 1.02, None, 48, PAINT, CASE); [cyl(s, (X, f+.005, Z), (X, f+.028, Z), 1.02, None, 48, PAINT, STEEL, False)]
    for i in range(-10, 11):
        for j in range(-10, 11):
            if i*i+j*j > 108: continue
            h = max(0, 1-(i*i+j*j)/118)+k.uniform(-.16, .16); p = V((X-i*c_, f+.022, Z+j*c_)); rod = i % 4 == 0 and j % 4 == 0; m, c = (STRIP, OFF) if rod else (RED, OFF) if (i, j) == (6, 3) else (BAY, OFF) if h > .97 else (PAINT, (.95, .55, .14)) if h > .74 else (PAINT, (.78, .34, .06)) if h > .48 else (PAINT, (.46, .17, .04)) if h > .26 else (PAINT, (.20, .09, .04))
            obox(s, p, F_N, UP, NORTH, c_*.40, c_*.40, .012, m, c)
    text(s, 'CORE 1', .13, (X+1.02, f+.004, 2.70), F_N, UP, PAINT, BLK, 2)
    display(s, 'alarms', (-2.55, f, 2.34), F_N, UP, 1.56, .78, 0, .03); display(s, 'rods', (-2.10, f, 1.48), F_N, UP, .62, .62, 5); display(s, 'power', (-2.96, f, 1.48), F_N, UP, .62, .62, 5)
    display(s, 'core', (-7.40, f, 2.34), F_N, UP, 1.56, .78, 0, .03)
    for i in range(16):                              # rod positions as a row of lit bars
        x = -6.72-i*.09; h = .40+(.14 if i == 9 else .02*((i*5) % 3)); box(s, (x, f+.008, 1.48), (.055, .016, .66), PAINT, BLK); box(s, (x, f+.018, 1.80-h/2), (.045, .008, h), STRIP if i != 9 else BAY)
    text(s, 'ROD POSITION', .07, (-7.40, f+.004, 1.10), F_N, UP, PAINT, BLK, 1)
def loops(s):
    """starboard board: coolant loops drawn in raised coloured line, with pumps, valves and dials"""
    f = WALL_Y+.26; X = 5.1; ln = lambda a, b, c, w=.045: box(s, ((a[0]+b[0])/2, f+.010, (a[1]+b[1])/2), (abs(a[0]-b[0])+w, .020, abs(a[1]-b[1])+w), PAINT, c, .004)
    box(s, (X, f+.02, 1.95), (.80, .04, 1.25), PAINT, CASE, .02); display(s, 'reactor', (X, f+.04, 2.10), F_N, UP, .58, .58, 5); text(s, 'CORE', .11, (X, f+.042, 1.52), F_N, UP, PAINT, WHT, 2)
    for sd in (-1, 1):
        for k, z in enumerate((2.38, 1.58)):
            q = lambda u: X+sd*u; ln((q(.42), z), (q(1.55), z), HOT); ln((q(1.55), z), (q(1.55), z-.06), HOT); ln((q(1.55), z-.28), (q(1.55), z-.34), COLD); ln((q(.42), z-.34), (q(1.55), z-.34), COLD)
            box(s, (q(1.55), f+.022, z-.17), (.42, .044, .26), PAINT, STEEL, .01); [box(s, (q(1.55)+(i-2.5)*.06, f+.047, z-.17), (.018, .008, .20), PAINT, HOT if i < 3 else COLD) for i in range(6)]
            p = V((q(.98), f+.012, z-.34)); cyl(s, p, p+NORTH*.03, .10, None, 20, PAINT, CASE); cyl(s, p+NORTH*.03, p+NORTH*.036, .075, None, 20, GREEN if (sd, k) != (1, 1) else BAY); t = [p+NORTH*.040+V((sd*a, 0, b)) for a, b in ((.045, .045), (.045, -.045), (-.055, 0))]; s.face(t if (t[1]-t[0]).cross(t[2]-t[0]).y > 0 else t[::-1], PAINT, BLK)
            gauge(s, (q(.72), f, z-.17), F_N, UP, .095, .5+.06*k*sd); gauge(s, (q(1.24), f, z-.17), F_N, UP, .095, .62-.05*k)
            v = V((q(1.24), f+.012, z)); cyl(s, v, v+NORTH*.03, .045, None, 12, PAINT, YEL); keys(s, (q(1.98), f, z-.17), F_N, UP, .20, .26, 3, 4, .4); text(s, f'LOOP {1+k+(2 if sd < 0 else 0)}', .07, (q(1.55), f+.004, z+.11), F_N, UP, PAINT, BLK, 1)
    display(s, 'loop', (7.95, f, 2.45), F_N, UP, 1.16, .58, 0, .025); display(s, 'life', (7.95, f, 1.72), F_N, UP, .54, .54, 5); display(s, 'log', (2.02, f, 2.42), F_N, UP, .60, .60, 5); display(s, 'comms', (2.02, f, 1.62), F_N, UP, .60, .60, 5)
    [gauge(s, (7.50+i*.30, f, 1.22), F_N, UP, .12, .38+.11*i) for i in range(4)]

SETS = ((('rods', 'core'), ('power', 'alarms')), (('core', 'radar'), ('rods', 'log')), (('reactor', 'alarms'), ('life', 'core')), (('loop', 'life'), ('power', 'alarms')), (('reactor', 'loop'), ('comms', 'log')), (('power', 'loop'), ('service', 'rods')))
WIDE_ = {'core', 'alarms', 'loop', 'service'}
def desk(s, col, x, y, ang, i):
    """operator's desk: flat edge, a sloping bed of keys and switches, and an upright bank with two screens and dials; low enough to see the boards over"""
    f, r = frame_of(ang); O = V((x, y, 0)); w = 2.26; n = w/2; at = lambda a, b, h: O+r*a+f*b+UP*h; p = lambda *a: part(s, O, r, f, *a); prof = [(-.02, .72), (.12, .73), (.52, .82), (.78, 1.12), (.92, 1.12)]
    for (b0, z0), (b1, z1), c in zip(prof, prof[1:], ((.42, .32, .22), (.15, .17, .16), (.17, .19, .18), GUN)): s.face([at(-n, b0, z0), at(n, b0, z0), at(n, b1, z1), at(-n, b1, z1)], PAINT, c)
    s.face([at(-n, -.02, .67), at(n, -.02, .67), at(n, -.02, .72), at(-n, -.02, .72)], PAINT, (.42, .32, .22)); s.face([at(n, -.02, .67), at(-n, -.02, .67), at(-n, .30, .67), at(n, .30, .67)], PAINT, GUN); p((-n, .30, 0), (n, .90, .66), HULL, SAGE); s.face([at(n, .92, .0), at(-n, .92, .0), at(-n, .92, 1.12), at(n, .92, 1.12)], HULL, SAGE)
    for k in (-1, 1):
        q = [at(k*(n+.03), b, z) for b, z in [(-.04, .0), (.94, .0), (.94, 1.15), (.77, 1.15), (.51, .85), (-.04, .75)]]; q2 = [v-r*k*.06 for v in q]; s.face(q if k > 0 else q[::-1], PAINT, GUN); s.face(q2[::-1] if k > 0 else q2, PAINT, GUN)
        for a, b in zip(range(6), [1, 2, 3, 4, 5, 0]): e = [q[a], q[b], q2[b], q2[a]]; s.face(e[::-1] if k > 0 else e, PAINT, OCH if a in (2, 3, 4) else GUN)
    part(col, O, r, f, (-n, 0, 0), (n, .92, 1.1), HULL, OFF)
    q = at((-.18, .12, .22)[i % 3], -.42, 0); chair(s, col, q.x, q.y, 0, ang, PAD)
    e1 = (at(0, .52, .82)-at(0, .12, .73)).normalized(); e2 = (at(0, .78, 1.12)-at(0, .52, .82)).normalized(); on1 = lambda a, k: at(a, lerp(.12, .52, k), lerp(.73, .82, k)); on2 = lambda a, k: at(a, lerp(.52, .78, k), lerp(.82, 1.12, k)); n1, n2 = r.cross(e1), r.cross(e2)
    for a, w_, nx, ny, lit in ((-.80, .46, 10, 4, .35), (0, .60, 14, 4, .08), (.80, .46, 8, 4, .3)): keys(s, on1(a, .36)+n1*.001, r, e1, w_, .17, nx, ny, lit)
    for a in (-.92, -.80, -.68, .68, .80, .92): handle(s, on1(a, .80), r, e1, REDP if (i+int(a*10)) % 4 == 0 else BLK, .045)
    for a in (-.16, 0, .16): q = on1(a, .80); obox(s, q, r, e1, n1, .025, .05, .006, PAINT, BLK); cyl(s, q+n1*.004, q+n1*.075, .007, None, 6, PAINT, STEEL); obox(s, q+n1*.07, r, e1, n1, .022, .014, .022, PAINT, OCH, .005)
    for (A, B_), c in zip(SETS[i], (-.55, .55)): wide = B_ if B_ in WIDE_ else A; thin = A if wide == B_ else B_; display(s, wide, on2(c-.14, .5)+n2*.002, r, e2, .58, .29, 0, .014); display(s, thin if thin not in WIDE_ else 'rods', on2(c+.36, .5)+n2*.002, r, e2, .29, .29, 0, .014)
    for a in (-.05, .05): gauge(s, on2(a, .75 if a < 0 else .25)+n2*.001, r, e2, .062, .5+a)
    q = at(-.95, .85, 1.12); cyl(s, q, q+UP*.02, .05, None, 12, PAINT, GUN); cyl(s, q, q+UP*.24-f*.05, .007, None, 6, PAINT, STEEL); cyl(s, q+UP*.24-f*.05, q+UP*.27-f*.11, .016, .02, 8, PAINT, BLK)       # microphone
    [box(s, at(a, .925, .30), (.5, .02, .30), MECH, DARK) for a in (-.6, .6)] if abs(math.sin(ang)) < .01 else None
    text(s, ('RODS', 'CORE', 'FIELD', 'PUMPS', 'EXCHANGE', 'POWER')[i], .10, at(0, .925, .90), -r, UP, PAINT, WHT, 1)

def supervisor(s, col):
    solid(s, col, (-2.7, 1.45, 0), (2.7, HY-.08, .18), HULL, GUN); s.face([(-2.62, 1.53, .184), (2.62, 1.53, .184), (2.62, HY-.08, .184), (-2.62, HY-.08, .184)], CLOTH, (.10, .13, .12)); box(s, (0, 1.445, .15), (5.4, .02, .03), STRIP)
    station(s, col, 0, 2.28, .18, 3.5, [[(-.40, 'core', .84), (.36, 'power', .42)], [(-.36, 'rods', .42), (.40, 'loop', .84)]], math.pi, .80)
    for x in (-.88, .88): chair(s, col, x, 2.60, .18, math.pi, (.42, .16, .07) if x < 0 else PAD)
    text(s, 'SHIFT SUPERVISOR', .12, (-.85, 1.474, .45), F_S, UP, PAINT, WHT, 2)

def column(s, col):
    """the core's sight column: light piped from the pile, round a bundle of fuel pins"""
    X, Y = CORE; at = lambda r, a, z: V((X+r*math.cos(a), Y+r*math.sin(a), z)); ring = lambda z0, z1, r, m, c, n=36: cyl(s, (X, Y, z0), (X, Y, z1), r, None, n, m, c)
    ring(0, .10, 1.18, PAINT, GUN); ring(.10, .52, 1.02, HULL, NAVY); ring(.52, .60, 1.08, PAINT, OCH); ring(.60, .66, .92, PAINT, STEEL); ring(2.62, 2.70, .92, PAINT, STEEL); ring(2.70, 2.78, 1.08, PAINT, OCH); ring(2.78, 3.32, 1.0, HULL, NAVY); cyl(col, (X, Y, 0), (X, Y, 3.0), 1.08, None, 20, HULL, OFF)
    for q in range(28): a, b = 2*math.pi*q/28, 2*math.pi*(q+1)/28; g = [at(.84, a, .66), at(.84, b, .66), at(.84, b, 2.62), at(.84, a, 2.62)]; s.face(g, GLASS); s.face(g[::-1], GLASS)
    for i in range(-3, 4):
        for j in range(-3, 4):
            x, y = (i+j*.5)*.15, j*.13
            if x*x+y*y > .20: continue
            rod = (i, j) in ((0, 0), (2, -1), (-2, 1), (0, 2), (0, -2), (2, 1) , (-2, -1)); cyl(s, (X+x, Y+y, 1.9 if rod else .66), (X+x, Y+y, 2.62), .030, None, 8, PAINT if rod else STRIP, BLK)
            if rod: cyl(s, (X+x, Y+y, .66), (X+x, Y+y, 1.86), .018, None, 6, WHITE, OFF)
    for z in (.95, 1.45, 1.95, 2.38): cyl(s, (X, Y, z), (X, Y, z+.045), .50, None, 24, PAINT, STEEL, False); [cyl(s, at(.50, a, z+.02), at(.84, a, z+.02), .010, None, 5, PAINT, STEEL) for a in (.5, 2.07, 3.64, 5.21)]
    for q in range(6): a = 2*math.pi*(q+.5)/6; cyl(s, at(.95, a, .60), at(.95, a, 2.70), .035, None, 10, PAINT, STEEL)
    for q in range(6):                               # small panels round the foot
        a = 2*math.pi*q/6; d = V((math.cos(a), math.sin(a), 0)); t = V((-d.y, d.x, 0)); o = at(1.02*math.cos(math.pi/36), a, .31); [keys(s, o+d*.012, t, UP, .34, .20, 6, 4, .4), box(s, o, (.01, .01, .01), PAINT, GUN)] if q % 2 else display(s, ('rods', 'power', 'reactor')[q//2], o+d*.004, t, UP, .28, .28, 0, .014)
    n = 24                                           # hazard ring on the floor and a rail
    for q in range(n): a, b = 2*math.pi*q/n, 2*math.pi*(q+1)/n; s.face([at(1.24, a, .006), at(1.40, a+.06, .006), at(1.40, b+.06, .006), at(1.24, b, .006)], PAINT, YEL if q % 2 else BLK)
    for a in (.4, 1.9, 3.5, 5.0): cyl(s, at(.35, a, 2.95), at(.35, a, 3.3), .05, None, 8, PAINT, STEEL); p, q = at(1.0, a, 3.05), at(1.6, a, 3.05); cyl(s, p, q, .07, None, 12, PAINT, (HOT, COLD)[int(a*2) % 2]); cyl(s, q, q+UP*.27, .07, None, 12, PAINT, (HOT, COLD)[int(a*2) % 2])
    text(s, 'CORE SIGHT', .09, at(1.095, -math.pi/2, .56), EAST, UP, PAINT, BLK, 1)
def pipe(s, pts, r, c):
    for a, b in zip(pts, pts[1:]): cyl(s, a, b, r, None, 14, PAINT, c)
    for p in pts[1:-1]: blob(s, p, (r*1.12,)*3, PAINT, shade(c, .85), 1, 12)
def wheel(s, o, n, r, c):
    """valve wheel on a stem, facing n"""
    o, n = V(o), V(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); k = 18; P = [o+n*.16+(a*math.cos(2*math.pi*i/k)+b*math.sin(2*math.pi*i/k))*r for i in range(k)]; cyl(s, o, o+n*.18, .018, None, 8, PAINT, STEEL)
    for i in range(k): cyl(s, P[i], P[(i+1) % k], .016, None, 6, PAINT, c, False)
    for i in range(0, k, 6): cyl(s, o+n*.16, P[i], .012, None, 6, PAINT, c, False)
    cyl(s, o+n*.145, o+n*.185, .04, None, 10, PAINT, c)
def core_end(s, col):
    x = -HX+.05; box(s, (x+.03, .2, 1.95), (.06, 3.3, 1.75), PAINT, GUN, .01); display(s, 'core', (x+.06, .2, 2.0), F_E, UP, 2.96, 1.48, 0, .05); keys(s, (x+.06, .2, 1.13), F_E, UP, 1.6, .09, 26, 1, .35)
    for y, r, c in ((-2.62, .15, HOT), (-2.22, .15, COLD), (-1.86, .07, OCH), (2.30, .15, COLD), (2.70, .12, STEEL)): cyl(s, (x+.20, y, 0), (x+.20, y, CEIL), r, None, 16, PAINT, c, False); [cyl(s, (x+.20, y, z), (x+.20, y, z+.06), r+.035, None, 16, PAINT, GUN) for z in (.35, 1.5, 2.5)]
    cbox(col, (x, -2.8, 0), (x+.40, -1.75, CEIL)); cbox(col, (x, 2.1, 0), (x+.40, HY, CEIL)); wheel(s, (x+.34, -2.62, 1.15), EAST, .17, REDP); wheel(s, (x+.34, 2.30, 1.15), EAST, .17, YEL); solid(s, col, (x, -1.4, 0), (x+.38, 1.8, .62), HULL, SAGE); box(s, (x+.19, .2, .64), (.42, 3.24, .04), PAINT, OCH, .01)
    [gauge(s, (x+.38, -1.1+i*.44, .34), F_E, UP, .13, .3+.07*i) for i in range(7)]
    # sample cabinet and first aid on the corridor wall by the core
    y = WALL_Y; solid(s, col, (-11.3, y, 0), (-9.35, y+.42, 2.2), HULL, SAGE)
    for i in range(3): x_ = -11.0+i*.67; box(s, (x_, y+.43, 1.15), (.62, .03, 2.0), SKIN, (.62, .64, .60), .012); box(s, (x_+.24, y+.455, 1.15), (.025, .03, .22), PAINT, GUN); text(s, ('BADGES', 'SAMPLES', 'IODINE')[i], .075, (x_, y+.447, 1.94), F_N, UP, PAINT, BLK, 1)
    display(s, 'life', (-12.2, y, 1.75), F_N, UP, .56, .56, 6); text(s, 'NO FOOD OR DRINK', .10, (-12.2, y+.004, 2.25), F_N, UP, PAINT, REDP, 1); text(s, 'PAST THE LINE', .10, (-12.2, y+.004, 2.12), F_N, UP, PAINT, REDP, 1)

def suit(s, x, c):
    """hot suit on a hanger, facing the windows"""
    y = WALL_Y; blob(s, (x, y+.20, 1.80), (.15, .15, .17), CLOTH, c, .8, 14); box(s, (x, y+.335, 1.82), (.20, .03, .13), PAINT, (.06, .07, .08), .012); cyl(s, (x, y+.20, 1.96), (x, y+.20, 2.08), .008, None, 5, PAINT, STEEL)
    surf(s, lambda u, v: V((x+(.24-.02*v)*math.cos(2*math.pi*u), y+.20-(.13+.02*v)*math.sin(2*math.pi*u), 1.68-.80*v)), 16, 5, CLOTH, c); box(s, (x, y+.20, .90), (.40, .27, .10), CLOTH, c, .03); box(s, (x, y+.20, 1.66), (.44, .22, .06), CLOTH, c, .025)
    for k in (-1, 1): cyl(s, (x+k*.29, y+.20, .98), (x+k*.24, y+.20, 1.64), .07, .085, 10, CLOTH, c); blob(s, (x+k*.295, y+.21, .92), (.06, .05, .09), CLOTH, BLK, 1, 8); cyl(s, (x+k*.12, y+.20, .22), (x+k*.11, y+.20, .92), .095, .115, 12, CLOTH, c); box(s, (x+k*.12, y+.26, .12), (.15, .30, .20), CLOTH, BLK, .04)
    box(s, (x, y+.345, 1.38), (.16, .03, .12), PAINT, YEL, .008); [box(s, (x, y+.20, z), (.50, .315, .035), CLOTH, (.75, .74, .66), .008) for z in (1.10,)]
def plant_end(s, col):
    y = WALL_Y; k = random.Random(6)
    # hot suits
    box(s, (11.25, y+.02, 2.12), (3.5, .04, .10), PAINT, STEEL); cyl(s, (9.6, y+.20, 2.08), (12.9, y+.20, 2.08), .016, None, 8, PAINT, STEEL); [suit(s, 9.95+i*.66, ((.72, .30, .05), (.72, .30, .05), (.62, .60, .54), (.72, .30, .05))[i]) for i in range(4)]; cbox(col, (9.55, y, 0), (12.35, y+.45, 2.1)); text(s, 'HOT SUITS   TWO PERSON RULE', .11, (11.1, y+.004, 2.42), F_N, UP, PAINT, REDP, 1)
    solid(s, col, (12.55, y, 0), (13.40, y+.40, 2.1), SKIN, REDP, .02); text(s, 'FOAM', .16, (12.98, y+.403, 1.80), F_N, UP, PAINT, WHT, 1); box(s, (12.98, y+.405, 1.10), (.62, .012, 1.0), PAINT, GUN); [cyl(s, (12.80+i*.34, y+.34, .62), (12.80+i*.34, y+.34, 1.36), .10, None, 14, PAINT, shade(REDP, 1.3)) for i in range(2)]
    # switchgear on the end wall
    x = HX-.05; f = x-.62; solid(s, col, (f, -2.15, 0), (x, 2.05, 2.35), HULL, SAGE); box(s, (f+.31, -.05, 2.38), (.66, 4.24, .06), PAINT, GUN)
    for i in range(6):
        y_ = -1.80+i*.70; box(s, (f-.012, y_, 1.18), (.03, .66, 2.24), SKIN, (.46, .53, .48), .012); gauge(s, (f-.028, y_-.13, 2.02), F_W, UP, .10, .3+.1*(i % 4)); gauge(s, (f-.028, y_+.13, 2.02), F_W, UP, .10, .65-.08*(i % 3)); box(s, (f-.032, y_, 1.32), (.02, .22, .52), PAINT, CASE); up_ = i != 4
        for q in (-.07, .07): cyl(s, (f-.04, y_+q, 1.32), (f-.17, y_+q, 1.44 if up_ else 1.20), .012, None, 6, PAINT, STEEL)
        cyl(s, (f-.17, y_-.11, 1.44 if up_ else 1.20), (f-.17, y_+.11, 1.44 if up_ else 1.20), .021, None, 8, PAINT, REDP if up_ else YEL); box(s, (f-.03, y_, 1.70), (.02, .05, .05), GREEN if up_ else RED); text(s, f'ROD BUS {i+1}', .06, (f-.029, y_, 1.80), F_W, UP, PAINT, BLK, 1); [box(s, (f-.028, y_, .30+q*.04), (.006, .46, .014), PAINT, BLK) for q in range(9)]
    text(s, 'ROD DRIVE POWER', .14, (x-.004, 1.25, 2.62), F_W, UP, PAINT, BLK, 2)
    # relay cabinets standing free
    a, b = 10.35, 11.95; solid(s, col, (a, -.62, .06), (b, .18, 2.05), PAINT, GUN, .02); box(s, ((a+b)/2, -.22, .03), (b-a-.06, .74, .06), PAINT, BLK)
    for sd, y_ in ((-1, -.62), (1, .18)):
        rt = F_S if sd < 0 else F_N
        for i in range(2):
            x_ = a+.40+i*.80; box(s, (x_, y_+sd*.004, 1.07), (.72, .012, 1.86), PAINT, CASE)
            for z in range(7): zz = .30+z*.24; box(s, (x_, y_+sd*.016, zz), (.66, .02, .20), PAINT, (STEEL, GUN)[(z+i) % 2], .005); keys(s, (x_+.12, y_+sd*.026, zz+.02), rt, UP, .32, .09, 9, 2, .55, False) if z not in (3, 5) else [box(s, (x_-.24+q*.06, y_+sd*.034, zz), (.026, .03, .12), PAINT, ((.10, .30, .32), OCH, WHT)[q % 3]) for q in range(9)]
    cyl(s, (11.15, -.22, 2.05), (11.15, -.22, 3.32), .12, None, 14, PAINT, STEEL, False); [cyl(s, (10.6+i*.09, -.22, 2.05), (10.6+i*.09, -.22, 3.32), .022, None, 6, PAINT, (BLK, REDP, OCH, BLK)[i], False) for i in range(4)]
    # shutdown lever on its own post
    X, Y = 9.35, -.55; solid(s, col, (X-.26, Y-.26, 0), (X+.26, Y+.26, .95), PAINT, YEL, .02)
    for sd in (0, 1, 2, 3):
        q = M.Rotation(sd*math.pi/2, 4, 'Z'); s.mat(M.Translation((X, Y, 0)) @ q)
        for i in range(4): z = .12+i*.21; s.face([(-.24, -.262, z), (.24, -.262, z+.12), (.24, -.262, z+.21), (-.24, -.262, z+.09)], PAINT, BLK)
    s.mat(M()); box(s, (X, Y, .97), (.56, .56, .05), PAINT, GUN, .012); box(s, (X, Y+.10, .998), (.40, .20, .010), PAINT, WHT); text(s, 'SCRAM', .085, (X, Y+.10, 1.0035), F_N, SOUTH, PAINT, REDP, 2)
    box(s, (X, Y-.09, 1.01), (.10, .30, .03), PAINT, BLK); cyl(s, (X, Y-.14, 1.0), (X, Y-.20, 1.34), .020, None, 10, PAINT, STEEL); cyl(s, (X-.13, Y-.20, 1.35), (X+.13, Y-.20, 1.35), .030, None, 12, PAINT, REDP); keys(s, (X-.20, Y-.10, .996), F_N, SOUTH, .06, .20, 1, 3, 1.)

def under_windows(s, col):
    y1 = HY-.08
    for a, b in ((-9.7, -3.0), (3.0, 9.7)):                    # file drawers and a worktop under the glass
        solid(s, col, (a, y1-.50, .06), (b, y1, .84), HULL, SAGE); box(s, ((a+b)/2, y1-.24, .03), (b-a-.05, .44, .06), PAINT, BLK); box(s, ((a+b)/2, y1-.26, .86), (b-a+.04, .56, .045), PAINT, (.42, .32, .22), .012); n = 8; w = (b-a)/n
        for i in range(n): x = a+(i+.5)*w; [(box(s, (x, y1-.512, z), (w-.04, .022, .22), SKIN, (.46, .53, .48), .008), box(s, (x, y1-.53, z+.03), (.18, .02, .02), PAINT, GUN), box(s, (x, y1-.525, z-.04), (.10, .006, .04), PAINT, WHT)) for z in (.22, .47, .72)]
        k = random.Random(a)
        for i in range(3): x = a+.5+i*2.5; [box(s, (x+q*.075, y1-.18, .883+.15), (.066, .26, .30), PAINT, k.choice((BLK, REDP, (.10, .30, .32), (.40, .42, .45), OCH)), .004) or box(s, (x+q*.075, y1-.313, 1.07), (.040, .004, .10), PAINT, WHT) for q in range(k.randrange(5, 9))]
        for i, nm in enumerate(('planet', 'mail')): x = a+1.75+i*2.7; display(s, nm, (x, y1-.14, 1.08), F_S, UP, .30, .30, 5, .014); box(s, (x, y1-.10, .90), (.14, .12, .02), PAINT, GUN)
    # coolant manifold with valve wheels
    X0, X1 = 10.95, 13.45; Y = HY-.42; solid(s, None, (X0-.1, Y-.22, 0), (X1+.1, Y-.10, .12), PAINT, GUN); cbox(col, (X0-.2, Y-.42, 0), (HX, HY, 1.25))
    pipe(s, [V((X0, Y, 0)), V((X0, Y, .85)), V((X1, Y, .85)), V((X1, Y, 0))], .13, COLD); pipe(s, [V((X0+.35, Y+.10, 0)), V((X0+.35, Y+.10, .45)), V((X1-.35, Y+.10, .45)), V((X1-.35, Y+.10, 0))], .11, HOT)
    for i in range(4): x = X0+.45+i*.55; cyl(s, (x, Y, .85), (x, Y, 1.02), .07, None, 12, PAINT, STEEL); cyl(s, (x-.09, Y, .85), (x+.09, Y, .85), .17, None, 14, PAINT, GUN); wheel(s, (x, Y-.10, .85), SOUTH, .15, (REDP, YEL)[i % 2]); box(s, (x, Y-.15, .62), (.16, .012, .08), PAINT, WHT); text(s, f'V{i+1}', .055, (x, Y-.158, .62), F_S, UP, PAINT, BLK, 1)
    for x in (X0+.18, X1-.18): gauge(s, (x, Y-.14, .86), F_S, UP, .10, .55)

# ================================================================== SETTINGS
def dome(s, m):
    for x, y in BEACONS: cyl(s, (x, y, 2.725), (x, y, 2.90), .075, .085, 14, m, OFF)
def sheet(s, x, y, z, a, c=WHT, i=0):
    turned(s, x, y, a, z+i*.0006); s.face([(-.105, -.148, 0), (.105, -.148, 0), (.105, .148, 0), (-.105, .148, 0)], PAINT, c); [s.face([(-.085, .11-q*.035, .0005), (-.085+(.17 if q % 3 else .10), .11-q*.035, .0005), (-.085+(.17 if q % 3 else .10), .118-q*.035, .0005), (-.085, .118-q*.035, .0005)], PAINT, BLK) for q in range(7)]; s.mat(M())
def setting(s, kind):
    k = random.Random('rc'+kind); top = .882; y1 = HY-.08
    for i in range(5): sheet(s, k.choice((-1, 1))*k.uniform(3.4, 9.2), y1-.40, top+.002, k.uniform(-.5, .5), i=i)
    if kind == 'A':
        dome(s, GREEN)
        for x, y, z in ((-6.9, 2.52, top), (4.6, 2.50, top), (8.6, 2.55, top)): mug(s, x, y, z, k.choice((WHT, OCH, TEAL)))
        box(s, (5.4, 2.52, top+.01), (.26, .19, .012), PAINT, (.10, .10, .11)); plant(s, -4.1, 2.62, top, .42, k); box(s, (-.88, 2.62, 1.0), (.50, .10, .34), CLOTH, (.30, .34, .22), .04); boots(s, 9.3, -2.2, (.10, .07, .05), .3); poster_ok(s)
    elif kind == 'B':
        dome(s, RED); [box(s, (x, WALL_Y+.35, 2.795), (.5, .02, .05), RED) for x in (-7.5, -5.1, -2.7, 2.7, 5.1, 7.5)]
        for i in range(9): sheet(s, k.uniform(-7.5, 7.5), k.uniform(.75, 1.25), .006, k.uniform(0, 6), i=i)
        x, y = 0, -.35; turned(s, x, y, math.pi, 0); [s.face(f, PAINT, REDP) or s.face(f[::-1], PAINT, REDP) for f in ([(-.28, .14, 0), (.28, .14, 0), (.24, .02, .85), (-.24, .02, .85)], [(.28, -.14, 0), (-.28, -.14, 0), (-.24, -.02, .85), (.24, -.02, .85)])]; s.mat(M()); text(s, 'DRILL', .15, (0, y-.095, .55), F_S, V((0, .139, .990)), PAINT, WHT, 2)
        for i in range(3): [cyl(s, (6.4+i*.30, 2.50, top), (6.4+i*.30, 2.50, top+.18), .07, .05, 12, PAINT, YEL), box(s, (6.4+i*.30, 2.43, top+.10), (.06, .012, .04), RED)]
        for x in (-3.8, 7.9): blob(s, (x, 1.05, .10), (.17, .15, .16), CLOTH, (.72, .30, .05), .8, 12); box(s, (x, .905, .13), (.20, .02, .12), PAINT, (.06, .07, .08))
    else:
        dome(s, BAY); x, y = 9.35, 1.45                              # tool trolley, open cabinet, ladder, test leads
        for z in (.20, .52, .84): box(s, (x, y, z), (.80, .46, .05), PAINT, REDP, .012)
        [cyl(s, (x+a*.38, y+b*.21, .06), (x+a*.38, y+b*.21, .95), .014, None, 6, PAINT, STEEL) or cyl(s, (x+a*.38-.015, y+b*.21, .05), (x+a*.38+.015, y+b*.21, .05), .05, None, 10, PAINT, BLK) for a in (-1, 1) for b in (-1, 1)]; [cyl(s, (x-.30+i*.10, y-.12, .875), (x-.30+i*.10, y+.10+.02*(i % 3), .875), .010+.003*(i % 2), None, 6, PAINT, (STEEL, REDP, YEL)[i % 3]) for i in range(6)]; box(s, (x+.05, y, .62), (.40, .26, .14), PAINT, (.10, .30, .32), .015); display(s, 'log', (x+.24, y-.06, 1.03), F_S, UP, .20, .20, 0, .012)
        for a in (-.22, .22): cyl(s, (7.2+a, .85, 0), (7.2+a*.75, 1.15, 1.75), .022, None, 8, PAINT, YEL); cyl(s, (7.2+a, 1.75, 0), (7.2+a*.75, 1.25, 1.75), .018, None, 8, PAINT, STEEL)
        for i in range(6): t = (i+.6)/6.4; box(s, (7.2, .85+.30*t, 1.75*t), (.42-.10*t, .10, .025), PAINT, STEEL)
        box(s, (7.2, 1.20, 1.76), (.40, .24, .04), PAINT, YEL, .01)
        surf(s, lambda u, v: V((-7.35-1.25+2.5*u, -.62-.98+1.02*v, 1.17+.012*math.sin(17*u)*math.cos(9*v)-(.34*max(0, v-.35)/.65 if v > .35 else .30*max(0, .15-v)/.15))), 20, 12, CLOTH, (.52, .54, .50), True)          # dust sheet over one desk
        [(cyl(s, (qx, qy, .02), (qx, qy, .58), .14, .025, 14, PAINT, (.75, .24, .03)), box(s, (qx, qy, .012), (.36, .36, .024), PAINT, BLK), cyl(s, (qx, qy, .28), (qx, qy, .38), .0885, .067, 14, PAINT, WHT)) for qx, qy in ((-8.9, .55), (-6.0, .95), (10.0, -1.35))]
        mug(s, 5.0, 2.5, top, OCH); cat(s, 7.6, 2.62, top)
def poster_ok(s): poster(s, V((9.12, WALL_Y, 1.75)), F_N, .55, .80, 'ASK FIRST', (.62, .56, .40), (.40, .10, .05), (.80, .36, .10), 1)
LAMPS = [((-11.2, -1.7, 2.3), .9, 7.5, 'c'), ((-11.2, 1.9, 2.3), .7, 7, 'c'), ((-7.0, .2, 2.8), .95, 7.5, 'w'), ((-2.6, .1, 2.8), .95, 7.5, 'w'), ((2.6, .1, 2.8), .95, 7.5, 'w'), ((7.0, .2, 2.8), .95, 7.5, 'w'), ((11.3, 1.2, 2.8), .8, 7, 'w'), ((12.6, -1.4, 2.8), .7, 7, 'w')]
VIEWS = {'lead': ((1.2, -.2, 1.75), (1.1, -3, 1.55), 22, 0), 'left': ((1.2, .75, 1.75), (-7, -.6, 1.4), 17, 0), 'right': ((-.4, .95, 1.75), (7, -1.1, 1.4), 17, 0), 'core': ((-7.9, .9, 1.7), (-12, .1, 1.5), 18, 0), 'plant': ((8.4, .9, 1.75), (13, -.8, 1.2), 16, 2), 'desk': ((-5.0, .75, 1.55), (-5.05, -1.4, 1.15), 18, 0), 'boss': ((0, -2.4, 1.7), (0, 2, 1.0), 17, 1), 'suits': ((8.9, -1.35, 1.65), (12, -2.75, 1.2), 17, 0), 'sheet': ((-3.2, 1.6, 1.8), (-8, -.6, .9), 18, 2), 'trolley': ((5.6, 1.9, 1.75), (9.5, 1.2, .8), 18, 2), 'loops': ((5.1, .9, 1.65), (5.1, -3, 1.75), 18, 1)}
