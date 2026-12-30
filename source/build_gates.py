"""The pressure doors of the big halls: two leaves in every doorway of halls.WAYS. They stand shut, slide into the wall when somebody comes near and shut again behind them (gates.rs).
One leaf is modelled; every doorway has two copies of it, back to back. Writes interior_gates.glb: nodes Gate_<number>_<A|B>, each sliding along its own X.   usage: python build_gates.py <texdir> <outdir> 0 [render_dir]"""
from hall_kit import *
import halls
from carve import frame
W, H_, D, BACK = .945, 2.44, .055, .10                          # width and height of a leaf, half its thickness, how far behind the face of the hall wall it runs
s = Sec('GateLeaf'); CREAM = (.58, .52, .41); DRED = (.6, .05, .03); NAVY = (.05, .09, .16)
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
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
s.fine = (0, 0); me = mesh(s); root = add('Gates', None)
for i, (hall, p, n, words) in enumerate(halls.WAYS):
    T = frame(p, n) @ M.Translation((0, BACK, 0))
    for k, a in (('A', 0.), ('B', math.pi)): o = add(f'Gate_{i:02d}_{k}', me, root, T @ M.Rotation(a, 4, 'Z')); o['slide'] = W-.03; o['width'] = W
print('gates', len(halls.WAYS), 'triangles in a leaf', sum(len(p.vertices)-2 for p in me.polygons)); export(f'{OUT}/interior_gates.glb', list(bpy.data.objects), export_tangents=True)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND').inputs[0].default_value = (.5, .5, .52, 1)
    T = frame(*halls.WAYS[0][1:3]); cam = add('c', bpy.data.cameras.new('c')); sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1000, 900; sc.cycles.samples = 16; bpy.data.objects['Gate_00_B'].location += (bpy.data.objects['Gate_00_B'].matrix_world.to_3x3() @ V((.3, 0, 0)))
    l = bpy.data.lights.new('l', 'POINT'); l.energy = 300; add('l', l, None, M.Translation(T @ V((1.5, -3, 3)))); a, b = T @ V((-.9, -3.6, 1.6)), T @ V((0, 0, 1.25)); cam.matrix_local = M.Translation(a) @ (b-a).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = 38; sc.render.filepath = f'{REN}/gate.png'; bpy.ops.render.render(write_still=True)
