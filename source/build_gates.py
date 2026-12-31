"""The pressure doors of the big halls: two leaves in every doorway of halls.WAYS, and thick wide ones in the ways to the cold store and the fore stores. They stand shut, slide into the wall when somebody comes near and shut again behind them (gates.rs).
One leaf is modelled; every doorway has two copies of it, back to back. Writes interior_gates.glb: nodes Gate_<number>_<A|B>, each sliding along its own X, with slide, width and height in its extras.   usage: python build_gates.py <texdir> <outdir> 0 [render_dir]"""
from hall_kit import *
import halls, gencell, corridors as K
from carve import frame
W, H_, D, BACK = .945, 2.44, .055, .10                          # width and height of a leaf, half its thickness, how far behind the face of the hall wall it runs
s = Sec('GateLeaf'); CREAM = (.58, .52, .41); DRED = (.6, .05, .03); NAVY = (.05, .09, .16); GREEN_ = (.10, .42, .24)
box(s, (W/2+.006, 0, H_/2+.012), (W-.012, 2*D, H_-.012), HULL, CREAM, .012); box(s, (.006, 0, H_/2+.012), (.012, 2*D-.03, H_-.03), MECH, BLK)      # rubber where the leaves meet
for e in (-1, 1):
    n = V((0, e, 0)); r = UP.cross(n); f = lambda x, z, d=0.: V((x, e*(D+d), z))
    for z in (.42, 1.02, 1.98): box(s, f(W/2+.02, z, .012), (W-.14, .03, .07), HULL, STEEL, .008)
    box(s, f(W/2+.02, .22, .006), (W-.1, .012, .22), PAINT, YEL)
    for i in range(4):                                                       # stripes over the yellow
        x = .13+.2*i; q = [f(x+a, z, .0135) for a, z in ((0, .115), (.09, .115), (.17, .325), (.08, .325))]; s.face(q if (q[1]-q[0]).cross(q[2]-q[0]).dot(n) > 0 else q[::-1], PAINT, BLK)
    box(s, f(W/2+.02, 1.55, .008), (.40, .03, .56), MECH, GUN, .01); box(s, f(W/2+.02, 1.55, .016), (.28, .03, .44), GLASS, OFF)      # window
    for dx in (-.17, .17):
        for dz in (-.25, 0, .25): cyl(s, f(W/2+.02+dx, 1.55+dz, .02), f(W/2+.02+dx, 1.55+dz, .036), .014, None, 6, MECH, STEEL, False)
    cyl(s, f(.15, 1.22, 0), f(.15, 1.22, .05), .05, None, 10, MECH, GUN); box(s, f(.15, 1.22, .055), (.035, .03, .24), PAINT, DRED, .006)      # handle for when the power is out
    text(s, 'PRESSURE DOOR', .062, f(W/2+.02, 2.2, .003), r, UP, PAINT, NAVY, 2); text(s, 'IT KNOWS YOU ARE THERE', .042, f(W/2+.02, 2.11, .003), r, UP, PAINT, DRED, 2); text(s, 'NO KNOCKING', .05, f(W/2+.02, .74, .003), r, UP, PAINT, NAVY, 2)
