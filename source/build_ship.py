"""ISV Perihelion - 1000 m deep-space vessel. Blender space: +Y bow, +X starboard, +Z up, 1 unit = 1 m.
The glTF export (Y-up) turns that into bow = -Z, i.e. Bevy's forward.
DECK GRID: floors are at every multiple of 4 m in height (z = 4N here, y = 4N in Bevy). Keep new parts on it.
usage: python build_ship.py <texdir> <outdir> <lod 0|1|2|hull> [render_dir]"""
import flight, feet                 # first: it replaces kit's plating
from kit import *
import json
from deckplan import *
import deckplan, corridors, halls

# ------------------------------------------------------------------ COMMAND HULL
def stripe(p, c):                       # distance and roll marks on the bow
    return flight.marks(412.8)(p, c)
cmd = Sec('CommandHull')
st = [(150, wedge_prof(80, 33, 30)), (178, wedge_prof(112, 42, 38)), (214, wedge_prof(116, 44, 40)), (262, wedge_prof(104, 40.5, 37)), (322, wedge_prof(83, 34, 31)), (392, wedge_prof(58, 26, 24))]
TRX = [q[WK.index('W')][0] for _, q in st]        # x of the trench wall at each station
def trench_wall(s, p, sx):
    # two decks look out of the equator trench; no windows behind its ribs or the docking collar
    y0, y1 = p[0][1], p[1][1]; n = int((y1-y0)/9); ribs = [y0+(i+.5)*(y1-y0)/n for i in range(n)]
    i = min(range(len(st)), key=lambda k: abs(st[k][0]-y0)); d = lambda k: math.degrees(math.atan2(TRX[k+1]-TRX[k], st[k+1][0]-st[k][0]))
    turn = (d(i-1)-d(i) if i else 0, d(i)-d(i+1) if i+2 < len(st) else 0)
    window_wall(s, p, 'E', 'S' if sx > 0 else 'P', turn=turn, blocked=lambda q: any(abs(q.y-r) < 1.4 for r in ribs) or abs(q.y-240) < 7, skip=lambda q: abs(q.y-240) < 9)      # docking collar at y=240
def hull_top(x, y):
    for (y0, a), (y1, b) in zip(st, st[1:]):
        if y0 <= y <= y1:
            k = (y-y0)/(y1-y0); g = [(lerp(a[i][0], b[i][0], k), lerp(a[i][1], b[i][1], k)) for i in range(4)]
            for (x0, z0), (x1, z1) in zip(g, g[1:]):
                if x0 <= abs(x) <= x1: return lerp(z0, z1, (abs(x)-x0)/(x1-x0))
    return -99
loft(cmd, st, WK, OFF, 19, stripe, wall=trench_wall)
def hull_low(x, y):      # height of the underside of the bow
    for (y0, a), (y1, b) in zip(st, st[1:]):
        if y0 <= y <= y1:
            g = [(lerp(p[0], q[0], (y-y0)/(y1-y0)), lerp(p[1], q[1], (y-y0)/(y1-y0))) for p, q in zip(a[6:], b[6:])]
            for (x0, z0), (x1, z1) in zip(g[1:], g):
                if x0 <= x <= x1: return lerp(z0, z1, (x-x0)/(x1-x0))-.6*math.hypot(1, (z1-z0)/(x1-x0))
def hull_bends(y):
    for (y0, a), (y1, b) in zip(st, st[1:]):
        if y0 <= y <= y1: return [lerp(p[0], q[0], (y-y0)/(y1-y0)) for p, q in zip(a[6:], b[6:])]
ln = Sec('FuelLines'); flight.fuel_shield(ln, hull_low, hull_bends); flight.thruster_covers(ln)      # a part of its own: so thin a thing would throw smudges over whole panels in the shading, which is worked out at their corners only
# twin prongs round the sensor well
for sx in (1, -1):
    cmd.mat(M.Diagonal((sx, 1, 1, 1)))
    def prong(xi, w, t, b, sl=3.6): m = (xi+w)/2; return [(xi, t*.8), (xi+3, t), (lerp(xi, w, .55), t), (w*.99, sl), (w-4, sl*.8), (w-4, -sl*.8), (w*.99, -sl), (lerp(xi, w, .6), -b), (xi+3, -b), (xi, -b*.8)]
    ps = [(388, prong(13, 59, 24.5, 22.5)), (430, prong(15, 48, 18, 17)), (470, prong(18, 37.5, 11.5, 11)), (494, prong(20, 31, 7, 7, 2)), (499.6, prong(21.5, 28, 4, 4, 1.2))]
    kd = 'FPPFMFPPF'
    for (y0, a), (y1, b) in zip(ps, ps[1:]):
        for i in range(len(a)):
            j = (i+1) % len(a); p = [(a[j][0], y0, a[j][1]), (b[j][0], y1, b[j][1]), (b[i][0], y1, b[i][1]), (a[i][0], y0, a[i][1])]
            if i == len(a)-1: machinery(cmd, p, .02, 1.6)
            elif kd[i] == 'P': plate(cmd, p, OFF, 13, paint=stripe)
            elif kd[i] == 'M': machinery(cmd, p, .03, 1.5)
            else: cmd.face(p, HULL, GREY)
    y, a = ps[-1]; cmd.face([(x, y, z) for x, z in a], HULL, DARK)
    cyl(cmd, (24.7, 480, 7), (24.7, 480, 24), .35, .12, 6, HULL, GREY)
    cmd.face([(27, 500, 1), (27, 500, -1), (23, 500, -1), (23, 500, 1)], WHITE)
cmd.mat(M())
# sensor well: stacked emitter behind the prongs
for i, (r, y) in enumerate(((11.5, 398), (9.5, 405), (7, 412))): cyl(cmd, (0, y-8, 0), (0, y, 0), r, r*.93, 24, MECH, GUN)
cyl(cmd, (0, 412, 0), (0, 413.2, 0), 5.4, 4.8, 24, STRIP, OFF); cyl(cmd, (0, 413, 0), (0, 452, 0), 1.1, .35, 8, HULL, GREY)
for a in range(4):
    c, sn = math.cos(a*math.pi/2+.785), math.sin(a*math.pi/2+.785); cyl(cmd, (c*9, 395, sn*9), (c*3, 436, sn*3), .5, .3, 6, HULL, GREY)
# trench structures at the equator
RIBS = []
def bay_rib(x, y, sx):
    """a rib of the trench near escape pods or an airlock, on either deck: it stands square to the wall, slim, at the nearest place that is clear of pods, locks and windows"""
    p = V((sx*x, y, 0)); near = [b for b in deckplan.BAYS if (V((*b[0].xy, 0))-p).length < 11.5]
    if not near: return False
    o, e, n, _, _ = min(near, key=lambda b: (V((*b[0].xy, 0))-p).length); o = V((*o.xy, 0)); U = lambda q: (V((q.x, q.y, 0))-o).dot(e); mine = lambda q: abs((V((q.x, q.y, 0))-o).dot(n)) < 3
    stop = [(U(c), 1.47) for c, d in deckplan.PODS if abs(c.z) < 5 and c.x*sx > 0 and mine(c)]+[(U(q[0]+q[1]*k), 1.95) for q in near for k in q[4]]+[(U(q), .80) for r in deckplan.ROOMS if r['area'] == 'Equator gallery' for q in r['wins'] if q.x*sx > 0 and mine(q)]+[(U(q), 2.4) for q in RIBS if q.x*sx > 0 and mine(q)]
    u0 = U(p); u = next((u for k in range(100) for u in (u0+k*.05, u0-k*.05) if all(abs(u-a) >= r-1e-6 for a, r in stop)), None)
    if u is None: print('RIB left out at', [round(q) for q in p]); return True
    c = o+e*u; RIBS.append(c); w = .34 if any(abs(u-a) < 1.75 and r == 1.47 for a, r in stop) else .62; old = cmd.M
    cmd.mat(M(((e.x, n.x, 0, c.x), (e.y, n.y, 0, c.y), (0, 0, 1, 0), (0, 0, 0, 1)))); box(cmd, (0, 1.2, -DIG/2), (w, 3.0, 7.5+DIG), HULL, GREY); [box(cmd, (0, 2.72, q), (w+.12, .10, .5), HULL, RUST) for q in (.4, 1.6, 2.8)]; cmd.mat(old); return True
if LOD < 2:
    for sx in (1, -1):
        cmd.mat(M.Diagonal((sx, 1, 1, 1)))
        for (y0, a), (y1, b) in zip(st, st[1:]):
            L = int((y1-y0)/9)
            for i in range(L):
                t = (i+.5)/L; y = lerp(y0, y1, t); x = lerp(a[4][0], b[4][0], t)
                if not bay_rib(x, y, sx): box(cmd, (x+1.9, y, -DIG/2), (4.4, 1.2, 7.6+DIG), HULL, GREY)
    cmd.mat(M())

if RIBS: print('RIBS beside pods and locks, x y:', [(round(c.x, 1), round(c.y, 1)) for c in RIBS if c.x > 0], 'port alike:', len(RIBS))

