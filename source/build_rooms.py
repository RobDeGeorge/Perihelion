"""Furnished rooms. One model per room type, placed in every room of that type by rooms.json.
Writes room_<type>.glb, room_<type>_collider.glb and rooms.json.   usage: python build_rooms.py <texdir> <outdir> 0 [render_dir [views]]"""
from interior_kit import *
import door_move, notch
import json, cabin, bridge, mess, reactor, medbay, hydro, lounge, mach, genroom, gym, office, shop, galley, observe, stores, pods, eva, lab, comp, pilot, officer, brief, ops, senior, laundry, vault, power, air, tankroom, deep, shelter, firstaid, suitstore
REN = sys.argv[4] if len(sys.argv) > 4 else None
PLAN = json.load(open(f'{OUT}/deck_plan.json')); W = lambda q: V((q[0], -q[2], q[1])); B = lambda v: [round(v.x, 3), round(v.z, 3), round(-v.y, 3)]
place = []; templates = {}
def reset():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)

# ---- crew cabins
base, col, panel, pcol, shut, leaf = (proto(n) for n in ('Cabin_Room', 'Cabin_RoomCollision', 'Cabin_DoorPanel', 'Cabin_DoorPanelCollision', 'Cabin_Shutter', 'Cabin_WashDoor'))
cabin.room(base, col); cabin.door_panel(panel, pcol); cabin.shutter(shut); cabin.wash_leaf(leaf); sets = [proto(f'Cabin_Belongings_{v}') for v in 'ABC']
for s, v in zip(sets, 'ABC'): cabin.belongings(s, v)
reset(); root = add('CrewCabin', None); ob = {s.name: add(n, mesh(s), root) for n, s in [('Room', base), ('DoorPanel', panel)]+[(f'Belongings_{v}', s) for v, s in zip('ABC', sets)]}
sm = mesh(shut); shutters = [add(f'Shutter_{i+1}', sm, root, M.Translation((x, 0, 0))) for i, x in enumerate(cabin.WINX)]; wd = add('WashDoor', mesh(leaf), root, M.Translation((cabin.WX+.04, -1.65, 0)), {'slide': .8})
bag = [ob[f'Cabin_Belongings_{v}'] for v in 'ABC']; bake_ao([ob['Cabin_Room'], ob['Cabin_DoorPanel']], bag+shutters+[wd], 1.6, 40, .25)
for b in bag: bake_ao([b], [q for q in bag if q != b]+shutters+[wd], .7, 32, .35)
vis = list(bpy.data.objects); export(f'{OUT}/room_crew_cabin.glb', vis, export_tangents=True)
print('cabin tris', {o.name: len(o.data.polygons) for o in vis if o.data})
croot = add('CrewCabinCollision', None); cs = [croot, add('RoomCollision', mesh(col, True), croot), add('DoorPanel', mesh(pcol, True), croot)]; export(f'{OUT}/room_crew_cabin_collider.glb', cs, export_materials='NONE')
for o in cs: bpy.data.objects.remove(o)
LAMPS = [((0., -.4, 2.75), 1.), ((0., 1.7, 2.75), .8), ((-3.2, -1.9, 2.35), .35)]
templates['Crew cabin'] = dict(file='room_crew_cabin.glb', collider='room_crew_cabin_collider.glb', half=[cabin.HX, cabin.HY], height=[-.5, 3.4], variants=['Belongings_A', 'Belongings_B', 'Belongings_C'], lamps=[dict(at=B(V(p)), strength=k, range=7.5, colour=[1, .88, .72]) for p, k in LAMPS], wash_door=B(V((cabin.WX, -1.65, 0))))

# ---- the bridge, modelled by build_bridge.py
templates['Bridge'] = dict(file='room_bridge.glb', collider='room_bridge_collider.glb', half=[21.6, 18.4], height=[-1.6, 5.], variants=[], lamps=[dict(at=B(V(p)-V((0, bridge.YC, 0))), strength=round(k*1.5, 2), range=r, colour=[1, .88, .72] if h == 'w' else [.62, .80, 1]) for p, k, r, h in bridge.LAMPS])
place.append(dict(id='01BF01', type='Bridge', at=[0, 88, -bridge.YC], yaw=0, door=0, variant=0, shut=[]))

