"""A furnished room type with two or three settings: room_<name>.glb and its collider. build_rooms.py lists where they stand.
usage: python build_room.py <texdir> <outdir> 0 mess|reactor|medbay|hydro|lounge|mach|genroom|gym|office|shop|galley|observe|stores|pods|eva|lab|comp|pilot|officer|brief|ops|senior|laundry|vault|power|air|tankroom|deep|shelter|firstaid|suitstore [render_dir [views]]"""
from interior_kit import *
import importlib
KIND = sys.argv[4]; NAME, NODE = {'mess': ('mess_hall', 'MessHall'), 'reactor': ('reactor_control', 'ReactorControl'), 'medbay': ('medbay', 'Medbay'), 'hydro': ('hydroponics', 'Hydroponics'), 'lounge': ('lounge', 'Lounge'), 'mach': ('machinery', 'Machinery'), 'genroom': ('generator', 'Generator'), 'gym': ('gym', 'Gym'), 'office': ('office', 'Office'), 'shop': ('workshop', 'Workshop'), 'galley': ('galley', 'Galley'), 'observe': ('observation', 'Observation'), 'stores': ('stores', 'Stores'), 'pods': ('escape_pods', 'EscapePods'), 'eva': ('eva_prep', 'EvaPrep'), 'lab': ('laboratory', 'Laboratory'), 'comp': ('computer', 'Computer'), 'pilot': ('pilot_cabin', 'PilotCabin'), 'officer': ('officer_cabin', 'OfficerCabin'), 'brief': ('briefing', 'Briefing'), 'ops': ('operations', 'Operations'), 'senior': ('senior_cabin', 'SeniorCabin'), 'laundry': ('laundry', 'Laundry'), 'vault': ('vault', 'Vault'), 'power': ('power_room', 'PowerRoom'), 'air': ('air_plant', 'AirPlant'), 'tankroom': ('tank_room', 'TankRoom'), 'deep': ('deep_store', 'DeepStore'), 'shelter': ('storm_shelter', 'StormShelter'), 'firstaid': ('first_aid', 'FirstAid'), 'suitstore': ('suit_store', 'SuitStore')}[KIND]; model = importlib.import_module(KIND)
REN = sys.argv[5] if len(sys.argv) > 5 else None
ROOM = os.environ.get('DOOR')      # one room with its door in another place or with a corner given to stairs T: a model of its own with one setting
import notch; ROOM in notch.NOTCH and model.configure(ROOM)
s, col = proto('Room'), proto('RoomCollision'); model.room(s, col); ABC = getattr(model, 'VARIANTS', 'ABC'); sets = [proto(f'Setting_{v}_') for v in ABC]
for q, v in zip(sets, ABC): model.setting(q, v)
if ROOM:
    import door_move; _, dx, st = door_move.MOVES[ROOM]; ABC = [st]; sets = [q for q in sets if q.name == f'Setting_{st}_']; dx and door_move.shift([s, col]+sets, model.HY, dx); ROOM in notch.NOTCH and notch.carve_out(ROOM, model, [s, col]+sets, s, col); NAME += '_'+ROOM.lower()
turn = [(n, proto(n), f, at) for n, f, at in getattr(model, 'SPIN', ())]; [f(q) for n, q, f, at in turn]; turn = [(n, q, f, door_move.moved(at, model.HY, dx)) for n, q, f, at in turn] if ROOM and dx else turn; blind = proto('Shutter') if getattr(model, 'BLINDS', False) else None
if blind: model.shutter(blind)
pan = (proto('DoorPanel'), proto('DoorPanelCollision')) if getattr(model, 'PANEL', False) else None               # a door that slides to line up with the corridor's
if pan: model.door_panel(*pan)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
root = add(NODE, None); ob = add('Room', mesh(s), root); bag = [add(f'Setting_{v}', mesh(q), root) for v, q in zip(ABC, sets)]
more = [add(n, mesh(q), root, at if isinstance(at, M) else M.Translation(at)) for n, q, f, at in turn]                      # moving parts, axis letters as in Bevy (Y is up): Spin_<axis>_<tenths of a radian per second>_<name>, Swing_<axis>_<the same>_<hundredths of a radian>_<name>
if blind: sm = mesh(blind); more += [add(f'Shutter_{i+1}', sm, root, M.Translation((x, 0, 0))) for i, x in enumerate(model.WINX)]
base = [ob]+([add('DoorPanel', mesh(pan[0]), root)] if pan else []); bake_ao(base, bag+more, 1.8, 32, .28); [bake_ao([b], [q for q in bag if q != b], .7, 24, .35) for b in bag]
export(f'{OUT}/room_{NAME}.glb', [root]+base+bag+more, export_tangents=True); print(KIND, 'tris', {o.name: len(o.data.polygons) for o in base+bag+more})
croot = add(NODE+'Collision', None); c = add('RoomCollision', mesh(col, True), croot); cc = [croot, c]+([add('DoorPanel', mesh(pan[1], True), croot)] if pan else []); export(f'{OUT}/room_{NAME}_collider.glb', cc, export_materials='NONE'); print('collider', len(c.data.polygons)); [bpy.data.objects.remove(o) for o in cc]
if REN:
    sc = bpy.context.scene; w = sc.world; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.006, .008, .014, 1)
    for p, k, r, *c in model.LAMPS: l = bpy.data.lights.new('l', 'POINT'); l.energy = 90*k; l.color = model.COLOUR[c[0]] if c else (1, .87, .70); l.shadow_soft_size = .4; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .03; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1000, 600; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    VW = model.VIEWS
    for q in more: q.hide_render = q.name.startswith('Shutter')
    for n in (sys.argv[6].split(',') if len(sys.argv) > 6 else VW):
        p, t, f, v = VW[n]; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/{KIND}_{n}.png'
        for i, q in enumerate(bag): q.hide_render = i != v
        bpy.ops.render.render(write_still=True)