# ------------------------------------------------------------------ SUPERSTRUCTURE + BRIDGE
sup = Sec('Bridge'); ENV = []                       # outlines of the blocks with rooms in them: (area, bottom corners, top corners)
def tier(s, y0, y1, wr, wf, z0, z1, inset=5, front=14, col=OFF, kind='W', roof=True, cut=7):
    """stepped deckhouse: chamfered footprint, sloped front"""
    def ring(i, f, z): a, b, w, v = y0+i*.6, y1-f, wr-i, wf-i; return [(w-cut, a, z), (w, a+cut, z), (v, b-cut*1.6, z), (v-cut*1.2, b, z), (-v+cut*1.2, b, z), (-v, b-cut*1.6, z), (-w, a+cut, z), (-w+cut, a, z)]
    A, B = ring(0, 0, z0), ring(inset, front, z1); hollow_tier(A, B); kind == 'W' and ENV.append(('T', A, B))
    for i in range(8):
        j = (i+1) % 8; p = [A[i], A[j], B[j], B[i]]
        if kind == 'W':
            # port walls run in reverse so both sides of the ship match
            side = 'SSSFPPPA'[i]; ang = lambda q: (lambda a, b, c: math.degrees((V(b)-V(a)).xy.angle((V(c)-V(b)).xy)))(A[(q-1) % 8], A[q % 8], A[(q+1) % 8])
            if i == 0: feet.stand(s, [[A[k], A[(k+1) % 8], B[(k+1) % 8], B[k]] for k in range(8)], [cmd, s] if z0 < 30 else [s], .8 if z0 < 30 else .4)
            window_wall(s, p, 'T', side, i in (4, 5, 6), (ang(i), ang(i+1)), lambda q: q.z < hull_top(q.x, q.y)+1.7 or (55 < q.z < 67 and (q.x-38.5)**2+(q.y-176)**2 < 14), col)      # not behind the rising hull, nor behind the big dish's mast
        else: plate(s, p, col, 9, .5)
    if roof:
        s.face(B, HULL, shade(col, .8))
        flight.roof(s, B, col)
        for i in range(8):                       # parapet rim
            j = (i+1) % 8; a, b = V(B[i]), V(B[j]); d = (b-a).normalized(); n = V((0, 0, 1)); obox(s, (a+b)/2, d, n.cross(d), n, (b-a).length/2, .5, 1.1, HULL, shade(col, .7), .1, True)
    return B
tier(sup, 160, 322, 48, 26, 28, 56, 6, 30)
tier(sup, 168, 284, 35, 21, 56, 72, 4, 20, PALE)
tier(sup, 176, 252, 25, 17, 72, 84, 3, 13)
B = tier(sup, 182, 238, 21, 16, 84, 88, -1.5, -2, GREY, 'P', False)
# wraparound bridge glazing, brow leaning outward
def ring2(a, b, wr, wf, z, cut=6): return [(wr-cut, a, z), (wr, a+cut, z), (wf, b-cut*1.6, z), (wf-cut*1.2, b, z), (-wf+cut*1.2, b, z), (-wf, b-cut*1.6, z), (-wr, a+cut, z), (-wr+cut, a, z)]
r0, r1, r2, r3 = ring2(181, 240, 22.5, 17.5, 88), ring2(181, 242.5, 23.5, 18.8, 92), ring2(180, 245, 24.5, 20, 93), ring2(186, 232, 19, 14, 98)
sup.face(ring2(181, 240, 22.5, 17.5, 88)[::-1], HULL, GREY)
for i in range(8):
    j = (i+1) % 8
    sup.face([r0[i], r0[j], r1[j], r1[i]], GLASS if i in (1, 2, 3, 4, 5) else HULL, OFF if i in (1, 2, 3, 4, 5) else GREY)
    sup.face([r1[i], r1[j], r2[j], r2[i]], HULL, RUST); plate(sup, [r2[i], r2[j], r3[j], r3[i]], PALE, 8, .4)
    if i in (1, 2, 3, 4, 5) and LOD < 2:          # mullions
        a, b, c, d = map(V, (r0[i], r0[j], r1[j], r1[i])); L = (b-a).length; k = max(2, int(L/3))
        for m in range(k+1): cyl(sup, a.lerp(b, m/k), d.lerp(c, m/k), .22, None, 4, HULL, DARK, False)
sup.face(r3, HULL, PALE); plate(sup, [(-16, 194, 98), (16, 194, 98), (11, 220, 98), (-11, 220, 98)], PALE, 8, .6, .5)
# mast cluster (off-centre, workmanlike)
mast = flight.mast
DISHES = []; PIVOT = .42
def dish(s, foot, z, d, r, m, m1, col=PALE):
    """mast from foot, radius m there and m1 at the top, with a flange on the skin, a turning table and a fork. The bowl turns about a pivot PIVOT*r behind its vertex, straight over the mast; z = height of the vertex in the pose d it is drawn in"""
    d = V(d).normalized(); up = V((0, 0, math.copysign(1, z-foot[2]))); p = V((foot[0], foot[1], z-d.z*PIVOT*r)); top = p-up*.25*r; o = p+d*PIVOT*r; DISHES.append([list(p), r])
    cyl(s, foot, top-up*.08*r, m, m1, 16, HULL, OFF); LOD or cyl(s, foot, V(foot)+up*.06, m+.22, None, 24, HULL, GREY); cyl(s, top-up*.08*r, top, .24*r, None, 16, MECH, GUN)
    if LOD < 2:                              # fork: two cheeks on the table, a shaft between them at the pivot
        f = V((d.x, d.y, 0)).normalized(); a = f.cross(V((0, 0, 1))); obox(s, top+up*.03*r, a, f, up, .27*r, .12*r, .03*r, HULL, GREY)
        for k in (-1, 1): obox(s, top+a*k*.24*r+up*.16*r, a, f, up, .03*r, .08*r, .16*r, HULL, GREY)
        cyl(s, p-a*.29*r, p+a*.29*r, .05*r, None, 10, MECH, GUN)
    rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); old = s.M; s.mat(old @ M.Translation(o) @ rot)
    n = 20 >> LOD if LOD < 2 else 8; rings = [(0.02, 0), (.4, .07), (.75, .24), (1, .44)]
    for back in (0, 1):
        pts = [((math.cos(2*math.pi*i/n)*k*r), (math.sin(2*math.pi*i/n)*k*r), (z-.03*back)*r) for k, z in rings for i in range(n)]
        F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(3) for i in range(n)]
        s.shared(pts, F if back else [f[::-1] for f in F], HULL, GREY if back else col)
    cyl(s, (0, 0, 0), (0, 0, r*.55), r*.03, None, 5, HULL, GREY); cyl(s, (0, 0, -r*PIVOT), (0, 0, 0), r*.12, None, 8, MECH, GUN); box(s, (0, 0, r*.57), (r*.12,)*3, MECH, GUN); s.mat(old)
mast(sup, 7, 196, 97.5, 34, 1.2); mast(sup, -9, 201, 97.5, 20, .8); mast(sup, -5, 191, 97.5, 26, .7)
dish(sup, (-27.5, 176, 71), 86, (-.5, -.4, .8), 7, 1.4, 1.4)      # both stand clear of the tower, so that they can turn: limits in cad/equipment/dishes_limits.csv
dish(sup, (38.5, 176, 55), 71, (.8, -.3, .6), 9, 1.8, 1.8)

# ------------------------------------------------------------------ SPINE + CARGO
sp = Sec('Spine')
oct8 = lambda r, k=.42: [(0, r), (k*r, r), (r, k*r), (r, -k*r), (k*r, -r), (0, -r)]
loft(sp, [(-204, oct8(25)), (-40, oct8(25)), (154, oct8(25))], 'PPMPP', GREY, 14, None, (None, None))
loft(sp, [(132, oct8(27)), (152, oct8(40, .5))], 'PPPPP', OFF, 9, None, (MECH, MECH))
loft(sp, [(-196, oct8(36, .5)), (-174, oct8(28))], 'PPPPP', OFF, 9, None, (MECH, MECH))
SLOTS = [-148, -98, -48, 2, 52, 102]
for i, y in enumerate([-173, -123, -73, -23, 27, 77, 127]):   # ring frames
    loft(sp, [(y-3, oct8(33, .5)), (y+3, oct8(33, .5))], 'PPPPP', OFF, 12, None, (None, None))
    for e in (-1, 1):                                    # the frame is a ring: the cargo bays run through it
        for sx in (1, -1):
            for (a, b), (c, d) in zip(zip(oct8(33, .5), oct8(24.8)), zip(oct8(33, .5)[1:], oct8(24.8)[1:])): q = [(sx*x_, y+e*3, z_) for x_, z_ in (a, c, d, b)]; n_ = (V(q[1])-V(q[0])).cross(V(q[2])-V(q[0])); n_ = n_ if n_.length > 1e-6 else (V(q[2])-V(q[0])).cross(V(q[3])-V(q[0])); sp.face(q if n_.y*e > 0 else q[::-1], HULL, GREY)
    for sx in (1, -1):
        box(sp, (sx*57, y, 0), (52, 4.4, 5), HULL, GREY, .8); box(sp, (sx*83, y, 0), (4.5, 6, 74), HULL, GREY, .9)
        for sz in (1, -1): cyl(sp, (sx*30, y, sz*12), (sx*82, y, sz*33), 1.3, None, 8, HULL, GREY); box(sp, (sx*85.6, y, sz*30), (1, 1.6, 1.6), RED if sx < 0 else GREEN)