W1 = 1.70; s1 = Sec('SingleLeaf')                                                          # one leaf for a doorway with a wall close on one side of it: the two fore doors of the jump drive hall. It hangs in the middle of the doorway and slides one way
box(s1, (0, 0, H_/2+.012), (W1, 2*D, H_-.012), HULL, CREAM, .012); [box(s1, (e*(W1/2-.004), 0, H_/2+.012), (.012, 2*D-.03, H_-.03), MECH, BLK) for e in (-1, 1)]
for e in (-1, 1):
    n = V((0, e, 0)); r = UP.cross(n); f = lambda x, z, d=0.: V((x, e*(D+d), z))
    for z in (.42, 1.02, 1.98): box(s1, f(0, z, .012), (W1-.14, .03, .07), HULL, STEEL, .008)
    box(s1, f(0, .22, .006), (W1-.1, .012, .22), PAINT, YEL); box(s1, f(0, 1.55, .008), (.60, .03, .56), MECH, GUN, .01); box(s1, f(0, 1.55, .016), (.48, .03, .44), GLASS, OFF)
    for i in range(8): x = -.74+.19*i; q = [f(x+a, z, .0135) for a, z in ((0, .115), (.09, .115), (.17, .325), (.08, .325))]; s1.face(q if (q[1]-q[0]).cross(q[2]-q[0]).dot(n) > 0 else q[::-1], PAINT, BLK)
    cyl(s1, f(.68, 1.22, 0), f(.68, 1.22, .05), .05, None, 10, MECH, GUN); box(s1, f(.68, 1.22, .055), (.035, .03, .24), PAINT, DRED, .006); text(s1, 'JUMP DRIVE', .10, f(0, 2.19, .003), r, UP, PAINT, NAVY, 2); text(s1, 'ONE LEAF.  THE OTHER ONE IS NEXT WEEK', .042, f(0, 2.10, .003), r, UP, PAINT, DRED, 2); text(s1, 'NO KNOCKING', .06, f(0, .74, .003), r, UP, PAINT, NAVY, 2)
GW, GH, GD = halls.COLD['way']+.02, halls.COLD['way_h']+.02, .14                          # the wide doors in the ways to the cold store and the fore stores: insulated, 28 cm thick
def wide(name, c, band, big, small, low):
    s = Sec(name); box(s, (GW/2+.008, 0, GH/2+.012), (GW-.016, 2*GD, GH-.024), HULL, c, .03); box(s, (.008, 0, GH/2+.012), (.016, 2*GD-.06, GH-.06), MECH, BLK)
    for e in (-1, 1):
        n = V((0, e, 0)); r = UP.cross(n); f = lambda x, z, d=0.: V((x, e*(GD+d), z)); m = GW/2+.02
        for x in (.11, GW-.07): box(s, f(x, GH/2, .012), (.09, .03, GH-.3), HULL, STEEL, .008)
        for z in (.62, 1.12, 2.62): box(s, f(m, z, .012), (GW-.32, .03, .08), HULL, STEEL, .008)
        box(s, f(m, .33, .006), (GW-.32, .012, .4), PAINT, YEL)
        for i in range(6): x = .2+.215*i; q = [f(x+a, z, .0135) for a, z in ((0, .135), (.1, .135), (.21, .525), (.11, .525))]; s.face(q if (q[1]-q[0]).cross(q[2]-q[0]).dot(n) > 0 else q[::-1], PAINT, BLK)
        box(s, f(m, 1.72, .012), (.52, .04, .72), MECH, GUN, .012); box(s, f(m, 1.72, .024), (.38, .04, .58), GLASS, OFF); box(s, f(m, 3.06, .004), (GW-.36, .01, .56), PAINT, band)
        text(s, big, .24, f(m, 3.14, .012), r, UP, PAINT, WHT, 2); text(s, small, .075, f(m, 2.9, .012), r, UP, PAINT, YEL, 2); text(s, low, .07, f(m, .87, .003), r, UP, PAINT, NAVY, 2)
        cyl(s, f(.24, 1.36, 0), f(.24, 1.36, .07), .06, None, 12, MECH, GUN); box(s, f(.24, 1.36, .08), (.05, .04, .5), PAINT, DRED, .008)
    return s
