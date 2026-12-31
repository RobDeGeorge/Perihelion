"""The bridge: room_bridge.glb and room_bridge_collider.glb. build_rooms.py lists it in rooms.json.   usage: python build_bridge.py <texdir> <outdir> 0 [render_dir [views]]"""
from interior_kit import *
import bridge
REN = sys.argv[4] if len(sys.argv) > 4 else None
s, col = proto('Bridge_Room'), proto('Bridge_RoomCollision'); bridge.build(s, col)
out = [v for v in s.v+col.v if not bridge.inside(v)]; assert not out, ('pokes through the glass', len(out), out[:5])
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
root = add('Bridge', None); ob = add('BridgeRoom', mesh(s), root); bake_ao([ob], (), 2.6, 32, .28); export(f'{OUT}/room_bridge.glb', [root, ob], export_tangents=True); print('bridge tris', len(ob.data.polygons))
croot = add('BridgeCollision', None); c = add('RoomCollision', mesh(col, True), croot); export(f'{OUT}/room_bridge_collider.glb', [croot, c], export_materials='NONE'); print('collider', len(c.data.polygons)); bpy.data.objects.remove(c)
if REN:
    sc = bpy.context.scene; w = sc.world; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.006, .008, .014, 1)
    for p, k, r, h in bridge.LAMPS: l = bpy.data.lights.new('l', 'POINT'); l.energy = 230*k; l.color = (1, .87, .70) if h == 'w' else (.62, .80, 1); l.shadow_soft_size = .5; add('l', l, None, M.Translation((p[0], p[1]-bridge.YC, p[2])))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .03; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1100, 640; sc.cycles.samples = 14; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    VW = {'lead': ((-1.2, 206.6, 1.8), (-1.3, 203.2, 1.8), 26), 'door': ((0, 204.4, 1.7), (0, 220, 1.3), 17), 'mark': ((-2.6, 205.6, 1.9), (.4, 209.5, 0), 20), 'chair': ((2.2, 217.4, 1.9), (-.6, 214.6, 1.1), 20), 'captain': ((-3.6, 211.2, 2.1), (1.2, 222, 1.1), 18), 'helm': ((-1.0, 231.6, 1.75), (1.1, 237, 1.3), 17), 'pit': ((10.6, 214.6, .8), (5.5, 223, -.2), 18), 'aft': ((3.0, 231.4, 1.9), (-3, 206, 1.1), 17), 'side': ((-13.6, 213.0, 1.7), (-17.6, 224, 1.0), 18), 'table': ((10.6, 212.6, 1.7), (16.2, 207.2, 1.2), 20), 'rack': ((8.5, 208.2, 1.7), (13.5, 203.5, 1.5), 20)}
    for n in (sys.argv[5].split(',') if len(sys.argv) > 5 else VW): p, t, f = VW[n]; D = V((0, bridge.YC, 0)); cam.matrix_local = M.Translation(V(p)-D) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/br_{n}.png'; bpy.ops.render.render(write_still=True)