for sx in (1, -1):                                # longerons & braces
    for z in (37, 0, -37): box(sp, (sx*83, -23, z), (3.4, 306, 3.4), HULL, GREY, .7)
    if LOD < 2:
        for y in SLOTS:
            for z0, z1 in ((0, 37), (0, -37)): cyl(sp, (sx*84.2, y-22, z0), (sx*84.2, y+22, z1), .7, None, 6, HULL, GREY, False)
for x, r, c in ((-7, 1.8, GUN), (-2.5, 1.2, RUST), (4, 2.4, PALE), (9, 1, GUN)): cyl(sp, (x, -190, 26.5+r), (x, 142, 26.5+r), r, None, 10, HULL, c)
for x, r, c in ((-6, 2.2, GUN), (6, 2.2, GUN)): cyl(sp, (x, -190, -27-r), (x, 142, -27-r), r, None, 10, HULL, c)
dish(sp, (0, -208, -43), -74, (0, .3, -1), 9, 1.494, 1.1)      # sees the half of the sky that the ship hides from the two above
flight.spine_radiators(sp, [-173, -123, -73, -23, 27, 77, 127])
cg = Sec('CargoModules'); CR = random.Random(5); CC = [PALE, OFF, PALE, OFF, shade(OFF, .8), OFF, PALE, shade(OFF, .8)]
for sx in (1, -1):
    for iy, y in enumerate(SLOTS):
        for sz in (1, -1):
            if (sx, iy, sz) in ((1, 1, 1), (-1, 3, -1), (-1, 4, 1)): continue      # empty berths
            col = CR.choice(CC); c = V((sx*59, y, sz*19)); tank = (iy*3+(sx > 0)+(sz > 0)*2) % 7 == 0
            if tank:
                for k in (-1, 1):
                    cx = c+V((k*11, 0, 0)); cyl(cg, cx+V((0, -16, 0)), cx+V((0, 16, 0)), 10, None, 24, HULL, PALE, False)
                    for e in (-1, 1): cyl(cg, cx+V((0, e*16, 0)), cx+V((0, e*21, 0)), 10, 5, 24, HULL, GREY)
                    for yy in (-10, 0, 10): cyl(cg, cx+V((0, yy-.7, 0)), cx+V((0, yy+.7, 0)), 10.5, None, 24, HULL, GREY)
                continue
            w, l, h = 42, 42, 30; box(cg, c, (w-2, l-2, h-2), MECH, GREY, 2)
            x, yy, z = w/2-1, l/2-3, h/2-3
            cg.mat(M.Translation(c)); kw = dict(col=col, size=12, h=.8, gre=.15)
            plate(cg, [(x, -yy, -z), (x, yy, -z), (x, yy, z), (x, -yy, z)], **kw); plate(cg, [(-x, yy, -z), (-x, -yy, -z), (-x, -yy, z), (-x, yy, z)], **kw)
            x2 = w/2-3; zz = h/2-1
            plate(cg, [(-x2, -yy, zz), (x2, -yy, zz), (x2, yy, zz), (-x2, yy, zz)], **kw); plate(cg, [(-x2, yy, -zz), (x2, yy, -zz), (x2, -yy, -zz), (-x2, -yy, -zz)], **kw)
            for e in (-1, 1): box(cg, (0, e*13, 0), (w+.8, 2, h+.8), HULL, shade(GREY, .8), .6)
            cg.mat(M())

# round hatches of the spine bays, sheet S-149: 4.40 m clear, a ring 100 x 700 mm through the plate, half of it outside. A loaded berth has a tunnel with bellows to its container, an empty one a shut lid, a tank a lid with pipes
for sx in (1, -1):
    for iy, y in enumerate(SLOTS):
        for z in (5.6, -7.2):
            free = (sx, iy, 1 if z > 0 else -1) in ((1, 1, 1), (-1, 3, -1), (-1, 4, 1)); X = lambda x: V((sx*x, y, z)); n = 32 if LOD == 0 else 20
            cyl(sp, X(24.9), X(25.35), 2.3, None, n, HULL, shade(OCH, .9)); cyl(sp, X(24.95), X(25.06), 2.95, None, n, HULL, PALE)
            if free:
                cyl(sp, X(25.35), X(25.42), 2.1, 1.9, n, HULL, (.55, .06, .04)); LOD < 2 and [box(sp, X(25.46)+V((0, 1.55*math.cos(a), 1.55*math.sin(a))), (.14, .3, .3), HULL, GUN) for a in (.8, 2.37, 3.94, 5.5)]; continue
            if (iy*3+(sx > 0)+(z > 0)*2) % 7 == 0:                                                  # a tank: nobody walks in, two filling pipes go through the lid
                cyl(sp, X(25.35), X(25.42), 2.1, 1.9, n, HULL, OCH)
                for d in (-.8, .8):
                    P = [V((sx*x, y+d, q)) for x, q in ((25.4, z), (33., z), (33., 19 if z > 0 else -19), (38.4, 19 if z > 0 else -19))]
                    for a, b in zip(P, P[1:]): cyl(sp, a, b, .38, None, 12, HULL, GREY); LOD < 2 and cyl(sp, b-(b-a).normalized()*.55, b+(b-a).normalized()*.45, .56, None, 12, MECH, GUN)
                continue
            cyl(sp, X(25.35), X(38.6), 1.95, None, n, HULL, OFF, False)
            if LOD < 2:
                for x in (25.6, 38.0): cyl(sp, X(x-.25), X(x+.25), 2.2, None, n, HULL, GREY)
                for k in range(8): cyl(sp, X(30.6+.35*k), X(30.6+.35*k+.17), 2.1, None, n, MECH, GUN)
# ------------------------------------------------------------------ HANGAR (ventral, open to both sides)
hg = Sec('Hangar'); hd = Sec('HangarDressing')      # dressing = distant stand-in, hidden once the real interior loads
y0, y1, zt, zb, W = 172, 262, -33, -65, 52
def hw(y): return W-(y-y0)*.10
for (ya, yb) in ((y0, y0+14), (y1-14, y1)):                       # end blocks
    a, b = hw(ya), hw(yb); k = 9
    ya2 = ya+(6 if ya == y0 else 0); yb2 = yb-(8 if yb == y1 else 0)
    plate(hg, [(a, ya, zt), (b, yb, zt), (b-k, yb2, zb), (a-k, ya2, zb)][::-1], OFF, 10); plate(hg, [(-a, ya, zt), (-b, yb, zt), (-b+k, yb2, zb), (-a+k, ya2, zb)], OFF, 10)
    q = [(a, ya, zt), (-a, ya, zt), (-a+k, ya2, zb), (a-k, ya2, zb)] if ya == y0 else [(-b, yb, zt), (b, yb, zt), (b-k, yb2, zb), (-b+k, yb2, zb)]
    w_ = [q[2], q[3], q[0], q[1]] if ya == y0 else [q[2], q[3], q[0], q[1]]
    window_wall(hg, w_, 'H', 'A' if ya == y0 else 'F', turn=(60, 60), blocked=lambda p: p.z > -41.8, gap=1.7 if ya == y0 else 0.)      # gap = hangar stairs
    yi = yb if ya == y0 else ya; q = [(-hw(yi), yi, zt), (hw(yi), yi, zt), (hw(yi)-k, yi, zb), (-hw(yi)+k, yi, zb)]
    hd.face(q if ya == y0 else q[::-1], MECH, GUN)
    for sx in (1, -1):                       # rim of the block that stays visible past the interior's end wall
        q = [(sx*(hw(yi)-k-1.4), yi, zb), (sx*(hw(yi)-k), yi, zb), (sx*hw(yi), yi, zt), (sx*(hw(yi)-1.4), yi, zt)]; hg.face(q if (ya == y0) == (sx < 0) else q[::-1], HULL, OFF)
    for sx in (1, -1): box(hd, (sx*(hw(yi)-5), yi+(.4 if ya == y0 else -.4), -49), (1.2, .6, 19), BAY)