fr = Sec('GateFrame')                                                                     # rubber and steel round the slot the wide leaves come out of
for e in (-1, 1): [box(fr, (e*(GW-.05), b*(GD+.07), GH/2), (.10, .08, GH), PAINT, YEL) for b in (-1, 1)]
[box(fr, (0, b*(GD+.07), GH-.07), (2*GW-.2, .08, .1), PAINT, YEL) for b in (-1, 1)]
cold = wide('ColdLeaf', (.62, .66, .68), (.12, .32, .50), 'COLD', 'WERE YOU BORN IN A CARGO BAY', 'THE PEAS ARE ASLEEP'); fore = wide('ForeLeaf', CREAM, (.05, .16, .09), 'STORES', 'TAKE ONE.  PUT TWO BACK', 'THIS DOOR IS NOT FOR LOAN')
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for q in (s, s1, cold, fore, fr): q.fine = (0, 0)
m1 = mesh(s1); me, mc, mf, mr = mesh(s), mesh(cold), mesh(fore), mesh(fr); root = add('Gates', None); Z0 = halls.COLD['z0']
def gate(i, T, m, w, h):
    for k, a in (('A', 0.), ('B', math.pi)): o = add(f'Gate_{i:02d}_{k}', m, root, T @ M.Rotation(a, 4, 'Z')); o['slide'] = w-.03; o['width'] = w; o['height'] = h
ONE = lambda hall, p: hall == 'jump' and p[1] == halls.JUMP['ways'][1]
for i, (hall, p, n, words) in enumerate(halls.WAYS):
    if ONE(hall, p): o = add(f'Gate_{i:02d}_A', m1, root, M.Translation(frame(p, n) @ V((0, BACK, 0))) @ M.Rotation(-math.pi/2, 4, 'Z')); o['slide'] = W1-.06; o['width'] = W1; o['height'] = H_; o['from'] = -W1/2      # towards the stern, away from the front wall
    else: gate(i, frame(p, n) @ M.Translation((0, BACK, 0)), me, W, H_)
NG = len(halls.WAYS)
X2 = NG+21                                                                                 # second door of each way between hydrogen and oxygen: with the first one it makes a lock 2.8 m long, never both open (gates.rs)
for j, i in enumerate(i for i, w in enumerate(halls.WAYS) if w[3] == 'OXYGEN'):
    p = halls.WAYS[i][1]; e = 1 if p[0] > 0 else -1; gate(X2+j, frame((e*halls.OXY['hx'], p[1], p[2]), (-e, 0)) @ M.Translation((0, BACK, 0)), me, W, H_)
    for k, g in enumerate((i, X2+j)):
        for a in 'AB': o = bpy.data.objects[f'Gate_{g:02d}_{a}']; o['lock'] = 4+j; o['door'] = k
q_ = halls.OXY_OUT; LW, LH = q_['door']+.02, 2.09; ls = Sec('LockLeaf'); box(ls, (LW/2+.004, 0, LH/2+.012), (LW-.008, 2*D, LH-.012), HULL, CREAM, .010); box(ls, (.005, 0, LH/2+.012), (.010, 2*D-.03, LH-.03), MECH, BLK)      # doors of the locks at the oxygen rooms: two a lock, never open together (gates.rs)
for e in (-1, 1):
    n = V((0, e, 0)); r = UP.cross(n); f = lambda x, z, d=0.: V((x, e*(D+d), z)); m = LW/2+.02
    for z in (.44, 1.90): box(ls, f(m, z, .010), (LW-.10, .025, .06), HULL, STEEL, .006)
    box(ls, f(m, .22, .006), (LW-.08, .012, .22), PAINT, GREEN_); box(ls, f(m, 1.56, .008), (.26, .03, .42), MECH, GUN, .01); box(ls, f(m, 1.56, .016), (.17, .03, .32), GLASS, OFF)
    cyl(ls, f(.12, 1.12, 0), f(.12, 1.12, .05), .045, None, 10, MECH, GUN); box(ls, f(.12, 1.12, .055), (.03, .03, .22), PAINT, DRED, .006); text(ls, 'OXYGEN', .075, f(m, .84, .003), r, UP, PAINT, NAVY, 2); text(ls, 'NO OIL.  NO HYDROGEN', .030, f(m, .75, .003), r, UP, PAINT, DRED, 2)
ls.fine = (0, 0); ml = mesh(ls)
for i, (z, up, _) in enumerate(q_['levels']):
    for k, y in enumerate((halls.OXY['y1']+.10, q_['lock'])):
        gate(NG+6+2*i+k, M.Translation((q_['x'], y, z+up)), ml, LW, LH)
        for a in 'AB': o = bpy.data.objects[f'Gate_{NG+6+2*i+k:02d}_{a}']; o['lock'] = i+1; o['door'] = k; o['slide'] = LW-.02
