"""Finds lamps that burn white patches, and with --fix gives them a weaker kind. Every Socket_Light of the big halls has the strength its name says (web/src/viewer.js, the same steps as bevy_demo/src/hangar.rs; read from the viewer).
From each lamp 1500 rays go out. Where one meets a floor, wall or machine with more light than BURNT (strength / distance squared x cosine; a Bay lamp 16 m over a floor gives 3.5, 9.5 m gives 10), that bit of surface counts as burnt.
Ceilings do not count, nor do pieces so near and small that they are the lamp's own holder. Coloured lamps (Core, Hot, Night, Water, Cold) are left alone.
A lamp is never made so weak that the middle of what it lights gets less than ENOUGH. The hangar stays as it is: its light was approved.
--fix only renames the lamp nodes, Socket_Light_Bay_L0 to Socket_Light_Soft_L0 and so on: run it after building halls.   usage: python check_lamps.py <ships dir> [part of a hall's name] [--fix]"""
import json, struct
import bpy, sys, glob, os, re, math
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
FIX = '--fix' in sys.argv; arg = [a for a in sys.argv[1:] if a != '--fix']; A = arg[0]; only = arg[1] if len(arg) > 1 else ''; STEPS = ('Hall', 'Sun', 'Bay', 'Soft', 'Work', 'Room', 'Niche'); BURNT = 10.; ENOUGH = 1.5; OKAY = lambda I: 30. if I > 100 else 3.; LEAVE = ('hangar',); t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../web/src/viewer.js')).read(); LAMP = {k: float(v) for k, v in re.findall(r'(\w+): \[(\d+), \d+, ', re.search(r'SOCKET = \{(.*?)\};', t, re.S)[1])}; ROOM = 45.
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
print('lamps', total, 'that burn something', bad)
sys.exit(0 if FIX else min(bad, 1))