feet.stand(hg, [[(x0, a_, zt+10), (x1, b_, zt+10), (x1, b_, zt-10), (x0, a_, zt-10)] for (x0, a_), (x1, b_) in (((hw(y0), y0), (-hw(y0), y0)), ((-hw(y0), y0), (-hw(y1), y1)), ((-hw(y1), y1), (hw(y1), y1)), ((hw(y1), y1), (hw(y0), y0)))], [cmd], 0, feet.DOWN, .3)
ya, yb = y0+14, y1-14; a, b = hw(ya)-9, hw(yb)-9
for (a_, x0), (b_, x1) in (((y0+6, hw(y0)-9), (ya, a)), ((ya, a), (yb, b)), ((yb, b), (y1-8, hw(y1)-9))): plate(hg, [(-x0, a_, zb), (-x1, b_, zb), (x1, b_, zb), (x0, a_, zb)], OFF, 14, paint=lambda p, c: OCH if abs(p.y-218) < 8 else c)
hd.face([(-a, ya, zb+5), (a, ya, zb+5), (b, yb, zb+5), (-b, yb, zb+5)], HULL, GREY)
hd.face([(-a-8, ya, zt-3), (-b-8, yb, zt-3), (b+8, yb, zt-3), (a+8, ya, zt-3)], MECH, GUN)
for sx in (1, -1):
    hg.mat(M.Diagonal((sx, 1, 1, 1))); plate(hg, [(a, ya, zb), (b, yb, zb), (b, yb, zb+5), (a, ya, zb+5)], OCH, 8, .5); plate(hg, [(a+9, ya, zt-6), (b+9, yb, zt-6), (b+9, yb, zt+4), (a+9, ya, zt+4)], OFF, 9, .5)
    hg.face([(a+8, ya, zt-6), (b+8, yb, zt-6), (b+9, yb, zt-6), (a+9, ya, zt-6)], HULL, GREY)
hg.mat(M())
for i in range(5): x = -32+16*i; box(hd, (x, 217, -42.4), (1.4, 56, .8), BAY)
box(hd, (0, 217, -48), (16, 58, 24), HULL, GREY)                   # central control island, with the control room's real window band
for sx in (1, -1): box(hd, (sx*8.02, 219, -50.1), (.06, 21, 1.95), GLASS)
if LOD < 2:
    for sx in (1, -1):                                             # parked shuttles
        for y in (200, 218, 236):
            box(hd, (sx*27, y, -56.6), (11, 6, 4), HULL, PALE, 1.2); box(hd, (sx*25, y, -57.4), (5, 13, 1.2), HULL, RUST, .4); box(hd, (sx*32.6, y, -56), (.6, 3.6, 1.1), GLASS)

# ------------------------------------------------------------------ ENGINEERING
en = Sec('Engineering')
def eng(w, t, b, r=6): return [(0, t), (.5*w, t), (.82*w, .68*t), (w, .22*t), (w-r, .18*t), (w-r, -.2*b), (w, -.26*b), (.84*w, -.72*b), (.5*w, -b), (0, -b)]
es = [(-468, eng(80, 50, 46)), (-446, eng(98, 62, 56)), (-330, eng(100, 64, 58)), (-250, eng(92, 57, 52)), (-190, eng(58, 38, 34))]
band = flight.marks(-259.2)
loft(en, es, 'PPPFMFPPP', OFF, 19, band)
for y in (-430, -350, -275):                                        # structural bands
    t = 0 if y < -330 else (y+330)/80; w, tt, bb = 101-9*t, 65-7.5*t, 59-6.5*t; loft(en, [(y-4, eng(w, tt, bb, 3)), (y+4, eng(w, tt, bb, 3))], 'PPPPPPPPP', GREY, 14, None, (HULL, HULL))
oct9 = [(0, 43), (38.7, 43), (43, 38.7), (43, -38.7), (38.7, -43), (0, -43)]        # thrust collar: takes the push of the engines into the spine, and closes the hull over the front corners of the jump drive hall (x 38, z -36 to 40), which is wider than the hull here
loft(en, [(-213, oct9), (-187, oct9)], 'PPPPP', OFF, 9, None, (None, HULL)); feet.HOLES.append(((0, -208, -43), 1.75, [en], feet.DOWN))      # the mast of the dish below stands on the skin, not on the panels
VX, VY = halls.JUMP['vent']; cyl(en, (VX, VY, 57.9), (VX, VY, 60.2), .2, None, 12, HULL, (.80, .50, .05)); cyl(en, (VX, VY, 58.4), (VX, VY, 58.9), .5, None, 12, HULL, GREY); cyl(en, (VX-1.1, VY, 60.1), (VX+1.1, VY, 60.1), .2, None, 12, HULL, (.80, .50, .05))      # helium vent of the jump ring: blows both ways at once, so it does not push the ship
for X_, Y_ in halls.GEN_OUT: q = 1 if X_ > 0 else -1; cyl(en, (X_-q*.9, Y_, 71.2), (X_, Y_, 71.2), .11, None, 12, HULL, (.80, .50, .05)); cyl(en, (X_-q*.32, Y_, 71.2), (X_-q*.18, Y_, 71.2), .30, None, 12, HULL, GREY); cyl(en, (X_, Y_-.45, 71.2), (X_, Y_+.45, 71.2), .11, None, 12, HULL, (.80, .50, .05))      # overpressure outlets of the generator rooms
# dorsal reactor housing + radiators
B = [(-34, -440), (34, -440), (26, -232), (-26, -232)]
lo = [(x, y, 58 if y < -300 else 52) for x, y in B]; hi = [(x*.72, y+(8 if y < -300 else -26), 84) for x, y in B]
_k = [(66.-l_[2])/(h_[2]-l_[2]) for l_, h_ in zip(lo, hi)]; ENV.append(('R', [V(l_).lerp(V(h_), k_) for l_, h_, k_ in zip(lo, hi, _k)], hi))
for i in range(4):
    j = (i+1) % 4; q = [lo[i], lo[j], hi[j], hi[i]]
    if i == 0: machinery(en, q)
    else: window_wall(en, q, 'R', ' SFP'[i], i == 3, (90, 90), lambda p: p.z < 66.5 or flight.CHANNEL['y0'] < p.y < flight.CHANNEL['y1'])      # no windows behind the lid of the sodium pipes
plate(en, hi, OFF, 14, 1, .3)
flight.reactor_radiators(en)
def housing_x(y, z):      # side of the reactor housing
    a, b = (V(p).lerp(V(q), (z-p[2])/(q[2]-p[2])) for p, q in zip(lo[1:3], hi[1:3])); return lerp(a.x, b.x, (y-a.y)/(b.y-a.y))
flight.sodium_channel(en, housing_x, es); flight.belly_radiators(en, es); flight.ammonia_pipes(ln); flight.relief(en, es)
feet.stand(en, [[lo[i], lo[(i+1) % 4], hi[(i+1) % 4], hi[i]] for i in range(4)], [en])
mast(en, 0, -268, 84, 30, 1.2)
# ventral fuel tanks
for x in (-26, 0, 26):
    cyl(en, (x, -425, -61), (x, -285, -61), 11.5, None, 24, HULL, PALE, False); cyl(en, (x, -285, -61), (x, -273, -58), 11.5, 5, 24, HULL, GREY); cyl(en, (x, -437, -58), (x, -425, -61), 5, 11.5, 24, HULL, GREY)
    for y in range(-415, -285, 24): cyl(en, (x, y-1.2, -61), (x, y+1.2, -61), 12.2, None, 24, MECH, GUN)
# main engines
SOCK = []; IRIS = {}; NOZ = []; gl = Sec('EngineGlow')      # light of the engines in the bells: no part of the solid ship
import engines
def collar(s, x, y, z, r, L, n):
    """retaining ring that covers the iris pivots"""
    a, b = [(x+math.sin(2*math.pi*i/n)*.675*r, y-L*.80-.13*r, z+math.cos(2*math.pi*i/n)*.675*r) for i in range(n)], [(x+math.sin(2*math.pi*i/n)*.80*r, y-L*.80-.15*r, z+math.cos(2*math.pi*i/n)*.80*r) for i in range(n)]
    s.shared(a+b, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], HULL, GREY)