lf = {h: gencell.door(h) for h in (-1, 1)}                                                # doors of the generator cells beside the reactor: one leaf each, hinged, outwards
for q in lf.values(): q.fine = (0, 0)
lf = {h: mesh(q) for h, q in lf.items()}
for i, (T, x, h) in enumerate((T, x, h) for T in gencell.PLACES.values() for x, h in gencell.DOORS):
    o = add(f'Gate_{NG+12+i:02d}_A', lf[h], root, T @ M.Translation((x+h*(gencell.DW/2+.025), gencell.Y1+.08, gencell.SILL-.03)) @ M.Rotation(math.pi if h > 0 else 0, 4, 'Z')); o['swing'] = -1.75*h; o['width'] = gencell.DW+.05; o['height'] = gencell.DH+.06
for i, y in enumerate(halls.JUMP['gates']): gate(NG+4+i, M.Translation((0, y, 0)), me, W, H_)      # across the main corridor, before and behind the jump drive
gate(NG+20, M.Translation((0, halls.COUNT, 0)), me, W, H_)                                 # HD-23-7, where everybody is counted before a jump
for i, (x, y, m) in enumerate([(k*halls.COLD['way_x'], halls.COLD['y0']-1.4, mc) for k in (1, -1)]+[(k*halls.FORE['way_x'], halls.FORE['y1']+1.6, mf) for k in (1, -1)]): T = M.Translation((x, y, Z0)); gate(len(halls.WAYS)+i, T, m, GW, GH); add(f'Frame_{i}', mr, root, T)
def stair_leaf():
    s = Sec('StairLeaf'); LW, LH = .57, 2.13; box(s, (LW/2+.004, 0, LH/2+.012), (LW-.008, 2*D, LH-.012), HULL, CREAM, .010); box(s, (.005, 0, LH/2+.012), (.010, 2*D-.03, LH-.03), MECH, BLK)      # narrow leaves for the stairs on the hangar deck
    for e in (-1, 1):
        n = V((0, e, 0)); r = UP.cross(n); f = lambda x, z, d=0.: V((x, e*(D+d), z)); m = LW/2+.02
        for z in (.44, 1.92): box(s, f(m, z, .010), (LW-.10, .025, .06), HULL, STEEL, .006)
        box(s, f(m, .22, .006), (LW-.08, .012, .22), PAINT, YEL); box(s, f(m, 1.56, .008), (.26, .03, .42), MECH, GUN, .01); box(s, f(m, 1.56, .016), (.17, .03, .32), GLASS, OFF)
        cyl(s, f(.12, 1.12, 0), f(.12, 1.12, .05), .045, None, 10, MECH, GUN); box(s, f(.12, 1.12, .055), (.03, .03, .22), PAINT, DRED, .006); text(s, 'STAIRS', .085, f(m, .84, .003), r, UP, PAINT, NAVY, 2); text(s, 'HOLDS AIR IN.  OR OUT', .030, f(m, .75, .003), r, UP, PAINT, DRED, 2)
    s.fine = (0, 0); return mesh(s)
