"""Real insides for the rooms that take the shape of the hull: walls, floor, ceiling, door and window openings, lights, and plain furniture or
equipment by type. Every such room has its own outline, so they are built in place, in ship space, one node per room (`Shell_<room id>`) and one file per part of the ship.
Reads deck_plan.json, layout.json and windows.json. Writes shells_<part>.glb, shells_<part>_collider.glb and shells.json.   usage: python build_shells.py <texdir> <outdir> 0"""
from interior_kit import *
import json
from shapely.geometry import Polygon, LineString, Point, box as rect
from shapely.ops import unary_union
from mathutils.geometry import tessellate_polygon
PLAN = json.load(open(f'{OUT}/deck_plan.json')); GL = json.load(open(f'{OUT}/windows.json')); DOORS = {}; [DOORS.setdefault(q['room'], []).append(q) for d in json.load(open(f'{OUT}/layout.json')) for q in d['doors'] if q['kind'] == 'room']
H, SILL, HEAD, HALF, DOOR_TOP = 3.4, 1.25, 2.6, .45, 2.6
import links; LINK = links.places({r['id']: [V((p[0], -p[2])) for p in r['footprint']] for r in PLAN['rooms'] if r.get('shaped')})
KIND = {r['id']: r['type'] for r in PLAN['rooms']}
for a, b, m, n, g, no in LINK: DOORS.setdefault(a, []).insert(0, dict(p=tuple(m), n=tuple(-n), depth=g/2, w=1.1)); DOORS.setdefault(b, []).insert(0, dict(p=tuple(m), n=tuple(n), depth=g/2, w=1.1))
for m in (HULL, FLOOR): SCALE[m] = 4.
WOOD = (.33, .20, .11); GREENS = ((.10, .28, .08), (.16, .36, .10), (.08, .22, .10)); CUSHION = {'Corner lounge': (.50, .20, .10), 'Reading room': (.12, .26, .22), 'Winter garden': (.62, .52, .36), 'Lookout': (.10, .22, .36), 'Quiet room': (.25, .28, .40)}
TINT = {'Reading room': (.72, .66, .56), 'Corner lounge': (.78, .70, .60), 'Winter garden': (.76, .80, .72), 'Washroom': (.80, .84, .86), 'Locker room': (.70, .76, .80)}; TECH = ('riser', 'Switchgear', 'Battery', 'Chiller', 'plant', 'Warehouse', 'Crop', 'Freight', 'Parts', 'Repair', 'Cold', 'Electrical', 'Telecom', 'Air handling', 'Pump', 'Plant', 'store', 'Cleaners')
T3 = lambda q, z: V((q[0], q[1], z)); UP = V((0, 0, 1)); Z = [0]
def solid(s, c, o, t, n, w, d, h, mat, col, ch=0., z0=0.):
    """box w along the wall, d deep, h high; o = middle of its foot"""
    obox(s, T3(o, Z[0]+z0), T3(t, 0), T3(n, 0), UP, w/2, d/2, h, mat, col, ch, z0 > 0)
    if h+z0 > .3 and c: obox(c, T3(o, Z[0]+z0), T3(t, 0), T3(n, 0), UP, w/2, d/2, h, HULL, OFF)
