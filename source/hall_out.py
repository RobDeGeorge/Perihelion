"""Last steps shared by the newer halls: way out doors and refuges, export of the model and its collider, the hall's entry for the game, and pictures."""
from hall_kit import *
import json, escape
def finish(name, label, secs, ITEMS, SOCK, lo, hi, views, colours={}, side=0):
    """name: 'shield' writes interior_shield.glb, its collider and hall_shield.json. secs: the shell first. lo, hi: corners of the hall, Blender axes. views: {key: (from, to, lens)}"""
    escape.fit(name, secs, SOCK, side)
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    for s in secs[1:]: s.fine = (0, 0)
    secs[0].fine = (22, 6); T = name.capitalize(); root = add('Hall'+T, None); obs = [add(s.name, mesh(s), root) for s in secs if s.f]; made = [add(n, mesh(s), root, m) for n, s, m in ITEMS]
    for n, p in SOCK: add(f'Socket_{n}', None, root, M.Translation(p))
    quick = REN and len(sys.argv) > 6; vis = list(bpy.data.objects)
    if not quick: bake_ao(obs, made, 8, 32, .38)
    print('tris', {o.name: len(o.data.polygons) for o in vis if o.data and len(o.data.polygons) > 2000}, 'nodes', len(vis), 'lights', len(SOCK)); export(f'{OUT}/interior_{name}.glb', vis, export_tangents=True)
    croot = add(T+'CollisionRoot', None); cs = [croot, add(T+'Collision', mesh(col, True), croot)]; export(f'{OUT}/interior_{name}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
    json.dump(dict(name=name, label=label, file=f'interior_{name}.glb', collider=f'interior_{name}_collider.glb', min=[lo[0], lo[2], -hi[1]], max=[hi[0], hi[2], -lo[1]], lights=[]), open(f'{OUT}/hall_{name}.json', 'w'))
    for o in cs: bpy.data.objects.remove(o)
    if not REN: return
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .06, .065, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 2000 if 'Bay' in n or 'Water' in n else 160; l.color = (.35, .85, .95) if 'Water' in n else (1, .92, .8); l.shadow_soft_size = .5; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if quick else (1600, 960); sc.cycles.samples = 8 if quick else 32; sc.cycles.max_bounces = 4; sc.cycles.transparent_max_bounces = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    views.update(escape.VIEWS)
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else views): p, t, f = views[k]; p, t = V(p), V(t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/{name}_{k}.png'; bpy.ops.render.render(write_still=True)