def engine(s, x, y, z, r, L, name, drv=DRIVE, kind=None):
    """bell opening toward -Y; exit plane at y-L. kind: a bell with fixed engines in it (engines.py). In the main bells they stand before an iris, the small ones have none"""
    flight.bell(s, x, y, z, r, L); NOZ.append([name, [x, y-L, z], r]); SOCK.append((name, (x, y-L, z)))
    n = 32 >> LOD if LOD < 2 else 8
    if kind:
        engines.inside(s, gl, kind, x, z, name)
        if kind == 'main': IRIS[name] = (r, L); LOD < 2 and collar(s, x, y, z, r, L, n)
        return
    prof = [(1.05, L), (.82, L*.84), (.72, L*.7), (.5, L*.45)]
    for (a, ya), (b, yb), m in zip(prof, prof[1:], (HULL, MECH, MECH)):   # lip + interior
        pts = [(x+math.sin(2*math.pi*i/n)*q*r, y-yy, z+math.cos(2*math.pi*i/n)*q*r) for q, yy in ((a, ya), (b, yb)) for i in range(n)]
        s.shared(pts, [(i, n+i, n+(i+1) % n, (i+1) % n) for i in range(n)], flight.METAL, flight.NICKEL if m == HULL else GUN)
    ring = lambda q, yy: [(x+math.sin(2*math.pi*i/n)*q*r, y-yy, z+math.cos(2*math.pi*i/n)*q*r) for i in range(n)]
    s.face(ring(.73, L*.66)[::-1], drv, OFF)
    if LOD < 2:
        collar(s, x, y, z, r, L, n)
        for q0, q1 in ((.24, .27), (.46, .49)):       # injector rings in front of the core
            a, b = [[(x+math.sin(2*math.pi*i/n)*q*r, y-L*.69, z+math.cos(2*math.pi*i/n)*q*r) for i in range(n)] for q in (q0, q1)]
            s.shared(a+b, [(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], HULL, DARK)
    IRIS[name] = (r, L)
for sx, nm in ((1, 'R'), (-1, 'L')): engine(en, sx*36, -464, 5, 29, 36, 'Thruster_Main_'+nm, kind='main')
for sx, nm in ((1, 'R'), (-1, 'L')): engine(en, sx*17, -464, -33, 11, 36, 'Thruster_Lower_'+nm, kind='lower')
engine(en, 0, -464, 38, 11.5, 36, 'Thruster_Upper', kind='upper')      # all five nozzles end at y -500: a shorter one would blow on its neighbours

# ------------------------------------------------------------------ NACELLES + PYLONS
def nacelle(name, sx):
    s = Sec(name); s.mat(M.Diagonal((sx, 1, 1, 1))); X, Z = 166, -20
    def pr(r, k=1.): return [(0, r*.95*k), (.5*r, r*.95*k), (r, .5*r*k), (r, .16*r*k), (r-3, .13*r*k), (r-3, -.13*r*k), (r, -.16*r*k), (r, -.5*r*k), (.5*r, -r*.95*k), (0, -r*.95*k)]
    base = s.M; s.mat(base @ M.Translation((X, 0, Z)))
    ns = [(-452, pr(19)), (-430, pr(25)), (-300, pr(27)), (-150, pr(25)), (-84, pr(20)), (-56, pr(12, .9))]
    loft(s, ns, 'PPPFMFPPP', OFF, 15, flight.marks(-124.8), (MECH, HULL))
    for side in (1, -1):                         # field-coil strips in the trench
        for i in range(12):
            y = -414+i*25; x = lerp(24, 25.2, min(1, (y+430)/130)) if y < -300 else lerp(24.2, 21.8, (y+300)/150)
            if y > -140: x = 19.5
            box(s, (side*(x-.6), y, 0), (3.2, 19, 3.4), STRIP); box(s, (side*(x), y+12.5, 0), (5.5, 3, 9), HULL, GREY, .5)
    # intake
    cyl(s, (0, -58, 0), (0, -48, 0), 9.5, 8, 24, MECH, GUN); cyl(s, (0, -48, 0), (0, -46.5, 0), 6.4, 5, 24, STRIP, OFF); cyl(s, (0, -47, 0), (0, -20, 0), .9, .2, 8, HULL, GREY)
    for i, y in enumerate((-400, -345, -290, -235, -180)):          # collars, open in the middle: the drive hall runs through them
        loft(s, [(y-2.5, pr(28.4)), (y+2.5, pr(28.4))], 'PPPPPPPPP', GREY, 14, None, (None, None)); a_, b_ = pr(28.4), pr(25)
        for e in (-1, 1):
            for k_ in (-1, 1):
                for j in range(len(a_)-1): q = [V((k_*x_, y+e*2.5, z_)) for x_, z_ in (a_[j], b_[j], b_[j+1], a_[j+1])]; n_ = (q[2]-q[0]).cross(q[3]-q[1]); n_.length > 1e-6 and s.face(q if n_.y*e > 0 else q[::-1], HULL, GREY)
    box(s, (0, -330, 27), (13, 150, 9), HULL, GREY, 2); box(s, (0, -300, -27), (10, 180, 8), MECH, GUN, 2)
    for i, y in enumerate(halls.ENERGY['bays']):                     # blow-out panels of the energy store in the nose, one for each flywheel
        w = lambda y: lerp(25, 20, (y+150)/66); d = V((w(y+4)-w(y-4), 8, 0)).normalized(); n = V((d.y, -d.x, 0))
        for j, z in enumerate((-7.2, 7.)):
            o = V((w(y), y, z)); obox(s, o, d, V((0, 0, 1)), n, 4.7, 3.1, 1.6, HULL, (.80, .50, .05), .12); obox(s, o+n*1.6, d, V((0, 0, 1)), n, 4.2, 2.65, .16, HULL, DARK, .1); [obox(s, o+n*1.76+d*e*2.8, V((0, 0, 1)), d, n, 2.5, .22, .14, HULL, GREY) for e in (-1, 1)]
            [cyl(s, o+n*1.58+d*a*4.45+V((0, 0, b*2.86)), o+n*1.76+d*a*4.45+V((0, 0, b*2.86)), .17, None, 8, MECH, GUN) for a in (-1, -.33, .33, 1) for b in (-1, 1)]
    s.mat(base); engine(s, X, -449, Z, 17, 26, 'Thruster_Nacelle_'+('R' if sx > 0 else 'L'))
    if sx < 0: SOCK[-1] = (SOCK[-1][0], (-X, SOCK[-1][1][1], Z))
    box(s, (X+27.6, -160, Z+8), (1.2, 2.5, 2.5), GREEN if sx > 0 else RED); box(s, (X+25, -440, Z+12), (1.2, 2.5, 2.5), WHITE)
    # pylons (fore + aft), diamond section
    for (ya, yb, za, zb) in ((-300, -246, 6, -10), (-412, -356, 6, -10)):
        xa, xb = 84, 146; sh = -14; ta, tb = 9, 6
        q = lambda x, a, b, z, t, d: [V((x, a+d, z)), V((x, lerp(a, b, .3)+d, z+t)), V((x, lerp(a, b, .8)+d, z+t)), V((x, b+d, z)), V((x, lerp(a, b, .8)+d, z-t)), V((x, lerp(a, b, .3)+d, z-t))]
        A, Bq = q(xa, ya, yb, za, ta, 0), q(xb, ya+8, yb-6, zb, tb, sh)
        for i in range(6): j = (i+1) % 6; plate(s, [A[i], Bq[i], Bq[j], A[j]], OFF if i != 1 else PALE, 13, .7, .2)
        two = lambda w: 2*max(1, round(w/9.6)); order = (0, 5, 4, 3, 2, 1); out_ = [feet.STAR, feet.PORT][::sx]
        feet.stand(s, [[A[(i+1) % 6], A[i], Bq[i], Bq[(i+1) % 6]] for i in order], [en], 1.7, out_[0], bays=two, border=False)      # in the recess of the hull: a collar over the ends of the pipes
        feet.stand(s, [[Bq[i], Bq[(i+1) % 6], A[(i+1) % 6], A[i]] for i in range(6)], [s], .8, out_[1], bays=two)
        for t in (.33, .66):
            C = [a.lerp(b, t) for a, b in zip(A, Bq)]
            for i in range(6): cyl(s, C[i], C[(i+1) % 6], 1.1, None, 6, HULL, GREY)
nacelle('Nacelle_R', 1); nacelle('Nacelle_L', -1)
if LOD == 0: feet.build()                     # before anything is cut: it goes by the numbers of the faces
import halls, carve
for sx in (1, -1):                           # the way down inside the aft pylon: through the side of the hull and the skin of the nacelle
    T = M(halls.nac_way(sx)); print('way to the nacelle, faces cut', carve.cut(en, T, (-4.5, 88, -5.2), (2.5, 101, 4.5)), carve.cut(next(q for q in Sec.all if q.name == ('Nacelle_R' if sx > 0 else 'Nacelle_L')), T, (-4.5, 137, -13.2), (2.5, 147, -7.1)))

# ------------------------------------------------------------------ TURRETS, RCS, DOCKING, LIGHTS
dt = Sec('Details')
TUR = []; TRUN = V((0, 3.2, 4.4)); GUNLEN = 12.5    # trunnion position in turret space (+Y = barrels, +Z = up)
def turret(name, o, n, fwd, k=1.):
    """fixed barbette here; the head and guns become their own nodes at export"""
    n = V(n).normalized(); y = V(fwd); y = (y-n*y.dot(n)).normalized(); x = y.cross(n); m = M.Translation(V(o)) @ M((x, y, n)).transposed().to_4x4() @ M.Scale(k, 4)
    dt.mat(m); cyl(dt, (0, 0, -2), (0, 0, 1.6), 5.4, 4.9, 16, MECH, GUN); dt.mat(M()); TUR.append((name, m, k))
def turret_parts():
    h, g = Sec('TurretHead'), Sec('TurretGuns'); del Sec.all[-2:]
    cyl(h, (0, 0, 1.5), (0, 0, 2.1), 4.6, 4.5, 16, HULL, GREY); box(h, (0, -1.4, 4), (7.4, 7.4, 4), HULL, GREY, 1.1)
    for x in (1, -1): box(h, (x*3.2, 3, 4.1), (.9, 3, 3), HULL, GREY, .3); box(h, (x*2.2, -2.6, 6.3), (1.2, 2.4, .8), MECH, GUN, .15)
    box(h, (0, -5.4, 4), (4.6, 1.4, 2.4), MECH, GUN, .3); box(h, (0, -.6, 6.3), (1.6, 1.6, .9), HULL, RUST, .2)
    cyl(g, (-2.7, 0, 0), (2.7, 0, 0), 1.25, None, 14, MECH, GUN)
    for x in (1.35, -1.35):
        cyl(g, (x, .2, 0), (x, 4.6, 0), .85, .75, 10, HULL, GREY); cyl(g, (x, 4.4, 0), (x, GUNLEN-1, 0), .5, .4, 8, HULL, DARK); cyl(g, (x, GUNLEN-1.2, 0), (x, GUNLEN, 0), .62, None, 8, MECH, GUN)
    return h, g
def on_hull(y, i, t, u=.0):    # point + normal on starboard command hull segment i
    for (y0, a), (y1, b) in zip(st, st[1:]):
        if y0 <= y <= y1:
            k = (y-y0)/(y1-y0); g = lambda j: V((lerp(a[j][0], b[j][0], k), y, lerp(a[j][1], b[j][1], k))); p, q = g(i), g(i+1); e0 = V((a[i][0], y0, a[i][1])); e1 = V((b[i][0], y1, b[i][1]))
            return p.lerp(q, t), (q-p).cross(e1-e0).normalized()*(-1 if (q-p).cross(e1-e0).dot(p+V((0, -y, 0))) < 0 else 1)
for y, i, t in ((372, 1, .45), (268, 1, .8), (212, 2, .4), (300, 7, .5), (225, 6, .55)):
    p, n = on_hull(y, i, t)
    for sx in (1, -1): turret(f'{y}_{"D" if i < 4 else "V"}_{"R" if sx > 0 else "L"}', (p.x*sx, p.y, p.z), (n.x*sx, n.y, n.z), (0, 1, 0), 1.25); SOCK.append((f'Turret_{y}_{"D" if i < 4 else "V"}_{"R" if sx > 0 else "L"}', (p.x*sx, p.y, p.z)))
for sx, nm in ((1, 'R'), (-1, 'L')): turret('Aft_D_'+nm, (sx*62, -400, 57*.86), (sx*.6, 0, .9), (0, -1, 0), 1.3); turret('Aft_V_'+nm, (sx*62, -291.5, -47), (sx*.6, 0, -.9), (0, 1, 0), 1.3)
for sx in (1, -1):
    for sz in (1, -1): flight.pod(dt, sx*29, 462, sz*13.4, sx, sz); flight.pod(dt, sx*85.3, -442, (36.8, -37.9)[sz < 0], sx, sz)
for sx, nm in ((1, 'R'), (-1, 'L')):              # docking collars at the equator
    cyl(dt, (sx*96, 240, 0), (sx*119, 240, 0), 6.2, None, 24, HULL, GREY); cyl(dt, (sx*119, 240, 0), (sx*120.5, 240, 0), 5, None, 24, HULL, OCH); cyl(dt, (sx*120.4, 240, 0), (sx*120.7, 240, 0), 3.4, None, 16, BAY); flight.dock(dt, sx*120.5, 240, 0, sx); SOCK.append(('Dock_'+nm, (sx*121, 240, 0)))
for y in (170, 206, 262, 322):
    for sx in (1, -1):
        p, n = on_hull(max(151, y), 2, .98); box(dt, (p.x*sx, y, p.z+1), (1.1, 1.1, 1.1), GREEN if sx > 0 else RED)
for i in range(7): box(dt, (0, 330+i*9, lerp(34, 26, (330+i*9-322)/70)+1.1), (.8, 3, .5), WHITE)
# hull markings
def flank_text(txt, size, yc, i, t, stn, sx, col, off=1.9):
    """lettering wrapped onto profile segment i of a loft, floating just above the armour plates"""
    if HULLONLY: return
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = cu.align_y = 'CENTER'; cu.resolution_u = max(1, 3-LOD); ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob)
    me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    def pt(co):
        y = yc+sx*co.x
        for (y0, a), (y1, b) in zip(stn, stn[1:]):
            if y0 <= y <= y1:
                k = (y-y0)/(y1-y0); g = lambda j: V((lerp(a[j][0], b[j][0], k)*sx, y, lerp(a[j][1], b[j][1], k))); p, q = g(i), g(i+1)
                n = V((abs((q-p).z)*sx, 0, abs((q-p).x))).normalized(); return p.lerp(q, t-co.y/(q-p).length)+n*off
    col = (.025, .03, .035)
    for p in me.polygons: dt.face([pt(me.vertices[k].co) for k in p.vertices], HULL, col)
    bpy.data.objects.remove(ob)