class Room:
    def __init__(s, r):
        global H; H = r['height']      # 3.4 m, lower under the pond of the garden
        s.r = r; s.id, s.type, s.z = r['id'], r['type'], r['floor_y']; P = [V((p[0], -p[2])) for p in r['footprint']]
        if sum(a.x*b.y-b.x*a.y for a, b in zip(P, P[1:]+P[:1])) < 0: P = P[::-1]
        s.P = P; s.poly = Polygon([tuple(p) for p in P]); s.s, s.c = proto(f'Shell_{s.id}'), proto(f'ShellCollision_{s.id}'); s.tech = any(k in s.type for k in TECH); s.wall = TINT.get(s.type, shade(STEEL, 1.35) if s.tech else WARM); s.used = []; s.rg = random.Random(s.id); s.lamps = []; s.edges = []
        for a, b in zip(P, P[1:]+P[:1]): t = (b-a).normalized(); s.edges.append(dict(a=a, b=b, L=(b-a).length, t=t, n=V((-t.y, t.x)), cut=[], win=[], door=False))          # n points into the room
        s.door = None
        for d in DOORS.get(s.id, []):
            q = V(d['p'])+V(d['n'])*d['depth']; e = min(s.edges, key=lambda e: LineString([e['a'], e['b']]).distance(Point(q))+(0 if abs(V(d['n']).dot(e['n'])) > .9 else 9)); u = (q-e['a']).dot(e['t']); e['cut'].append((u-d['w']/2-.16, u+d['w']/2+.16, 0, DOOR_TOP, None)); e['door'] = True; s.door = (e['a']+e['t']*u, e['n']); s.used.append(Polygon([tuple(s.door[0]+e['t']*i+e['n']*j) for i, j in ((-.8, -.1), (.8, -.1), (.8, 1.3), (-.8, 1.3))]))
        for g in GL.get(s.id, []):
            g = [V(p) for p in g]; m = (g[0]+g[1])/2; w = (g[1]-g[0]).normalized().xy
            e = min((e for e in s.edges if abs(e['t'].dot(w)) > .99 and -.1 < (m.xy-e['a']).dot(e['t']) < e['L']+.1), key=lambda e: abs((m.xy-e['a']).dot(e['n'])), default=None)
            if e is None: print('window without a wall', s.id); continue
            u = (m.xy-e['a']).dot(e['t'])
            if e['t'].dot(w) < 0: g = [g[1], g[0], g[3], g[2]]
            e['cut'].append((u-HALF, u+HALF, SILL, HEAD, g)); e['win'].append(u)
    def shell(s):
        S, C, z = s.s, s.c, s.z; pts = [T3(p, z) for p in s.P]
        for up, zz, m, c in ((1, 0, FLOOR, WARM if not s.tech else GREY), (0, H, HULL, shade(STEEL, .8) if s.tech else shade(OFF, 1.05))):
            q = [p+UP*zz for p in pts]
            for tri in tessellate_polygon([q]):
                f = [q[i] for i in tri]; k = (f[1]-f[0]).cross(f[2]-f[0]).z
                if abs(k) > 1e-5: f = f if (k > 0) == bool(up) else f[::-1]; S.face(f, m, c); C.face(f)
        for e in s.edges:
            a, t, n, L = e['a'], e['t'], e['n'], e['L']; at = lambda u, h: T3(a+t*u, z+h); cut = sorted(e['cut'], key=lambda q: q[0]); us = [0.]+[v for q in cut for v in q[:2]]+[L]
            def w(u0, u1, h0, h1, col=None, mat=HULL):
                if u1-u0 > .004 and h1-h0 > .004: S.face([at(u0, h0), at(u1, h0), at(u1, h1), at(u0, h1)][::-1], mat, col or s.wall)
            for u0, u1 in zip(us[::2], us[1::2]):
                w(u0, u1, 0, .14, DARK, PAINT); w(u0, u1, .14, 1.05, shade(s.wall, .72)); w(u0, u1, 1.05, 1.10, GUN, PAINT); w(u0, u1, 1.10, H)
            for u0, u1, h0, h1, g in cut:
                if H > h1+.01: w(u0, u1, h1, H)
                if g is None: continue
                w(u0, u1, 0, .14, DARK, PAINT); w(u0, u1, .14, 1.05, shade(s.wall, .72)); w(u0, u1, 1.05, 1.10, GUN, PAINT); w(u0, u1, 1.10, h0); q = [at(u0, h0), at(u1, h0), at(u1, h1), at(u0, h1)]
                for i in range(4): j = (i+1) % 4; f = [q[i], q[j], g[j], g[i]]; S.face(f, PAINT, shade(OFF, .9))        # the deep reveal out to the glass
                for i in range(4):                                                     # frame round the opening
                    j = (i+1) % 4; mid = sum(q, V())/4; o = lambda p: p+(T3(t, 0)*math.copysign(.07, (p-mid).dot(T3(t, 0)))+UP*math.copysign(.07, (p-mid).z)); k = T3(n, 0)*.012; S.face([q[j]+k, q[i]+k, o(q[i])+k, o(q[j])+k][::-1], PAINT, GUN)
            f = [at(0, 0), at(L, 0), at(L, H), at(0, H)]
            if e['door']:
                x_ = [0.]+[v for q in cut if q[4] is None for v in (q[0]+.16, q[1]-.16)]+[L]
                for p, q, h0 in [(*k, 0) for k in zip(x_[::2], x_[1::2])]: q > p and C.face([at(p, h0), at(q, h0), at(q, H), at(p, H)][::-1])
            else: C.face(f[::-1])
        inner = s.poly.buffer(-.5); x0, y0, x1, y1 = s.poly.bounds; ax = max(s.edges, key=lambda e: e['L']); t, n = ax['t'], ax['n']; ctr = V((s.poly.centroid.x, s.poly.centroid.y)); R_ = max(x1-x0, y1-y0); small = s.poly.area < 14; step = (1.5, 1.5) if small else (3.2, 2.6); spots = []
        for i in range(-int(R_/step[0])-1, int(R_/step[0])+2):
            for j in range(-int(R_/step[1])-1, int(R_/step[1])+2):
                p = ctr+t*(i*step[0])+n*(j*step[1])
                if inner.contains(LineString([tuple(p-t*.6), tuple(p+t*.6)])): spots.append(p)
        if not spots: p = s.poly.representative_point(); spots = [V((p.x, p.y))]
        for p in spots: obox(S, T3(p, z+H-.05), T3(t, 0), T3(n, 0), UP, .62 if not small else .3, .10, .05, PAINT, GUN); q = z+H-.052; S.face([T3(p+t*i*(.58 if not small else .26)+n*j*.07, q) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))], BAY)
        k = max(1, len(spots)//5); s.lamps = [[p.x, z+2.9, -p.y] for p in spots[::k]][:6]
    def link(s, m, n, g, no, other):
        """the frame of a door into the next room, through both walls"""
        t = V((-n.y, n.x)); d = g/2+.05; z = s.z; X, Y = T3(t, 0), T3(n, 0); c = YEL if no else GUN; o = T3(m, z)
        for e in (-1, 1): obox(s.s, o+X*e*.70, X, Y, UP, .15, d, 2.72, HULL if no else PAINT, c); obox(s.c, o+X*e*.70, X, Y, UP, .15, d, 2.72, HULL, OFF)
        obox(s.s, o+UP*2.15, X, Y, UP, .56, d-.002, .57, PAINT, c, 0, True); obox(s.c, o+UP*2.15, X, Y, UP, .56, d, .57, HULL, OFF, 0, True); obox(s.s, o, X, Y, UP, .55, d, .008, MECH, STEEL); s.c.face([o+X*i*.55+Y*j*d for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::1 if X.cross(Y).z > 0 else -1])
        if no:                                                                              # the slot of the leaf, its edge, stripes and a handle on both sides
            obox(s.s, o+X*.548, X, Y, UP, .004, .06, 2.15, PAINT, BLK); obox(s.s, o+X*.543, X, Y, UP, .006, .036, 2.13, MECH, STEEL); obox(s.s, o-X*.548, X, Y, UP, .004, .06, 2.15, PAINT, BLK)
            for e in (-1, 1):
                for i in range(5): obox(s.s, o+X*(-.47+.235*i)+Y*e*(d+.10), X, Y, UP, .058, .06, .006, PAINT, BLK if i % 2 else YEL)
                obox(s.s, o-X*.70+Y*e*(d+.012)+UP*1.12, X, Y, UP, .08, .012, .30, PAINT, OFF); obox(s.s, o-X*.70+Y*e*(d+.04)+UP*1.16, X, Y, UP, .016, .025, .15, PAINT, (.6, .05, .03))
        for e, w in ((-1, other), (1, s.type)): text(s.s, w.upper(), .085, o+Y*e*(d+.004)+UP*2.50, UP.cross(Y*e), UP, PAINT, BLK if no else WHT); text(s.s, (no+'   KEEP CLEAR, IT WINS') if no else 'THROUGH HERE TO THE STAIRS' if e < 0 else 'DO NOT BLOCK WITH BOXES', .05, o+Y*e*(d+.004)+UP*2.36, UP.cross(Y*e), UP, PAINT, BLK if no else YEL)
    def free(s, o, t, n, w, d, gap=.0):
        g = Polygon([tuple(o+t*i*w/2+n*j*d/2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        if not s.poly.buffer(.012).contains(g) or any(g.buffer(gap).intersects(u) for u in s.used): return False
        s.used.append(g); return True
    def along(s, w, d, h, make, gap=.05, most=99, windows=None, edges=None):
        """rows of the same thing against the walls. windows: True = only under windows, False = never in front of one"""
        k = 0
        for e in sorted(edges or s.edges, key=lambda e: -e['L']):
            m = int((e['L']-.2)/(w+gap)); u0 = (e['L']-m*(w+gap))/2
            for i in range(m):
                u = u0+(i+.5)*(w+gap); near = any(abs(u-q) < w/2+.45 for q in e['win'])
                if windows is True and not near or windows is False and near or h > 1.2 and near or k >= most: continue
                o = e['a']+e['t']*u+e['n']*(d/2+.03)
                if s.free(o, e['t'], e['n'], w-.02, d-.02): make(o, e['t'], e['n'], k); k += 1
        return k
    def grid(s, w, d, make, dx, dy, most=99):
        """free-standing things on a grid, square to the longest wall"""
        e = max(s.edges, key=lambda e: e['L']); t, n = e['t'], e['n']; c = V((s.poly.centroid.x, s.poly.centroid.y)); k = 0
        for j in range(-9, 10):
            for i in range(-12, 13):
                o = c+t*i*dx+n*j*dy
                if k < most and s.poly.buffer(-.5).contains(Point(o)) and s.free(o, t, n, w, d, .75): make(o, t, n, k); k += 1
        return k
    def rows(s, w, d, aisle, make, most=999, wall=1.15):
        """long rows with aisles between them, along the longest wall; a way stays free all round"""
        e = max(s.edges, key=lambda e: e['L']); t, n = e['t'], e['n']; c = V((s.poly.centroid.x, s.poly.centroid.y)); inner = s.poly.buffer(-wall, join_style=2); k = 0
        U = [(V(q)-c).dot(t) for q in s.poly.exterior.coords]; N = [(V(q)-c).dot(n) for q in s.poly.exterior.coords]; m = max(1, int((max(N)-min(N)-2*wall+aisle)/(d+aisle))); l = max(1, int((max(U)-min(U)-2*wall)/w))
        for j in range(m):
            for i in range(l):
                o = c+t*((max(U)+min(U))/2+(i-(l-1)/2)*w)+n*((max(N)+min(N))/2+(j-(m-1)/2)*(d+aisle)); g = Polygon([tuple(o+t*a*w/2+n*b*d/2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]).buffer(-.02)
                if k < most and inner.contains(g) and not any(g.intersects(u) for u in s.used): s.used.append(g); make(o, t, n, k); k += 1
        return k
    def furnish(s):
        S, C, y, rg = s.s, s.c, s.type, s.rg; Z[0] = s.z; sol = lambda *a, **k: solid(S, C, *a, **k); deco = lambda *a, **k: solid(S, None, *a, **k); front = lambda o, n, d: o+n*d/2
        def led(o, t, z0, w, h, m, c=OFF): S.face([T3(o+t*i*w/2, s.z+z0+j*h) for i, j in ((1, 0), (-1, 0), (-1, 1), (1, 1))], m, c)
        def cabinet(w, d, h, col, lit):
            def f(o, t, n, k):
                sol(o, t, n, w-.03, d, h, PAINT, shade(col, rg.uniform(.92, 1.05)), .012); g = front(o, n, d); deco(g+n*.004, t, n, w-.12, .02, h-.25, PAINT, shade(col, .8), z0=.12); deco(g+n*.02+t*(w*.36), t, n, .03, .03, .22, PAINT, STEEL, z0=1.05)
                if lit: [led(g+n*.02+t*(i-1)*.09, t, h-.28, .035, .035, (GREEN, WHITE, RED if rg.random() < .1 else GREEN)[i]) for i in range(3)]
            return f
        def rack(o, t, n, k):
            sol(o, t, n, .6, .9, 2.1, PAINT, BLK, .008); g = front(o, n, .9)
            for i in range(9): deco(g, t, n, .5, .03, .16, PAINT, (GUN, DARK, GREY)[rg.randrange(3)], z0=.2+i*.2); [led(g+n*.019+t*(-.18+.05*j), t, .27+i*.2, .02, .02, GREEN if rg.random() < .8 else WHITE) for j in range(rg.randrange(2, 7))]
        def shelf(o, t, n, k):
            [sol(o+t*i*.76+n*j*.24, t, n, .04, .04, 2.1, PAINT, OCH) for i in (-1, 1) for j in (-1, 1)]
            for h in (.12, .72, 1.32, 1.92):
                deco(o, t, n, 1.54, .52, .03, PAINT, STEEL, z0=h); x = -.7
                while h < 1.9 and x < .45: w = rg.uniform(.25, .5); rg.random() < .85 and deco(o+t*(x+w/2), t, n, w-.04, .42, rg.uniform(.22, .5), PAINT, shade(rg.choice((OFF, BLUE, OCH, GREY, RUST)), rg.uniform(.7, 1)), .008, z0=h+.03); x += w
            obox(C, T3(o, s.z), T3(t, 0), T3(n, 0), UP, .78, .27, 2., HULL, OFF)
        def bench(col):
            def f(o, t, n, k): sol(o, t, n, 1.58, .56, .30, PAINT, WOOD); deco(o+n*.02, t, n, 1.54, .60, .13, CLOTH, col, .03, z0=.30); 
            return f
        def table(o, t, n, k): z = s.z; cyl(S, T3(o, z), T3(o, z+.03), .28, None, 16, PAINT, GUN); cyl(S, T3(o, z), T3(o, z+.70), .05, None, 10, PAINT, GUN); cyl(S, T3(o, z+.70), T3(o, z+.74), .55, None, 24, PAINT, WOOD); obox(C, T3(o, z), T3(t, 0), T3(n, 0), UP, .4, .4, .74, HULL, OFF)
        def chairs(col, m=3):
            def f(o, t, n, k):
                table(o, t, n, k); a0 = rg.uniform(0, 6)
                for i in range(m): a = a0+6.283*i/m; q = V((math.cos(a), math.sin(a))); p = o+q*.95; r_ = V((-q.y, q.x)); solid(S, C, p, r_, q, .56, .54, .42, CLOTH, col, .05); solid(S, None, p+q*.24, r_, q, .56, .12, .80, CLOTH, shade(col, .9), .04)
            return f
        def desk(o, t, n, k): sol(o, t, n, 1.38, .66, .04, PAINT, WOOD, z0=.70); [deco(o+t*i*.64, t, n, .04, .6, .70, PAINT, GUN) for i in (-1, 1)]; display(S, ('log', 'planet', 'decks', 'comms')[rg.randrange(4)], T3(o-n*.18, s.z+1.02), T3(-t, 0), UP, .5, .3, 0, .012); solid(S, C, o+n*.75, t, n, .46, .46, .45, CLOTH, (.12, .15, .2), .04); deco(o+n*.95, t, n, .44, .07, .9, CLOTH, (.12, .15, .2), .02)
        def planter(o, t, n, k):
            sol(o, t, n, 1.55, .6, .5, PAINT, shade(OFF, .9), .02); deco(o, t, n, 1.45, .5, .01, PAINT, (.05, .035, .02), z0=.5)
            for i in range(16): p = o+t*rg.uniform(-.65, .65)+n*rg.uniform(-.2, .2); a = rg.uniform(0, 6.28); l = V((math.cos(a), math.sin(a), 0)); h = rg.uniform(.25, .75); b = T3(p, s.z+.5); m = b+l*h*.25+UP*h*.6; tip = b+l*h*.6+UP*h; q = l.cross(UP)*.05; g = GREENS[rg.randrange(3)]; [S.face(f, PAINT, g) for f in ([b-q*.3, b+q*.3, m+q, m-q], [m-q, m+q, tip], [m-q, m+q, b+q*.3, b-q*.3], [tip, m+q, m-q])]
        def tank(r_, h, col):
            def f(o, t, n, k): z = s.z; cyl(S, T3(o, z+.15), T3(o, z+h), r_, None, 24, HULL, col); cyl(S, T3(o, z), T3(o, z+.15), r_*1.06, None, 16, PAINT, YEL); cyl(S, T3(o, z+h), T3(o, z+3.38), .07, None, 10, PAINT, STEEL); [cyl(S, T3(o, z+k_), T3(o, z+k_+.05), r_*1.02, None, 24, PAINT, GUN) for k_ in (.5, h-.35)]; obox(C, T3(o, z), T3(t, 0), T3(n, 0), UP, r_*.85, r_*.85, h, HULL, OFF)
            return f
        def pump(o, t, n, k):
            z = s.z; sol(o, t, n, 1.5, .8, .15, PAINT, GREY); cyl(S, T3(o-t*.55, z+.5), T3(o+t*.15, z+.5), .22, None, 18, MECH, (BLUE, RUST, GREENS[2])[k % 3]); cyl(S, T3(o+t*.15, z+.5), T3(o+t*.4, z+.5), .30, None, 18, MECH, STEEL); [deco(o-t*x, t, n, .1, .4, .25, PAINT, GUN, z0=.15) for x in (.4, 0)]; cyl(S, T3(o+t*.3, z+.75), T3(o+t*.3, z+3.38), .08, None, 12, PAINT, (OCH, BLUE)[k % 2]); obox(C, T3(o, z), T3(t, 0), T3(n, 0), UP, .7, .35, .8, HULL, OFF)
        def ahu(L_, d_=1.6, h_=2.1):
            def f(o, t, n, k):
                sol(o, t, n, L_, d_, .12, PAINT, DARK); g = o+n*d_/2; m = max(2, round(L_/.95))
                for i in range(m): p = o+t*(-L_/2+(i+.5)*L_/m); sol(p, t, n, L_/m-.02, d_, h_-.12, PAINT, shade(OFF, 1.05), .012, z0=.12); q = p+n*d_/2; deco(q+n*.004, t, n, L_/m-.16, .02, h_-.4, PAINT, shade(OFF, .85), z0=.26); deco(q+n*.02+t*(L_/m*.36), t, n, .03, .04, .14, PAINT, BLK, z0=1.0)
                display(S, 'life', T3(g+n*.012-t*(L_/2-.45), s.z+1.55), T3(-t, 0), UP, .26, .18, 3, .012)
                for i, x in enumerate((-L_*.32, L_*.32)): deco(o+t*x, t, n, 1.0, .5, 3.38-h_, PAINT, STEEL, z0=h_)
            return f
        def stall(o, t, n, k): [sol(o+t*i*.46, t, n, .03, 1.45, 2.05, PAINT, BLUE, z0=.0) for i in (-1, 1)]; deco(o+n*.72, t, n, .62, .03, 1.85, PAINT, shade(BLUE, 1.5), z0=.15); solid(S, None, o-n*.45, t, n, .38, .5, .40, PAINT, WHT, .05)
        def basin(o, t, n, k): deco(o, t, n, .62, .48, .14, PAINT, WHT, .03, z0=.72); deco(o-n*.2, t, n, .5, .02, .7, FOIL, OFF, z0=1.15); cyl(S, T3(o-n*.17, s.z+.86), T3(o-n*.17, s.z+1.0), .015, None, 8, PAINT, STEEL); obox(C, T3(o, s.z), T3(t, 0), T3(n, 0), UP, .3, .24, .86, HULL, OFF)
        def pipes(cols):
            def f(o, t, n, k): r_ = (.10, .08, .06, .05)[k % 4]; cyl(S, T3(o, s.z), T3(o, s.z+H), r_, None, 14, PAINT, cols[k % len(cols)]); deco(o-n*.1, t, n, .3, .06, .05, PAINT, GUN, z0=1.1); deco(o-n*.1, t, n, .3, .06, .05, PAINT, GUN, z0=2.6)
            return f
        def crops(o, t, n, k):
            """a rack of three planted levels, 2.4 x 1.2 m, lit from the level above"""
            for i in (-1, 1): [deco(o+t*i*1.17+n*j*.56, t, n, .05, .05, 2.75 if H > 3 else 1.95, PAINT, OFF) for j in (-1, 1)]
            g = GREENS[(hash(s.id[-2:]) if False else sum(map(ord, s.id)))%3]
            for h in (.30, 1.12, 1.94) if H > 3 else (.30, 1.12):
                deco(o, t, n, 2.36, 1.14, .10, PAINT, OFF, z0=h); led(o, t, h+.76, .02, .02, WHITE); S.face([T3(o+t*i*1.1+n*j*.07, s.z+h+.77) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))], BAY)
                for q in range(6):
                    p = o+t*(-.98+q*.39); y_ = rg.uniform(.22, .42); b = T3(p, s.z+h+.10); L_, N_ = T3(t, 0)*.19, T3(n, 0)*rg.uniform(.42, .52); u = UP*y_; c_ = shade(g, rg.uniform(.8, 1.25))
                    for f in ([b-L_*.5, b-L_-N_+u*.7, b-N_*.3+u], [b+L_*.5, b+N_*.3+u, b+L_+N_+u*.7], [b-L_-N_+u*.7, b+L_-N_+u*.75, b+u], [b+L_+N_+u*.7, b-L_+N_+u*.72, b+u], [b+L_-N_+u*.75, b+L_+N_+u*.7, b+u], [b-L_+N_+u*.72, b-L_-N_+u*.7, b+u]): S.face(f, PAINT, c_); S.face(f[::-1], PAINT, shade(c_, .7))
            obox(C, T3(o, s.z), T3(t, 0), T3(n, 0), UP, 1.2, .6, 2.6, HULL, OFF)
        def pallets(o, t, n, k):
            """pallet racking, 2.7 x 1.1 m, three levels"""
            for i in (-1, 1): [deco(o+t*i*1.30+n*j*.5, t, n, .09, .08, 2.9, PAINT, BLUE) for j in (-1, 1)]
            for h in (.0, 1.05, 2.05):
                if h: [deco(o+n*j*.5, t, n, 2.6, .05, .11, PAINT, OCH, z0=h) for j in (-1, 1)]
                for i in (-1, 1):
                    if rg.random() < .86: deco(o+t*i*.64, t, n, 1.16, 1.0, .12, PAINT, WOOD, z0=h+.11); deco(o+t*i*.64, t, n, rg.uniform(.95, 1.12), .94, rg.uniform(.35, .72), PAINT, shade(rg.choice((OFF, GREY, BLUE, OCH, RUST, GREENS[2])), rg.uniform(.7, 1.05)), .012, z0=h+.23)
            obox(C, T3(o, s.z), T3(t, 0), T3(n, 0), UP, 1.35, .55, 2.9, HULL, OFF)
        def gear(o, t, n, k): cabinet(1.0, 1.4, 2.3, (.50, .54, .57), True)(o, t, n, k); g = front(o, n, 1.4); deco(g+n*.012, t, n, .5, .02, .34, PAINT, BLK, z0=1.55); deco(o, t, n, .8, 1.0, .25, PAINT, GUN, z0=2.3)
        def battery(o, t, n, k):
            sol(o, t, n, 1.16, .7, 2.1, PAINT, GUN, .01); g = front(o, n, .7)
            for i in range(5): deco(g, t, n, 1.06, .03, .33, PAINT, (.16, .24, .20), z0=.12+i*.39); led(g+n*.02+t*.44, t, .26+i*.39, .03, .03, GREEN)
        def chiller(o, t, n, k):
            z = s.z; sol(o, t, n, 4.4, 1.7, .2, PAINT, GREY); [cyl(S, T3(o-t*2.0+n*y_, z+h_), T3(o+t*2.0+n*y_, z+h_), r_, None, 20, MECH, c_) for y_, h_, r_, c_ in ((-.42, .72, .42, BLUE), (.42, .72, .42, RUST))]; cyl(S, T3(o-t*.9, z+1.62), T3(o+t*.7, z+1.62), .38, None, 20, MECH, STEEL); sol(o+t*1.5, t, n, .8, .5, 1.0, PAINT, OFF, .01, z0=1.2)
            [cyl(S, T3(o-t*1.7+n*y_, z+1.1), T3(o-t*1.7+n*y_, z+3.38), .11, None, 12, PAINT, c_) for y_, c_ in ((-.42, BLUE), (.42, RUST))]; obox(C, T3(o, z), T3(t, 0), T3(n, 0), UP, 2.2, .85, 2.0, HULL, OFF)
        def worktable(o, t, n, k):
            sol(o, t, n, 2.2, .85, .08, MECH, STEEL, z0=.84); [deco(o+t*i*.95, t, n, .12, .7, .84, PAINT, GUN) for i in (-1, 1)]; deco(o+t*rg.uniform(-.7, .7), t, n, rg.uniform(.25, .6), .4, rg.uniform(.12, .4), PAINT, rg.choice((OCH, BLUE, RUST, GREY)), .01, z0=.92)
        def seat(col):
            def f(o, t, n, k): sol(o, t, n, .54, .5, .44, CLOTH, col, .03); deco(o+n*.23, t, n, .52, .07, .85, CLOTH, shade(col, .9), .02)
            return f
        def mat(col):
            def f(o, t, n, k): deco(o, t, n, 1.9, .9, .05, CLOTH, col, .01)
            return f
        def treadmill(o, t, n, k): sol(o, t, n, .85, 1.8, .22, PAINT, BLK, .02); [deco(o+t*i*.36-n*.75, t, n, .05, .05, 1.1, PAINT, STEEL, z0=.2) for i in (-1, 1)]; display(S, 'life', T3(o-n*.78, s.z+1.32), T3(-t, 0), UP, .5, .3, 0, .012)
        def pod(o, t, n, k): sol(o, t, n, 2.1, 2.6, 1.9, PAINT, shade(OFF, .9), .06); g = front(o, n, 2.6); deco(g, t, n, .9, .03, 1.6, PAINT, DARK, z0=.12); deco(o, t, n, 1.5, 1.9, .25, PAINT, BLUE, z0=1.9)
        def court():
            """lines of a playing field on the floor"""
            r_ = s.poly.buffer(-1.0, join_style=2); q = [V(p) for p in list(r_.exterior.coords)[:-1]]
            for a, b in zip(q, q[1:]+q[:1]):
                if (b-a).length > .5: u = (b-a).normalized(); m = V((-u.y, u.x))*.04; S.face([T3(p, s.z+.004) for p in (a-m, b-m, b+m, a+m)], PAINT, OFF)
        def screen():
            e = max(s.edges, key=lambda e: (not e['door'], e['L'])); m = (e['a']+e['b'])/2+e['n']*.06; display(S, 'planet', T3(m, s.z+1.9), T3(e['t'], 0), UP, 3.0, 1.6, 0, .03)
        back = [e for e in s.edges if not e['door']]; col = CUSHION.get(y, (.3, .3, .35))
        if y == 'Air handling room':
            for L_ in (6.2, 5.2, 4.2, 3.2, 2.4):
                if s.along(L_, 1.6, 2.1, ahu(L_), most=1): break
            s.along(.8, .5, 2.0, cabinet(.8, .5, 2.0, GREY, True), most=2); s.along(1.5, .8, .9, pump, most=2)
        elif y in ('Electrical room', 'Power riser'): s.along(.8, .6, 2.1, cabinet(.8, .6, 2.1, (.52, .56, .58), True), edges=back, most=14)
        elif y in ('Telecom room', 'Data riser'): s.along(.62, .92, 2.1, rack, edges=back, most=8) or s.along(.62, .92, 2.1, rack, most=3)
        elif y in ('Pump room', 'Tank room'): s.along(1.5, .85, 1.0, pump, gap=.5, most=6); s.along(1.5, 1.5, 2.1, tank(.6, 2.2, OFF), most=2)
        elif y == 'Crop hall': s.rows(2.4, 1.2, 1.15, crops); s.along(.8, .6, 1.9, cabinet(.8, .6, 1.9, OFF, True), most=2)
        elif y in ('Warehouse', 'Cold room'): s.rows(2.7, 1.1, 1.9, pallets)
        elif y == 'Parts store': s.rows(1.62, .55, 1.3, shelf)
        elif y == 'Freight lobby': s.rows(2.7, 1.1, 3.2, pallets, wall=1.6)
        elif y == 'Switchgear room': s.rows(1.0, 1.4, 1.9, gear, wall=1.3); s.along(.8, .5, 2.0, cabinet(.8, .5, 2.0, GREY, True), most=4)
        elif y == 'Battery room': s.rows(1.18, .7, 1.25, battery)
        elif y == 'Chiller room': s.rows(5.4, 1.7, 1.7, chiller, 6, 1.5); s.along(1.5, .85, 1.0, pump, gap=.7, most=6); s.along(.8, .5, 2.0, cabinet(.8, .5, 2.0, GREY, True), most=3)
        elif y == 'Water plant': s.rows(2.6, 1.9, 1.5, tank(.9, 2.7, shade(BLUE, 1.6)), 10, 1.6); s.along(1.5, .85, 1.0, pump, gap=.6, most=8); s.along(.8, .5, 2.0, cabinet(.8, .5, 2.0, GREY, True), most=3)
        elif y == 'Recycling plant': s.rows(3.6, 1.6, 1.8, ahu(3.2, 1.5, 1.9), 4, 1.5); s.rows(2.4, 1.9, 1.5, tank(.8, 2.5, shade(GREENS[2], 1.5)), 6, 1.5); s.along(1.5, .85, 1.0, pump, gap=.6, most=6)
        elif y == 'Harvest room': s.rows(2.6, .85, 1.6, worktable); s.along(1.6, .55, 2.1, shelf, most=8)
        elif y == 'Repair shop': s.rows(2.8, .85, 2.0, worktable, 16); s.along(1.6, .55, 2.1, shelf, most=8); s.along(.8, .6, 1.9, cabinet(.8, .6, 1.9, OCH, False), most=6)
        elif y == 'Quarantine room': s.rows(3.0, 2.6, 2.0, pod, 6, 1.6); s.along(.75, .5, .9, basin, most=3); s.along(.8, .5, 2.0, cabinet(.8, .5, 2.0, OFF, True), most=5)
        elif y == 'Muster hall': screen(); s.rows(.58, .5, .75, seat((.16, .24, .36)), 190, 1.3)
        elif y == 'Training room': screen(); s.rows(1.7, 1.45, .6, desk, 24, 1.3)
        elif y == 'Market hall': s.along(2.2, .9, 1.0, worktable, gap=.5, most=12); s.grid(2.5, 2.5, chairs((.62, .30, .10), 4), 3.4, 3.2, 8)
        elif y == 'Sports hall': court(); s.along(1.6, .5, .45, bench((.20, .30, .42)), most=8)
        elif y == 'Fitness room': s.along(1.1, 1.9, 1.0, treadmill, most=4); s.grid(1.9, .9, mat((.18, .30, .38)), 2.3, 1.5, 4)
        elif y == 'Music room': s.rows(.7, .6, .8, seat((.36, .12, .12)), 40, 2.4); s.along(1.6, .6, .45, bench((.36, .12, .12)), most=6)
        elif y in ('Club room', 'Pilot mess'): s.along(1.6, .6, .45, bench((.45, .22, .12)), most=12); s.grid(2.5, 2.5, chairs((.45, .22, .12) if y == 'Club room' else (.14, .22, .34), 4), 3.4, 3.1, 14); s.along(1.6, .55, 2.1, shelf, most=3)
        elif y == 'Simulator room': s.grid(2.1, 2.6, pod, 3.0, 3.4, 3); s.along(.62, .92, 2.1, rack, most=3)
        elif y == 'Suit room': s.along(.8, .6, 2.1, cabinet(.8, .6, 2.1, (.62, .60, .56), True), most=14); s.grid(1.6, .45, lambda o, t, n, k: sol(o, t, n, 1.6, .42, .44, PAINT, WOOD, .02), 2.2, 1.9, 3)
        elif y == 'Plant room': s.grid(1.8, 1.8, tank(.85, 2.6, shade(OFF, .95)), 3.4, 3.4, 4); s.grid(3.2, 1.6, ahu(3.2, 1.5, 1.9), 5.0, 3.2, 4); s.along(1.5, .85, 1.0, pump, gap=.7, most=6); s.along(.8, .6, 2.1, cabinet(.8, .6, 2.1, (.52, .56, .58), True), most=5)
        elif y in ('Wet riser', 'Aft riser'): s.along(.36, .34, 2.1, pipes((BLUE, RUST, GREENS[2], STEEL, OCH, (.5, .06, .05))), edges=back, most=12)
        elif 'store' in y or y == 'Cleaners room': s.along(1.6, .55, 2.1, shelf, windows=False)
        elif y == 'Locker room': s.along(.42, .5, 1.95, cabinet(.42, .5, 1.95, (.24, .38, .48), False), most=60); s.grid(1.6, .45, lambda o, t, n, k: sol(o, t, n, 1.6, .42, .44, PAINT, WOOD, .02), 2.2, 1.9, 6)
        elif y == 'Washroom': s.along(.98, 1.5, 2.05, stall, gap=0, edges=[max(back, key=lambda e: e['L'])], most=6); s.along(.75, .5, .9, basin, most=5)
        elif y == 'Study': s.along(1.4, .7, 1.1, desk, gap=.25, most=10)
        elif y == 'Quiet room': s.along(1.6, .6, .45, bench(col), most=6); s.grid(2.4, 2.4, chairs(col, 3), 3.0, 3.0, 3)
        elif y == 'Reading room': s.along(1.6, .6, .45, bench(col), windows=True, most=14); s.along(1.6, .55, 2.1, shelf, windows=False, most=10); s.grid(2.5, 2.5, chairs(col, 3), 3.4, 3.1, 5)
        elif y == 'Winter garden': s.along(1.6, .65, .5, planter, most=18); s.grid(2.5, 2.5, chairs(col, 3), 3.4, 3.1, 4)
        elif y == 'Corner lounge': s.along(1.6, .6, .45, bench(col), windows=True, most=14); s.grid(2.5, 2.5, chairs(col, 4), 3.4, 3.2, 6)
        elif y == 'Lookout': s.along(1.6, .6, .45, bench(col), windows=True, most=5)
PART = lambda r: {'Command tower': 'tower_high' if r['floor_y'] >= 60 else 'tower_low', 'Reactor housing': 'reactor'}.get(r['area']) or (('deck23' if r['floor_y'] == 0 else 'deck24')+('_aft' if -r['footprint'][0][2] < 241 else '_bow') if r['side'] == 'middle' else 'rest'); parts = {}
for r in PLAN['rooms']:
    if r.get('shaped'): q = Room(r); q.shell(); [q.link(m, n, g, no, KIND[b]) for a, b, m, n, g, no in LINK if a == q.id]; q.furnish(); parts.setdefault(PART(r), []).append(q)
info = {}
for n, rs in parts.items():
    root = add('Shells_'+n, None); obs = [root]+[add(q.s.name, mesh(q.s), root) for q in rs]; export(f'{OUT}/shells_{n}.glb', obs)
    cr = add('ShellCollision_'+n, None); cs = [cr]+[add(q.c.name, mesh(q.c, True), cr) for q in rs]; export(f'{OUT}/shells_{n}_collider.glb', cs, export_materials='NONE'); P = [p for q in rs for p in q.P]; zz = [q.z for q in rs]
    info[n] = dict(file=f'shells_{n}.glb', collider=f'shells_{n}_collider.glb', min=[round(min(p.x for p in P), 2), min(zz), round(-max(p.y for p in P), 2)], max=[round(max(p.x for p in P), 2), max(zz)+4, round(-min(p.y for p in P), 2)], rooms={q.id: [[round(v, 2) for v in l] for l in q.lamps] for q in rs}); T_ = {}; [T_.__setitem__(q.type, T_.get(q.type, 0)+sum(len(f)-2 for f in q.s.f)) for q in rs]; print(sorted(T_.items(), key=lambda q: -q[1])[:5]); print(n, len(rs), 'rooms, triangles', sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in obs if o.data))
    for o in obs+cs: bpy.data.objects.remove(o)
json.dump(info, open(f'{OUT}/shells.json', 'w')); wins = sum(len(e['win']) for rs in parts.values() for q in rs for e in q.edges); print('windows opened', wins, 'of', sum(len(r['windows']) for r in PLAN['rooms'] if r.get('shaped')))
# the game streams them in with the corridors, so they are sections too
f = f'{OUT}/interiors.json'; J = json.load(open(f)); J['sections'] = [q for q in J['sections'] if not q['name'].startswith('shells_')]+[dict(name='shells_'+n, file=q['file'], collider=q['collider'], min=q['min'], max=q['max'], lights=[l for v in q['rooms'].values() for l in v]) for n, q in info.items()]; json.dump(J, open(f, 'w'))
