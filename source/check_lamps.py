"""Finds lamps that burn white patches, and with --fix gives them a weaker kind. Every Socket_Light of the big halls has the strength its name says (web/src/viewer.js, the same steps as bevy_demo/src/hangar.rs; read from the viewer).
From each lamp 1500 rays go out. Where one meets a floor, wall or machine with more light than BURNT (strength / distance squared x cosine; a Bay lamp 16 m over a floor gives 3.5, 9.5 m gives 10), that bit of surface counts as burnt.
Ceilings do not count, nor do pieces so near and small that they are the lamp's own holder. Coloured lamps (Core, Hot, Night, Water, Cold) are left alone.
A lamp is never made so weak that the middle of what it lights gets less than ENOUGH. The hangar stays as it is: its light was approved.
--fix only renames the lamp nodes, Socket_Light_Bay_L0 to Socket_Light_Soft_L0 and so on: run it after building halls.   usage: python check_lamps.py <ships dir> [part of a hall's name] [--fix] [--dark]
--dark also lists places where people walk that get less than DIM from the ten nearest lamps, which is what the website lights (lit strips and screens not counted, so a listed place may still be fine: look)."""
import json, struct
import bpy, sys, glob, os, re, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
FIX = '--fix' in sys.argv; DARK = '--dark' in sys.argv; DIM = 1.5; allDark = 0; arg = [a for a in sys.argv[1:] if a[:2] != '--']; A = arg[0]; only = arg[1] if len(arg) > 1 else ''; STEPS = ('Hall', 'Sun', 'Bay', 'Soft', 'Store', 'Work', 'Room', 'Niche'); BURNT = 10.; ENOUGH = 1.5; OKAY = lambda I: 30. if I > 100 else 3.; LEAVE = ('hangar',); t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web/src/viewer.js')).read(); LAMP = {k: float(v) for k, v in re.findall(r'(\w+): \[(\d+), \d+, ', re.search(r'SOCKET = \{(.*?)\};', t, re.S)[1])}; ROOM = 45.; REACH = {k: float(v) for k, v in re.findall(r'(\w+): \[\d+, (\d+), ', re.search(r'SOCKET = \{(.*?)\};', t, re.S)[1])}
n = 1500; g = math.pi*(3-5**.5); RAYS = [V((math.sqrt(1-z*z)*math.cos(g*i), math.sqrt(1-z*z)*math.sin(g*i), z)) for i in range(n) for z in (1-2*(i+.5)/n,)]; bad = 0; total = 0
for f in sorted(glob.glob(f'{A}/interior_*.glb')):
    name = os.path.basename(f)[9:-4]
    if f.endswith('_collider.glb') or only not in name or name in LEAVE: continue
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update(); v, p, L = [], [], []
    for o in bpy.data.objects:
        if o.name.startswith('Socket_Light_'): L.append((o.name[13:], o.matrix_world.translation.copy()))
        if o.type == 'MESH': k = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; p += [[k+i for i in q.vertices] for q in o.data.polygons]
    if not L: continue
    T = BVHTree.FromPolygons(v, p); total += len(L)
    # places to stand: every 4 m, each level with 2 m of headroom. Light at the height of the chest from every lamp that is seen from there
    c_ = f[:-4]+'_collider.glb'; dark = []; stood = 0
    if DARK and os.path.exists(c_):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=c_); bpy.context.view_layer.update(); cv, cp = [], []
        for o in set(bpy.data.objects)-old:
            if o.type == 'MESH': k = len(cv); cv += [o.matrix_world @ q.co for q in o.data.vertices]; cp += [[k+i for i in q.vertices] for q in o.data.polygons]
        C = BVHTree.FromPolygons(cv, cp); lo, hi = [[g(q[i] for q in cv) for i in range(3)] for g in (min, max)]; dn = V((0, 0, -1))
        for ix in range(int((hi[0]-lo[0])/4)+1):
            for iy in range(int((hi[1]-lo[1])/4)+1):
                x, y, z = lo[0]+2+4*ix, lo[1]+2+4*iy, hi[2]+1
                while (h := C.ray_cast(V((x, y, z)), dn))[0]:
                    z = h[0].z-.05
                    if abs(h[1].z) < .8 or (u := C.ray_cast(h[0]+V((0, 0, .05)), -dn, 2))[0] or not C.ray_cast(h[0]+V((0, 0, 1)), -dn)[0]: continue
                    if any((e := C.ray_cast(h[0]+V((i, j, .5)), dn, 1))[0] is None or abs(e[0].z-h[0].z) > .15 for i, j in ((.9, 0), (-.9, 0), (0, .9), (0, -.9))): continue       # the top of a pipe or a beam is no floor
                    q = h[0]+V((0, 0, 1.3)); stood += 1; s = 0      # as the website does: the ten nearest lamps, no shadows, fading out at each lamp's reach
                    for nm, l in sorted(L, key=lambda e: (e[1]-q).length_squared)[:10]: d = max(1, (l-q).length); k = nm.split('_')[0]; s += LAMP.get(k, ROOM)/d**2*max(0, 1-(d/REACH.get(k, 18))**4)**2
                    s < DIM and dark.append((s, h[0]))
        if dark: allDark += len(dark); w = sorted(dark, key=lambda e: e[0])[:int(os.environ.get('LIST', 4))]; print(f'{name:18s} too dark to walk: {len(dark)} of {stood} places, the darkest', '  '.join(f'({q.x:.0f}, {q.y:.0f}, {q.z:.0f}) {s:.2f}' for s, q in w))
    new = {}
    for nm, q in L:
        kind = nm.split('_')[0]; I = LAMP.get(kind, ROOM); hits = []
        for r in RAYS:
            h = T.ray_cast(q, r, math.sqrt(I/BURNT))
            if h[0] is not None and h[3] >= .8 and not (r.z > .35 and abs(h[1].z) > .5): hits.append((h[3], max(.02, abs(h[1].dot(r)))))
        burnt = lambda s: sum(4*math.pi/n*d*d/c*min(8, max(1, s/d**2*c/BURNT/4)) for d, c in hits if s/d**2*c > BURNT)   # a very bright piece counts up to eight times
        if burnt(I) <= OKAY(I): continue
        far = sorted(h[3] if (h := T.ray_cast(q, r, 60))[0] else 60 for r in RAYS if r.z < .35); least = ENOUGH*far[len(far)//2]**2; able = [k for k in STEPS if LAMP[k] < I and LAMP[k] >= min(least, 330)]
        to = next((k for k in able if burnt(LAMP[k]) <= OKAY(LAMP[k])), able[-1] if able else kind) if kind in STEPS or kind not in LAMP else ''
        if to == kind: continue
        bad += bool(to)
        if to: new['Socket_Light_'+nm] = 'Socket_Light_'+to+nm[len(kind):]
        print(f'{name:18s} {nm:20s} strength {I:5.0f} burnt {burnt(I):5.0f} m2  at {q.x:7.1f} {q.y:7.1f} {q.z:6.1f}  {"-> "+to if to else "coloured, left"}')
    if FIX and new:
        b = open(f, 'rb').read(); k = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+k])
        for o in j['nodes']: o['name'] = new.get(o.get('name'), o.get('name'))
        t = json.dumps(j, separators=(',', ':')).encode(); t += b' '*(-len(t) % 4); b = b[:8]+struct.pack('<III', 20+len(t)+len(b)-20-k, len(t), 0x4E4F534A)+t+b[20+k:]; open(f, 'wb').write(b)