mn = stair_leaf(); X3 = X2+4; A_, D_ = K.CORES['Fore'], K.CORES['Low']; hz = -60.                 # hangar deck: stairs A and D, the way through the workshop, the ends of the bays
for i, (x, y, turn) in enumerate(((A_['stair'], A_['y']-.15, 0), (D_['stair'], D_['y']-.15, 0), (D_['stair']-K.HW-.15, 242.5, math.pi/2))): gate(X3+i, M.Translation((x, y, hz)) @ M.Rotation(turn, 4, 'Z'), mn, .57, 2.13)
for i, (x, y) in enumerate(((D_['stair'], 245.675), *[(k*20, 185.85) for k in (1, -1)], *[(k*18, 248.55) for k in (1, -1)])): gate(X3+3+i, M.Translation((x, y, hz)), me, W, H_)
import json                                                                                # the openings from the corridors to the garden, flight control, fabrication hall, cargo hold, both bow rooms, vehicle hold and reactor hall, and the passages from the reactor hall to its neighbours
HALLS = ('GARDEN', 'FABRICATION', 'CARGO HOLD', 'LISTENING BAY', 'OBSERVATORY', 'GROUND VEHICLES', 'FIGHTER SPARES', 'REACTOR HALL', 'FLIGHT CONTROL'); X4 = X3+8; ways = []
for d in json.load(open(f'{OUT}/layout.json')):
    poly = K.shape(d)
    for q in d['doors']:
        if q['kind'] != 'open' or q['label'] not in HALLS: continue
        p = V(q['p'])
        if any((o.matrix_local.translation-V((*p, d['floor']))).length < 2.2 for o in bpy.data.objects if o.name.startswith('Gate_')): continue
        n = next(n for n in (V((1, 0)), V((-1, 0)), V((0, 1)), V((0, -1))) if poly.contains(K.Point(*(p+n*.3)))); ways.append((*(p-n*.17), d['floor'], math.atan2(-n.x, n.y)))