# ---- the mess halls, modelled by build_room.py
templates['Mess hall'] = dict(file='room_mess_hall.glb', collider='room_mess_hall_collider.glb', half=[mess.HX, mess.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*1.8, 2), range=r, colour=[1, .88, .72]) for p, k, r in mess.LAMPS])

templates['Reactor control'] = dict(file='room_reactor_control.glb', collider='room_reactor_control_collider.glb', half=[reactor.HX, reactor.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*1.8, 2), range=r, colour=reactor.COLOUR[c]) for p, k, r, c in reactor.LAMPS])
templates['Medbay'] = dict(file='room_medbay.glb', collider='room_medbay_collider.glb', half=[medbay.HX, medbay.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.8, 2), range=r, colour=medbay.COLOUR[c]) for p, k, r, c in medbay.LAMPS])
templates['Hydroponics'] = dict(file='room_hydroponics.glb', collider='room_hydroponics_collider.glb', half=[hydro.HX, hydro.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=hydro.COLOUR[c]) for p, k, r, c in hydro.LAMPS])
templates['Lounge'] = dict(file='room_lounge.glb', collider='room_lounge_collider.glb', half=[lounge.HX, lounge.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=lounge.COLOUR[c]) for p, k, r, c in lounge.LAMPS])
templates['Machinery room'] = dict(file='room_machinery.glb', collider='room_machinery_collider.glb', half=[mach.HX, mach.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=mach.COLOUR[c]) for p, k, r, c in mach.LAMPS])
templates['Galley'] = dict(file='room_galley.glb', collider='room_galley_collider.glb', half=[galley.HX, galley.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=galley.COLOUR[c]) for p, k, r, c in galley.LAMPS])
templates['Observation room'] = dict(file='room_observation.glb', collider='room_observation_collider.glb', half=[observe.HX, observe.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=observe.COLOUR[c]) for p, k, r, c in observe.LAMPS])
templates['Escape pods'] = dict(file='room_escape_pods.glb', collider='room_escape_pods_collider.glb', half=[pods.HX, pods.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=pods.COLOUR[c]) for p, k, r, c in pods.LAMPS])
templates['EVA prep'] = dict(file='room_eva_prep.glb', collider='room_eva_prep_collider.glb', half=[eva.HX, eva.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=eva.COLOUR[c]) for p, k, r, c in eva.LAMPS])
templates['Laboratory'] = dict(file='room_laboratory.glb', collider='room_laboratory_collider.glb', half=[lab.HX, lab.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=lab.COLOUR[c]) for p, k, r, c in lab.LAMPS])
templates['Computer room'] = dict(file='room_computer.glb', collider='room_computer_collider.glb', half=[comp.HX, comp.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=comp.COLOUR[c]) for p, k, r, c in comp.LAMPS])
templates['Pilot cabin'] = dict(file='room_pilot_cabin.glb', collider='room_pilot_cabin_collider.glb', half=[pilot.HX, pilot.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=pilot.COLOUR[c]) for p, k, r, c in pilot.LAMPS])
templates['Officer cabin'] = dict(file='room_officer_cabin.glb', collider='room_officer_cabin_collider.glb', half=[officer.HX, officer.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=officer.COLOUR[c]) for p, k, r, c in officer.LAMPS])
templates['Briefing room'] = dict(file='room_briefing.glb', collider='room_briefing_collider.glb', half=[brief.HX, brief.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=brief.COLOUR[c]) for p, k, r, c in brief.LAMPS])
templates['Senior cabin'] = dict(file='room_senior_cabin.glb', collider='room_senior_cabin_collider.glb', half=[senior.HX, senior.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=senior.COLOUR[c]) for p, k, r, c in senior.LAMPS])
templates['Operations room'] = dict(file='room_operations.glb', collider='room_operations_collider.glb', half=[ops.HX, ops.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=ops.COLOUR[c]) for p, k, r, c in ops.LAMPS])
templates['Stores'] = dict(file='room_stores.glb', collider='room_stores_collider.glb', half=[stores.HX, stores.HY], height=[-.5, 3.4], variants=[f'Setting_{v}' for v in stores.VARIANTS], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=stores.COLOUR[c]) for p, k, r, c in stores.LAMPS])
templates['Workshop'] = dict(file='room_workshop.glb', collider='room_workshop_collider.glb', half=[shop.HX, shop.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=shop.COLOUR[c]) for p, k, r, c in shop.LAMPS])
for n, f, m in (('First aid', 'first_aid', firstaid), ('Suit store', 'suit_store', suitstore)): templates[n] = dict(file=f'room_{f}.glb', collider=f'room_{f}_collider.glb', half=[m.HX, m.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=m.COLOUR[c]) for p, k, r, c in m.LAMPS])
templates['Office'] = dict(file='room_office.glb', collider='room_office_collider.glb', half=[office.HX, office.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=office.COLOUR[c]) for p, k, r, c in office.LAMPS])
templates['Gym'] = dict(file='room_gym.glb', collider='room_gym_collider.glb', half=[gym.HX, gym.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=gym.COLOUR[c]) for p, k, r, c in gym.LAMPS])