for sx in (1, -1): flank_text('PERIHELION', 18, 298, 2, .5, st, sx, DARK); flank_text('IX-07', 25, -390, 2, .5, es, sx, DARK)

# ------------------------------------------------------------------ IRIS BLADE (unit radius, pivot at the origin)
# A real lens diaphragm: N curved leaves hinged on a ring. Each leaf climbs along its length so neighbours overlap
# cyclically without intersecting. Rotating every leaf by 0..43.4 deg about its pivot takes the opening from .64r to .07r.
BLADES, RI, RO, RC = 14, .64, .90, .77
def iris_blade():
    s = Sec('IrisBlade'); Sec.all.pop(); n = 20 if LOD == 0 else 10; th = .006
    P = lambda k, q, dz: (math.sin(math.radians(k))*q, -(.10*(k+6)/141+dz), math.cos(math.radians(k))*q-RC)
    st_ = []
    for i in range(n+1):
        k = -6+141*i/n; e = min(1, (n-i)/n*7+.25, i/n*9+.45); m, h = RC, (RO-RI)/2*e     # rounded ends
        st_.append((k, m-h, m+h))
    for (k0, a0, b0), (k1, a1, b1) in zip(st_, st_[1:]):
        # bright bevels and dark contact lines on both long edges, so every leaf reads separately
        bands = ((0, .011, None), (.011, .035, (.05, .05, .06)), (.035, .5, (.42, .43, .47)))
        w0, w1 = b0-a0, b1-a1
        for d0, d1, c in bands:
            h0, h1 = (0 if d0 == 0 else th), th
            lim = lambda w, d: w/2 if d == .5 else min(d, w/2)
            s.face([P(k0, a0+lim(w0, d0), h0), P(k0, a0+lim(w0, d1), h1), P(k1, a1+lim(w1, d1), h1), P(k1, a1+lim(w1, d0), h0)][::-1], IRISM if c else IRISE, c or OFF)
            s.face([P(k0, b0-lim(w0, d1), h1), P(k0, b0-lim(w0, d0), h0), P(k1, b1-lim(w1, d0), h0), P(k1, b1-lim(w1, d1), h1)][::-1], IRISM if c else IRISE, c or OFF)
        s.face([P(k0, a0, 0), P(k0, b0, 0), P(k1, b1, 0), P(k1, a1, 0)], IRISM, (.3, .3, .35))
    return s

bridge_outline = [(-20.15, 203.3), (20.15, 203.3), (17.05, 230.25), (10.1, 239.55), (-10.1, 239.55), (-17.05, 230.25)]
ROOMS.append(dict(id='01BF01', type='Bridge', area='Bridge', deck=1, floor=88, side='forward', width=40.2, depth=36.2, height=3.7, fp=[V((*q, 88)) for q in bridge_outline], wins=[V((0, 241, 90))], status='modelled'))
for sx in (-1, 1): hollow_tier(*[[(sx*x, y, z) for x, y in ((3.5, 213.4), (11.7, 213.4), (11.7, 230.6), (3.5, 230.6))] for z in (86.6, 88.4)], 0.)      # the bridge's sunken crew pits (bridge.py)
for n, t, z, (x0, x1, y0, y1), hh in (('38HS01', 'Hangar bay A', -60, (8, 41.6, 186, 248), 18), ('38HP01', 'Hangar bay B', -60, (-41.6, -8, 186, 248), 18), ('38HC01', 'Ready room', -60, (-7.6, 7.6, 188.5, 211.5), 3.6), ('38HC02', 'Drive-through', -60, (-7.6, 7.6, 212, 222), 6.4), ('38HC03', 'Hangar workshop', -60, (-7.6, 7.6, 222.5, 245.5), 5.4), ('36HC01', 'Flight control', -52, (-7.6, 7.6, 203.4, 230.6), 3.5)):
    taper = .1*(y1-y0) if t.startswith('Hangar bay') else 0.      # the open side of the bays follows the hull, which gets narrower towards the bow: edge() in build_hangar.py
    ROOMS.append(dict(id=n, type=t, area='Hangar', deck=deck_no(z), floor=z, side={'S': 'starboard', 'P': 'port', 'C': 'centre'}[n[3]], width=round(y1-y0, 1), depth=round(x1-x0, 1), height=hh, fp=[V((x, y, z)) for x, y in ((x0, y0), (x1, y0), (x1-taper*(x1 > 8), y1), (x0+taper*(x0 < -8), y1))], wins=[], status='modelled'))
def env(area, z):
    """clear space inside the hull skin, floor to ceiling, on one deck of one block"""
    from shapely.geometry import Polygon
    if area == 'E': q = [(x, y) for x, (y, _) in zip(TRX, st)]; return Polygon(q+[(-x, y) for x, y in q[::-1]]).buffer(-SKIN, join_style=2)
    A, B = next((a, b) for k, a, b in ENV if k == area and a[0][2]-.1 <= z < b[0][2]-.1); at = lambda h: Polygon([V(a).lerp(V(b), (h-a[2])/(b[2]-a[2])).xy for a, b in zip(A, B)]); return at(z).intersection(at(z+3.4)).buffer(-SKIN, join_style=2)