assert len(ways) == 16, len(ways); hx, ya = halls.HALL['hx'], halls.HALL['y0']
ways += [(k*(hx+.10), y, halls.HALL['gallery'], k*math.pi/2) for k in (1, -1) for y in halls.HEAT['way_y']]+[(k*halls.ENGINE['way_x'], ya-.10, halls.HALL['gallery'], 0) for k in (1, -1)]
nx = halls.NAC['x']-halls.NAC['half']; nz = halls.NAC['walk']; ny = halls.NAC['door_y']                                     # nacelle end of the ways through the pylons: a wider opening, so a frame fills what the leaves leave open
nf = Sec('NacelleFrame'); [box(nf, (e*1.07, 0, 1.36), (.28, .24, 2.72), HULL, YEL) for e in (-1, 1)]; box(nf, (0, 0, 2.58), (1.88, .24, .28), HULL, YEL); [text(nf, w_, .13, (0, k*.123, 2.58), UP.cross(V((0, k, 0))), UP, PAINT, BLK, 2) for k, w_ in ((-1, 'NACELLE DRIVE.  IT HUMS BACK'), (1, 'WAY TO THE SHIP.  UPHILL'))]
nf.fine = (0, 0); mw = mesh(nf)
for k in (1, -1): add(f'Frame_N{"S" if k > 0 else "P"}', mw, root, M.Translation((k*nx, ny, nz)) @ M.Rotation(k*math.pi/2, 4, 'Z')); ways.append((k*(nx-.19), ny, nz, k*math.pi/2))
for i, (x, y, z, a) in enumerate(ways): gate(X4+i, M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'), me, W, H_)
def tight(w, h):                                                                           # tight doors of the cold space under the cistern (A-296B): one leaf, thick rubber, a gauge that is read before anybody opens
    s = Sec('TightLeaf'); w += .06; h += .04; box(s, (0, 0, h/2), (w, 2*D, h), HULL, (.62, .66, .68), .012); [box(s, (e*(w/2-.012), 0, h/2), (.024, 2*D+.012, h-.02), MECH, BLK) for e in (-1, 1)]
    for e in (-1, 1):
        n = V((0, e, 0)); r = UP.cross(n); f = lambda x, z, d=0.: V((x, e*(D+d), z))
        for z in (.36, .98, h-.16): box(s, f(0, z, .010), (w-.12, .025, .06), HULL, STEEL, .006)
        box(s, f(0, .18, .006), (w-.10, .012, .18), PAINT, YEL); box(s, f(0, 1.36, .008), (.30, .03, .36), MECH, GUN, .01); box(s, f(0, 1.36, .016), (.20, .03, .26), GLASS, OFF); cyl(s, f(w/2-.13, 1.16, 0), f(w/2-.13, 1.16, .05), .045, None, 10, MECH, GUN); box(s, f(w/2-.13, 1.16, .055), (.03, .03, .22), PAINT, DRED, .006)
        text(s, 'NITROGEN', .085, f(0, .80, .003), r, UP, PAINT, DRED, 2); text(s, 'NO PERMIT, NO DOOR', .038, f(0, .70, .003), r, UP, PAINT, NAVY, 2); text(s, 'READ THE GAUGE', .036, f(0, 1.60, .003), r, UP, PAINT, NAVY, 2)
    s.fine = (0, 0); return mesh(s)
X5 = X4+len(ways); tl = {}
for i, (x, y, z, along, w, h) in enumerate(halls.UNDER_DOORS):
    tl.setdefault((w, h), None); tl[w, h] = tl[w, h] or tight(w, h); o = add(f'Gate_{X5+i:02d}_A', tl[w, h], root, M.Translation((x, y, z)) @ M.Rotation(along*math.pi/2, 4, 'Z')); o['slide'] = w+.02; o['width'] = w+.06; o['height'] = h+.04; o['from'] = -(w+.06)/2
def wicket(w, h):                                                                          # small pressure door in the gate of the hangar passage (A-845, A195): opens only when the air is equal on both sides
    s = Sec('WicketLeaf'); w += .06; h += .04; box(s, (0, 0, h/2), (w, 2*D, h), HULL, (.50, .20, .08), .012); [box(s, (e*(w/2-.012), 0, h/2), (.024, 2*D+.012, h-.02), MECH, BLK) for e in (-1, 1)]
    for e in (-1, 1):
        n = V((0, e, 0)); r = UP.cross(n); f = lambda x, z, d=0.: V((x, e*(D+d), z))
        for z in (.36, .98, h-.16): box(s, f(0, z, .010), (w-.12, .025, .06), HULL, STEEL, .006)
        box(s, f(0, .18, .006), (w-.10, .012, .18), PAINT, YEL); cyl(s, f(0, 1.62, 0), f(0, 1.62, .03), .20, None, 20, MECH, GUN); cyl(s, f(0, 1.62, .03), f(0, 1.62, .034), .15, None, 20, GLASS, OFF); cyl(s, f(w/2-.15, 1.16, 0), f(w/2-.15, 1.16, .05), .06, None, 12, MECH, GUN); box(s, f(w/2-.15, 1.16, .055), (.03, .03, .10), PAINT, DRED, .006)
        text(s, 'LOOK, THEN READ THE GAUGE', .04, f(0, 1.32, .003), r, UP, PAINT, WHT, 2); text(s, 'EQUAL AIR OR NO DOOR', .05, f(0, .76, .003), r, UP, PAINT, WHT, 2)
    s.fine = (0, 0); return mesh(s)
X6 = X5+len(halls.UNDER_DOORS); o = add(f'Gate_{X6:02d}_A', wicket(1.10, 2.10), root, M.Translation((-.15-D-.02, 219.6, -60.)) @ M.Rotation(math.pi/2, 4, 'Z')); o['slide'] = 1.12; o['width'] = 1.16; o['height'] = 2.14; o['from'] = -.58
print('gates', len([o for o in bpy.data.objects if o.name.startswith('Gate_') and o.name.endswith('_A')]), 'triangles in a leaf', sum(len(p.vertices)-2 for p in me.polygons)); export(f'{OUT}/interior_gates.glb', list(bpy.data.objects), export_tangents=True)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND').inputs[0].default_value = (.5, .5, .52, 1)
    T = frame((halls.COLD['way_x'], halls.COLD['y0']-1.4, Z0), (0, -1)); cam = add('c', bpy.data.cameras.new('c')); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1000, 900; sc.cycles.samples = 16; None
    l = bpy.data.lights.new('l', 'POINT'); l.energy = 300; add('l', l, None, M.Translation(T @ V((1.5, -3, 3)))); a, b = T @ V((-1.6, -5.2, 1.7)), T @ V((0, 0, 1.8)); cam.matrix_local = M.Translation(a) @ (b-a).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = 38; sc.render.filepath = f'{REN}/gate.png'; bpy.ops.render.render(write_still=True)