CORE = {'Laundry': ('laundry', laundry), 'Vault': ('vault', vault), 'Power room': ('power_room', power), 'Air plant': ('air_plant', air), 'Tank room': ('tank_room', tankroom), 'Deep store': ('deep_store', deep), 'Storm shelter': ('storm_shelter', shelter)}       # inside the tower, no windows
for n, (f, m) in CORE.items(): templates[n] = dict(file=f'room_{f}.glb', collider=f'room_{f}_collider.glb', half=[m.HX, m.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B', 'Setting_C'], lamps=[dict(at=B(V(p)), strength=round(k*2.4, 2), range=r, colour=m.COLOUR[c]) for p, k, r, c in m.LAMPS])

count = {}; GRID = {**{n: ((), .06) for n in CORE}, 'First aid': (firstaid.WINX, .06), 'Suit store': (suitstore.WINX, .06), 'Senior cabin': (senior.WINX, .06), 'Operations room': (ops.WINX, .06), 'Briefing room': (brief.WINX, .06), 'Officer cabin': (officer.WINX, .06), 'Pilot cabin': (pilot.WINX, .06), 'Computer room': (comp.WINX, .06), 'Laboratory': (lab.WINX, .06), 'EVA prep': (eva.WINX, .06), 'Escape pods': (pods.WINX, .06), 'Stores': (stores.WINX, .06), 'Observation room': (observe.WINX, .06), 'Galley': (galley.WINX, .06), 'Workshop': (shop.WINX, .06), 'Office': (office.WINX, .6), 'Gym': (gym.WINX, .06), 'Machinery room': (mach.WINX, .06), 'Lounge': (lounge.WINX, .06), 'Hydroponics': (hydro.WINX, .06), 'Medbay': (medbay.WINX, .06), 'Reactor control': (reactor.WINX, .06), 'Crew cabin': (cabin.WINX, .8), 'Mess hall': (mess.WINX, .06)}       # window positions, and how far the corridor door may be off centre
for r in PLAN['rooms']:
    if r['type'] not in GRID or r['status'] == 'shell': continue      # a shell has a shape of its own (build_shells.py)
    WINX, slack = GRID[r['type']]; k = count.get(r['type'], 0); count[r['type']] = k+1
    a, b, c, d = (W(q) for q in r['footprint']); out = ((a+b)-(c+d)).normalized(); right = out.cross(V((0, 0, 1))); o = (a+b+c+d)/4; loc = lambda p: (p-o).dot(right)
    have = [loc(W(w)) for w in r['windows']]; miss = [i for i, x in enumerate(WINX) if min(abs(x-h) for h in have) > .3]; off = max((min(abs(x-h) for x in WINX) for h in have), default=0)
    door = loc(W(r['door'])); assert off < .06 and (r['type'] not in CORE or abs((a-b).length/2-CORE[r['type']][1].HX) < .01 and abs((a-d).length/2-CORE[r['type']][1].HY) < .01) and (abs(door) < slack or abs(door-door_move.MOVES[r['id']][1]) < .06), (r['id'], off, door)
    kind = r['type']; mv = door_move.MOVES.get(r['id'])
    if mv and mv[0]: t = templates[kind]; kind += ' '+r['id']; templates[kind] = {**t, 'file': t['file'][:-4]+f"_{r['id'].lower()}.glb", 'collider': t['file'][:-4]+f"_{r['id'].lower()}_collider.glb", 'variants': [f'Setting_{mv[2]}'], **({'lamps': notch.lamps(r['id'], t['lamps'])} if r['id'] in notch.NOTCH else {})}      # a model of its own, made by build_room.py with DOOR=<room id>
    gen = genroom.ROOMS.get(r['id'])
    if gen is not None: kind += ' '+r['id']; templates[kind] = dict(file='room_generator.glb', collider='room_generator_collider.glb', half=[mach.HX, mach.HY], height=[-.5, 3.4], variants=['Setting_A', 'Setting_B'], lamps=[dict(at=B(V(p)), strength=round(q*2.4, 2), range=w, colour=mach.COLOUR[c_]) for p, q, w, c_ in genroom.LAMPS])      # the four that held the turbine generators
    place.append(dict(id=r['id'], type=kind, at=B(o), yaw=round(math.atan2(out.y, out.x)-math.pi/2, 5), door=round(door, 3), variant=(2*k if r['type'] == 'Operations room' else k) % max(3, len(templates[r['type']]['variants'])) if kind == r['type'] else gen or 0, shut=[i+1 for i in miss]))
json.dump(dict(templates=templates, rooms=place), open(f'{OUT}/rooms.json', 'w')); print('rooms placed', len(place), 'shuttered windows', sum(len(p['shut']) for p in place), 'doors off centre', [(p['id'], p['door']) for p in place if abs(p['door']) > .1])

if REN:
    sc = bpy.context.scene; w = sc.world; w.use_nodes = True; w.node_tree.nodes.get('Background', next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND')).inputs[0].default_value = (.004, .006, .012, 1)
    for p, k in LAMPS: l = bpy.data.lights.new('l', 'POINT'); l.energy = 95*k; l.color = (1, .87, .70); l.shadow_soft_size = .3; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .03; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = 1100, 700; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .2
    VW = {'A': ((.2, -2.75, 1.7), (-.2, 1.5, 1.1), 15, 0), 'Aside': ((-1.9, 2.0, 1.7), (3.6, -1.6, 1.0), 16, 0), 'Aback': ((2.8, 2.1, 1.75), (-3.2, -1.2, 1.1), 16, 0), 'Bbunk': ((.9, .4, 1.65), (4.2, 1.9, 1.1), 18, 1), 'C': ((1.3, -.5, 1.65), (-.6, 2.7, .8), 18, 2), 'rota': ((-2.6, .5, 1.6), (-3.8, -.9, 1.6), 22, 0), 'nook': ((3.0, 1.5, 1.35), (4.4, .5, 1.0), 20, 0), 'drink': ((3.0, -1.2, 1.55), (4.5, -1.9, 1.15), 24, 0), 'wash': ((-2.35, -1.6, 1.65), (-4.0, -2.2, 1.0), 13, 1)}
    for s_ in shutters: s_.hide_render = True
    for n in (sys.argv[5].split(',') if len(sys.argv) > 5 else VW):
        p, t, f, v = VW[n]
        for i, q in enumerate(bag): q.hide_render = i != v
        wd.hide_render = n == 'wash'; cam.matrix_local = M.Translation(V(p)) @ (V(t)-V(p)).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/k_{n}.png'; bpy.ops.render.render(write_still=True)