# the lamps of the rooms (rooms.json): bare metres from a wall or a table. Counted apart; to weaken one, change LAMPS in the room's own source
BR = 60.; R_ = json.load(open(f'{A}/rooms.json')); rt = rb = 0
for kind, t in sorted(R_['templates'].items()) if not only or only == 'rooms' else ():
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f"{A}/{os.path.basename(t['file'])}"); bpy.context.view_layer.update(); v, p = [], []
    for o in bpy.data.objects:
        if o.type == 'MESH': k = len(v); v += [o.matrix_world @ q.co for q in o.data.vertices]; p += [[k+i for i in q.vertices] for q in o.data.polygons]
    T = BVHTree.FromPolygons(v, p)
    for i, l in enumerate(t['lamps']):
        rt += 1; q = V((l['at'][0], -l['at'][2], l['at'][1])); I = l['strength']*5.6; hits = []      # 5.6: web/src/viewer.js
        for r in RAYS:
            h = T.ray_cast(q, r, math.sqrt(I/BR))
            if h[0] is not None and h[3] > .08 and not (r.z > .35 and abs(h[1].z) > .5): hits.append((h[3], max(.02, abs(h[1].dot(r))), h[0]))
        burn = [(4*math.pi/n*d*d/c, I/d**2*c, w) for d, c, w in hits if I/d**2*c > BR]; m2 = sum(b[0] for b in burn)
        if m2 < float(os.environ.get('ROOMOK', .05)): continue
        rb += 1; w = max(burn, key=lambda b: b[1]); print(f'{kind:24s} lamp {i:2d} strength {l["strength"]:4.2f} burnt {m2:5.2f} m2  at {q.x:6.2f} {q.y:6.2f} {q.z:5.2f}  worst {w[1]:5.0f} at {w[2].x:.2f} {w[2].y:.2f} {w[2].z:.2f}')
print('lamps', total, 'that burn something', bad, ' room lamps', rt, 'close to something', rb)
sys.exit(0 if FIX else min(bad, 1))