for r in ROOMS: r['id'] in ('38HC01', '38HC03') and r.update(cut=[(.9, 194.95, 4.1, 202.6)] if r['id'] == '38HC01' else [(1.6, 234.75, 4.8, 245.5)])      # shafts of stairs A and D, with the lobby and the passage in front of them
PLAN = corridors.layout(ROOMS, [(x, y) for x, (y, _) in zip(TRX, st)], env, deckplan.shaped_windows); deckplan.draw_walls()
if not HULLONLY: deckplan.finish(OUT, PLAN)
if LOD == 0 and not HULLONLY: json.dump({k: [[[round(c, 3) for c in p] for p in q] for q in v] for k, v in deckplan.GLASS_AT.items()}, open(f'{OUT}/windows.json', 'w'))
if LOD == 0 and not HULLONLY: json.dump(dict(jets=[[list(a), list(b)] for a, b in flight.JETS], engines=[[n, list(next(q for m, q in SOCK if m == n)), r_] for n, _, r_ in NOZ], docks=[list(q) for n, q in SOCK if n.startswith('Dock')], dishes=DISHES, pods=[[list(a), list(b)] for a, b in deckplan.PODS]), open(f'{OUT}/outside.json', 'w'))      # for check_outside.py
if REN == 'plan': sys.stdout.flush(); os._exit(0)      # `python build_ship.py tex out 0 plan`: only the deck plan
for lo_, hi_ in corridors.volumes(PLAN): hollow_tier(lo_, hi_, 0.)
import halls
for h_, z0, z1 in ((halls.HALL, halls.HALL['z0']-.4, halls.HALL['z1']+.2), (halls.GARDEN, -1.7, halls.GARDEN['z1']+.3)): hollow_tier(*[[(x, y, z) for x, y in ((-h_['hx']-.3, h_['y0']-.2), (h_['hx']+.3, h_['y0']-.2), (h_['hx']+.3, h_['y1']+.3), (-h_['hx']-.3, h_['y1']+.3))] for z in (z0, z1)], 0.)      # the reactor hall and the garden
for n_, p_, z0, z1 in __import__('volumes').V:                                       # the end wall of the aft block at y -279 stands in the fuel rooms, and a wall at y -354 in a refuge of the reactor hall
    if n_.startswith(('propellant hall', 'oxygen room', 'shield tank', 'cistern', 'jump drive')) or (n_.endswith('reactor') and n_.startswith('refuge')): q = [(x, y) for x, y in list(p_.exterior.coords)[:-1]]; hollow_tier([(*k, z0-.03) for k in q], [(*k, z1+.03) for k in q], 0.)
u_ = halls.UNDER; pl = [(max(a[0], u_['wall']), a, b, b[0]) for a, b in zip(u_['plate'], u_['plate'][1:]) if b[0] > u_['wall']]          # the three reserve tanks end at the hull plate: nothing of them stands in the cold space under the cistern
for ya, a, b, yb in pl:
    n_ = max(1, math.ceil(abs(b[1]-a[1])/.15)); z_ = lambda y: a[1]+(b[1]-a[1])*(y-a[0])/(b[0]-a[0]); cu = [ya+(yb-ya)*i/n_ for i in range(n_+1)]      # in short steps: the bottom of such a piece is level, and it has to stay in the 0.65 m between the plate inside and the skin
    for c_, d_ in zip(cu, cu[1:]): hollow_tier(*[[(x, y, z) for x, y in ((-u_['knee'], c_), (u_['knee'], c_), (u_['knee'], d_), (-u_['knee'], d_))] for z in (max(z_(c_), z_(d_))-.18, u_['top']+.05)], 0.)
    for c_, d_ in zip(cu, cu[1:]):            # outboard of the knee the plate rises: the same in steps of a metre, as far as the side walls of the cistern
        for sx in (1, -1):
            for i in range(math.ceil(halls.CIST['hx']-u_['knee'])):
                xa, xb = u_['knee']+i, min(u_['knee']+i+1, halls.CIST['hx']); zb = max(z_(c_), z_(d_))+u_['rise']*(xb-u_['knee'])-.18
                if zb < u_['top']: hollow_tier(*[[(sx*x, y, z) for x, y in ((xa, c_), (xb, c_), (xb, d_), (xa, d_))][::sx] for z in (zb, u_['top']+.05)], 0.)
clip_all()

# ------------------------------------------------------------------ -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def img(f, data):
    i = bpy.data.images.load(f'{TEX}/{f}.png', check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
def mk(name, tex=None, base=(1, 1, 1), rough=.5, metal=0., em=None, es_=0., vc=False, emtex=None, clear=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; m.use_backface_culling = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links.new; N = nt.nodes.new
    b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if tex:
        t = N('ShaderNodeTexImage'); t.image = img(tex+'_base', False); a = N('ShaderNodeVertexColor'); a.layer_name = 'Color'
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        L(t.outputs[0], mx.inputs[6]); L(a.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
        o = N('ShaderNodeTexImage'); o.image = img(tex+'_orm', True); sp_ = N('ShaderNodeSeparateColor'); L(o.outputs[0], sp_.inputs[0]); L(sp_.outputs[1], b.inputs['Roughness']); L(sp_.outputs[2], b.inputs['Metallic'])
        n = N('ShaderNodeTexImage'); n.image = img(tex+'_normal', True); nm = N('ShaderNodeNormalMap'); L(n.outputs[0], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    if vc: a = N('ShaderNodeVertexColor'); a.layer_name = 'Color'; L(a.outputs[0], b.inputs['Base Color'])
    if emtex: t = N('ShaderNodeTexImage'); t.image = img(emtex, False); L(t.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = es_
    if clear: L(t.outputs[1], b.inputs['Alpha']); m.surface_render_method = 'BLENDED'
    if em: b.inputs['Emission Color'].default_value = (*em, 1); b.inputs['Emission Strength'].default_value = es_
    return m
mats = [mk('Hull', 'skin'), mk('HullWindows', 'walls'), mk('Machinery', 'bulkhead'), mk('BridgeGlass', None, (.02, .02, .02), .08, 0, (1, .72, .38), 2.2),
        mk('EngineCore', None, (0, 0, 0), 1, 0, (.16, .48, 1), 9), mk('FieldCoil', None, (0, 0, 0), 1, 0, (.10, .46, 1), 6), mk('BayLight', None, (0, 0, 0), 1, 0, (1, .80, .52), 8),
        mk('NavRed', None, (0, 0, 0), 1, 0, (1, .03, .02), 12), mk('NavWhite', None, (0, 0, 0), 1, 0, (1, 1, 1), 10), mk('NavGreen', None, (0, 0, 0), 1, 0, (.03, 1, .2), 10), mk('IrisBlade', None, (1, 1, 1), .42, .6, vc=True), mk('IrisEdge', None, (.55, .5, .46), .35, .8, (1, .40, .12), .55), None, None, None, None, mk('RoomWindow', None, (.02, .022, .026), .12, 0, None, 4, emtex='roomwindow_emissive'), mk('Radiator', None, (1, 1, 1), .45, 0, vc=True), mk('EngineMetal', None, (1, 1, 1), .38, .85, vc=True), mk('JetCore', None, (0, 0, 0), 1, 0, (.26, .62, 1), 14), mk('EngineGlow', None, (0, 0, 0), 1, 0, None, 9, emtex='jets', clear=True)]
if HULLONLY: mats = [mk('Collider', None, (.6, .6, .6))]*1
if HULLONLY: Sec.all.remove(dt); Sec.all.remove(gl)
root = bpy.data.objects.new('Perihelion', None); bpy.context.collection.objects.link(root); tris = 0; obs = []
blade = iris_blade() if LOD < 2 else None
tparts = () if HULLONLY else turret_parts()
for s in Sec.all+([blade] if blade else [])+list(tparts):
    me = bpy.data.meshes.new(s.name); me.from_pydata(s.v, [], s.f)
    used = [0] if HULLONLY else sorted(set(s.m)); mp = {m: i for i, m in enumerate(used)}
    for m in used: me.materials.append(mats[m])
    if not HULLONLY:
        uv = me.uv_layers.new(name='UVMap'); ca = me.color_attributes.new('Color', 'FLOAT_COLOR', 'CORNER')
        uvs = []; cols = []
        for p in me.polygons:
            m = s.m[p.index]; p.material_index = mp[m]; p.use_smooth = s.s[p.index]; n = p.normal
            u = V((0, 1, 0)) if abs(n.z) > .93 else V((0, 0, 1)).cross(n).normalized(); w = n.cross(u); k = SCALE.get(m, 64.); c = s.c[p.index]
            deck = m == WIN and abs(n.z) <= .93      # window rows sit on the true 4 m deck grid, even on sloped walls
            own = s.uvs.get(p.index); at = getattr(c, 'at', None); own = own or (at and [at(me.vertices[vi].co) for vi in p.vertices])
            for q_, vi in enumerate(p.vertices): co = me.vertices[vi].co; uvs += own[q_] if own else [co.dot(u)/k, (co.z if deck else co.dot(w))/k]; cols += [*c, 1.]
        uv.data.foreach_set('uv', uvs); ca.data.foreach_set('color', cols)
    if not HULLONLY:                        # tangents need triangles
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.triangulate(bm, faces=bm.faces); drop_slivers(bm, .006 if LOD else .002, (2., .006)); bm.to_mesh(me); bm.free()
    me.update(); me.calc_loop_triangles(); tris += len(me.loop_triangles)
    if s is blade: blade_mesh = me; continue
    ob = bpy.data.objects.new(s.name, me); bpy.context.collection.objects.link(ob); ob.parent = root; obs.append(ob)
    if s in tparts: ob.location = (V((0, 0, 3000)) + (TRUN if s is tparts[1] else V()))      # parked clear of the ship for the AO bake
allv = [v for s in Sec.all if s is not gl for v in s.v]; print('tris', tris, 'min', [round(min(v[i] for v in allv), 1) for i in range(3)], 'max', [round(max(v[i] for v in allv), 1) for i in range(3)])
if not HULLONLY:
    SOCK += [('Bridge_View', (0, 238, 89.7)), ('Hangar_Deck', (0, 188, -60)), ('Hangar_R', (56, 217, -48)), ('Hangar_L', (-56, 217, -48))]
    for n, p in SOCK: e = bpy.data.objects.new('Socket_'+n, None); e.location = p; bpy.context.collection.objects.link(e); e.parent = root

sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
# ambient occlusion baked into the vertex colours
if not HULLONLY:
    w = bpy.data.worlds.new('w'); sc.world = w; w.light_settings.distance = 35; sc.cycles.samples = 24 if LOD else 32
    whole = obs; obs = [o for o in obs if not o.name.startswith(('Pane_', 'FuelLines', 'EngineGlow'))]      # lit panes need no shading
    for o in whole: o.hide_render = o.name.startswith(('FuelLines', 'EngineGlow'))      # light throws no shadow
    for ob in obs: ob.data.color_attributes.new('AO', 'FLOAT_COLOR', 'CORNER'); ob.data.color_attributes.active_color = ob.data.color_attributes['AO']; ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; sc.render.bake.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='AO', target='VERTEX_COLORS')
    import numpy as np
    # the walls between the windows get theirs from rays that start clear of the window frames: baked at the corners of the openings, under the frames, it came out black and smeared across the wall
    from mathutils.bvhtree import BVHTree
    V_, F_ = [], []
    for s in Sec.all:
        if s.name.startswith(('Pane_', 'FuelLines')) or s in tparts or s is gl: continue
        b = len(V_); V_ += s.v; F_ += [[b+i for i in f] for f in s.f]
    tree = BVHTree.FromPolygons(V_, F_); rays = [(math.sqrt(t), 2.399963*i, math.sqrt(1-t)) for i in range(64) for t in ((i+.5)/64,)]; known = {}
    def sky(p, n):
        k = (*(round(x, 2) for x in p), *(round(x, 2) for x in n))
        if k not in known: a = n.orthogonal().normalized(); b = n.cross(a); o = p+n*.35; known[k] = sum(tree.ray_cast(o, a*(r*math.cos(t))+b*(r*math.sin(t))+n*h, 35)[0] is None for r, t, h in rays)/64
        return known[k]
    for ob in obs:
        me = ob.data; wi = [i for i, m in enumerate(me.materials) if m.name == 'HullWindows']; A = me.color_attributes['AO']
        for p in me.polygons if wi else ():
            if p.material_index != wi[0]: continue
            mid = p.center
            for l in p.loop_indices: q = me.vertices[me.loops[l].vertex_index].co; A.data[l].color = (sky(q+(mid-q)*min(.5, .3/max(.01, (mid-q).length)), p.normal),)*3+(1,)
    for ob in obs:
        A = ob.data.color_attributes['AO']; C = ob.data.color_attributes['Color']; n = len(A.data); a = np.empty(n*4, 'f'); c = np.empty(n*4, 'f'); A.data.foreach_get('color', a); C.data.foreach_get('color', c)
        a = a.reshape(-1, 4); c = c.reshape(-1, 4); c[:, :3] *= (.22+.78*np.clip(a[:, :1], 0, 1)**.8); C.data.foreach_set('color', c.ravel()); ob.data.color_attributes.remove(A); ob.data.color_attributes.active_color = ob.data.color_attributes['Color']; ob.select_set(False)
    obs = whole
    for o in whole: o.hide_render = False
if blade:                                    # instances share one mesh; rest pose = fully open
    from mathutils import Quaternion as Q
    for name, (x, y, z) in list(SOCK):
        if name not in IRIS: continue
        r_, L_ = IRIS[name]
        for i in range(BLADES):
            t = 2*math.pi*i/BLADES; o = bpy.data.objects.new(f'Iris_{name[9:]}_{i:02d}', blade_mesh); bpy.context.collection.objects.link(o); o.parent = root
            o.location = (x+math.sin(t)*RC*r_, y+.20*L_, z+math.cos(t)*RC*r_); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = Q((0, 1, 0), t); o.scale = (r_,)*3
if tparts:
    from mathutils.bvhtree import BVHTree
    def new(name, data, parent, mat): o = bpy.data.objects.new(name, data); bpy.context.collection.objects.link(o); o.parent = parent; o.matrix_local = mat; return o
    V_, F_ = [], []
    for s in Sec.all:
        if s is not gl: b = len(V_); V_ += s.v; F_ += [[b+i for i in f] for f in s.f]
    tree = BVHTree.FromPolygons(V_, F_); head, guns = (next(o for o in obs if o.name == s.name) for s in tparts); D = math.radians
    for name, m, k in TUR:
        # firing arc: for each 10 deg of yaw, the lowest elevation from which everything above is clear of the ship
        arc = []; rot = m.to_3x3().normalized()
        for yb in range(36):
            low = 90
            for el in range(85, -6, -5):
                ok = True
                for dy in (-4, 0, 4):
                    c = D(yb*10+dy); fw = V((-math.sin(c), math.cos(c), 0)); d = rot @ (fw*math.cos(D(el))+V((0, 0, math.sin(D(el))))); o = m @ (V((0, 0, TRUN.z))+fw*TRUN.y)
                    if tree.ray_cast(o+d*2.5*k, d, 1300)[0] is not None: ok = False; break
                if not ok: break
                low = el
            arc.append(float(low))
        print('arc', name, 'free yaw', sum(a < 90 for a in arc)*10, 'low-angle yaw', sum(a <= 10 for a in arc)*10, 'ahead', arc[0])
        yw = new(f'Turret_{name}_Yaw', head.data, root, m); yw['arc'] = arc
        gn = new(f'Turret_{name}_Guns', guns.data, yw, M.Translation(TRUN))
        for q, x in (('A', 1.35), ('B', -1.35)): new(f'Turret_{name}_Muzzle_{q}', None, gn, M.Translation((x, GUNLEN, 0)))
    for o in (head, guns): obs.remove(o); bpy.data.objects.remove(o)
os.makedirs(OUT, exist_ok=True); fn = f'{OUT}/perihelion_' + ('collider' if HULLONLY else f'lod{LOD}') + '.glb'
bpy.ops.export_scene.gltf(filepath=fn, export_format='GLB', export_yup=True, export_tangents=not HULLONLY, export_apply=False, export_animations=False, export_extras=True)
print(fn, os.path.getsize(fn)//1024, 'KB', 'nodes', len(obs), 'sockets', len(SOCK))

if REN:
    w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.035, .05, .08, 1); bg.inputs[1].default_value = 1
    def sun(d, e, c): l = bpy.data.lights.new('s', 'SUN'); l.energy = e; l.color = c; l.angle = .01; o = bpy.data.objects.new('s', l); o.rotation_euler = V(d).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o)
    sun((-.6, -.35, -.75), 4.2, (1, .95, .88)); sun((.7, .5, .35), .5, (.45, .6, 1))
    cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); cam.data.clip_end = 9000; bpy.context.collection.objects.link(cam); sc.camera = cam
    sc.render.resolution_x, sc.render.resolution_y = 1600, 900; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'
    views = {'front': ((640, 1000, 330), (10, 20, 0), 45), 'rear': ((-560, -1010, 260), (0, -60, 0), 45), 'side': ((1500, 0, 60), (0, 0, 0), 50), 'top': ((1, 0, 1500), (0, 0, 0), 50), 'bridge': ((190, 420, 150), (0, 215, 50), 40), 'name': ((420, 330, 150), (60, 300, 20), 60), 'belly': ((330, 520, -230), (0, 150, -20), 40)}
    pick = sys.argv[5].split(',') if len(sys.argv) > 5 else views
    for k in pick:
        p, t, f = views[k]; cam.location = p; cam.data.lens = f; cam.rotation_euler = (V(t)-V(p)).to_track_quat('-Z', 'Y').to_euler()
        if k == 'top': cam.rotation_euler = (0, 0, math.pi/2)
        sc.render.filepath = f'{REN}/{k}.png'; bpy.ops.render.render(write_still=True)
