"""Does the outside work? Follows rays from every nozzle, port, dish and radiator through the hull model. usage: python check_outside.py <outdir with perihelion_lod0.glb and outside.json>"""
import bpy, sys, json, math, numpy as np, random
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from scipy.optimize import linprog
D = sys.argv[1]; Q = json.load(open(f'{D}/outside.json')); random.seed(1); bad = 0
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{D}/perihelion_lod0.glb'); P, F, N = [], [], []
for o in bpy.data.objects:
    if o.type == 'MESH' and not o.name.startswith('EngineGlow'): b = len(P); P += [o.matrix_world @ v.co for v in o.data.vertices]; F += [[b+i for i in f.vertices] for f in o.data.polygons]; N += [o.name]*len(o.data.polygons)
T = BVHTree.FromPolygons(P, F)
def say(ok, *a):
    global bad; bad += not ok; print('ok  ' if ok else 'BAD ', *a)
def cone(d, half, n=60):
    u = d.orthogonal().normalized(); w = d.cross(u)
    for i in range(n): a = 2.39996*i; k = math.radians(half)*math.sqrt((i+.5)/n); yield d*math.cos(k)+(u*math.cos(a)+w*math.sin(a))*math.sin(k)
def hits(o, d, half, far, n=60):
    r = [T.ray_cast(o, k, far) for k in cone(d, half, n)]; return sorted({N[q[2]] for q in r if q[0] is not None})
# exhaust
for n, p, r in Q['engines']:
    h = {q for a in range(12) for q in hits(V(p)+V((math.sin(a*math.pi/6)*r*.95, -.6, math.cos(a*math.pi/6)*r*.95)), V((0, -1, 0)), 45, 2000, 30)}; say(not h, 'exhaust', n, '45 deg clear' if not h else h)
J = [(V(a), V(b)) for a, b in Q['jets']]; h = [(tuple(round(c) for c in a), tuple(round(c, 1) for c in d), q) for a, d in J if (q := hits(a+d*.1, d, 15, 400))]; say(not h, 'control jets', len(J), 'with 15 deg plume clear', len(J)-len(h), h[:6])
# turning: every axis both ways with no push at all; and still every axis with any one pod dead
W = np.array([[*d, *a.cross(d)] for a, d in J]).T
def arm(ax, sg, keep, pure):
    c = -sg*W[3+ax]*keep; A = np.vstack([W[:3] if pure else W[:0], W[[3+k for k in range(3) if k != ax]]]); r = linprog(c, A_eq=A, b_eq=np.zeros(len(A)), bounds=[(0, k) for k in keep]); return -r.fun if r.success else 0
one = np.ones(len(J)); t = {f'{"+-"[sg < 0]}{"pitch roll yaw".split()[ax]}': arm(ax, sg, one, True) for ax in range(3) for sg in (1, -1)}; say(min(t.values()) > 50, 'turning without push, m of lever for jets of 1 N:', {k: round(v) for k, v in t.items()})
w = min(arm(ax, sg, np.array([0. if i//5 == dead else 1. for i in range(len(J))]), False) for dead in range(len(J)//5) for ax in range(3) for sg in (1, -1)); say(w > 50, 'any one pod dead, weakest axis', round(w))
# docking: 10 deg corridor
for p in Q['docks']: d = V((math.copysign(1, p[0]), 0, 0)); h = hits(V(p)+d*2.5, d, 10, 1000); say(not h, 'approach to port', [round(c) for c in p], '10 deg clear' if not h else h)
# escape pods: a pod 2.3 m across leaves level, up to 3 deg off line past the ribs of the trench, up to 6 deg off from 3 m out
def way(o, d, r, off):
    u = d.orthogonal().normalized(); w = d.cross(u); g = [T.ray_cast(o+q*r, (d+q*math.tan(math.radians(off))).normalized(), 3000) for q in (u*math.cos(a*math.pi/16)+w*math.sin(a*math.pi/16) for a in range(32))]; return min((q[3] for q in g if q[0] is not None), default=None)
h = [(n//4, tuple(round(c) for c in a), k, round(g, 1)) for n, (a, b) in enumerate(Q['pods']) for a, b in [(V(a), V(b))] for k, g in ((3, way(a+b*.75, b, 1.15, 3)), (6, way(a+b*3, b, 1.2, 6))) if g is not None]
near = min((V(a)-V(b)).length for i, (a, _) in enumerate(Q['pods']) for b, _ in Q['pods'][:i]); fore = sum(a[1] > -73 for a, _ in Q['pods']); say(not h and near > 2.7 and fore*6 >= 380, 'escape pods', len(Q['pods']), 'seats', len(Q['pods'])*6, 'forward', fore*6, 'way out clear' if not h else h, 'nearest two', round(near, 2))
# sky seen by the dishes, each from the front of its own bowl, which turns about a pivot over its mast. Where the bowl itself would touch the hull: cad/equipment/dishes_limits.csv
sky = [V((math.cos(2.39996*i)*math.sqrt(1-z*z), math.sin(2.39996*i)*math.sqrt(1-z*z), z)) for i in range(3000) for z in [1-2*(i+.5)/3000]]
see = [[T.ray_cast(V(o)+d*(r*1.25), d, 3000)[0] is None for d in sky] for o, r in Q['dishes']]; tot = sum(map(any, zip(*see)))/len(sky); say(tot > .97, 'sky within reach of a dish', f'{tot:.1%}', [f'{sum(s)/len(s):.0%}' for s in see])
# radiators
def view(pts, n, k=40):
    o = 0; u = n.orthogonal().normalized(); w = n.cross(u)
    for p in pts:
        for i in range(k): a = random.random()*2*math.pi; q = random.random(); d = n*math.sqrt(1-q)+(u*math.cos(a)+w*math.sin(a))*math.sqrt(q); o += T.ray_cast(p+n*.15, d, 3000)[0] is None
    return o/len(pts)/k
import re; SRC = open(__file__.replace('check_outside', 'flight')).read(); FIN = eval(re.search(r'FIN = (dict\(.*?\))', SRC).group(1)); SIG = 5.67e-8
for nm, y0, y1, L, need, tm in (('forward', -85.6, 134., 18., 10723., 311.65-1.5), ('aft', -176., -88.4, 7., 4083., 311.65-1.5)):
    W = 63 if nm == 'aft' else 45; A = 12*(126-.16)*L if nm == 'aft' else 12*9*9.5*(L-.5); v = [view([V((random.uniform(1-W, W-1), random.uniform(y0+1, y1-1), sz*35.75)) for _ in range(120)], V((0, 0, sz))) for sz in (1, -1)]
    k = (sum(A*.88*.93*SIG*(q*tm**4-(1-q)*250**4) for q in v)-A*.15*1361*.95*.93)/1000; say(k >= need, 'hotel radiators', nm, 'see', [f'{q:.0%}' for q in v], f'of space, reject {k:,.0f} kW with one bank in full sun, needed {need:,.0f}')
# the panels under the belly, part of the aft loop: how much of space each square metre sees
lo_ = [q for x in range(16, 45, 3) for y in range(-262, -200, 3) for sx in (1, -1) for q in [T.ray_cast(V((sx*x, y, -200)), V((0, 0, 1)), 300)] if q[0] is not None and q[1].z < 0]
print('    belly panels see', f'{sum(view([q[0]], q[1], 20) for q in lo_)/len(lo_):.0%} of space')
# generator radiator. What it does not send straight to space warms the hull and the nacelles, which send it on in all directions: each ray is followed until it reaches space or comes back.
# Lost: whatever meets the wall itself, its masts, stays or pump housing (above the roof, within 16.5 m of the centre line)
def bounce(d, n):
    n = n if n.dot(d) < 0 else -n; u = n.orthogonal().normalized(); w = n.cross(u); a = random.random()*2*math.pi; q = random.random(); return n, n*math.sqrt(1-q)+(u*math.cos(a)+w*math.sin(a))*math.sqrt(q)
direct = sent = 0; via = {}; M_ = 60000
for i in range(M_):
    sx = 1-i%2*2; n = V((sx, 0, 0)); p = V((sx*.4, random.uniform(FIN['y0'], FIN['y1']), random.uniform(FIN['z0']+1, FIN['z1']-1))); d = bounce(-n, n)[1]; first = None
    for k in range(12):
        q, m, f, _ = T.ray_cast(p, d, 3000)
        if q is None: direct += k == 0; sent += 1; break
        if abs(q.x) < 16.5 and q.z > 85 and FIN['y0']-3 < q.y < FIN['y1']+3: break
        first = first or N[f]; m, d = bounce(d, m); p = q+m*.05
    if first: v = via.setdefault(first, [0, 0]); v[0] += 1; v[1] += q is None
direct /= M_; sent /= M_
k = 37300*(1.18*sent/.835-.07)      # cad/COORDINATION.md, round 4: 18 % to spare edge-on and 11 % with one white face in full sun, both for 83.5 % of the heat on its way to space
say(k > 1.05*37300, 'generator radiators see', f'{direct:.1%} of space, {sent:.1%} of the heat gets there, reject {k:,.0f} kW with one face in full sun, needed 37,300 kW, {k/37300-1:.0%} to spare; passed on by', {a: f'{c/b:.0%} of {b/M_:.1%}' for a, (b, c) in sorted(via.items(), key=lambda x: -x[1][0])[:4]})
# holes: a line of sight from outside must meet the front of a surface first. Seeing the back of one means that the skin is open there.
# About 100 hits in 300,000 are normal: open ends of thin pipes and joints between parts. A real opening adds hundreds or a cluster in one 20 m cell
from collections import Counter
hole = Counter(); M_ = 300000
for i in range(M_):
    y = random.uniform(-460, 480); z0 = 1-2*random.random(); a = random.random()*2*math.pi; k = math.sqrt(1-z0*z0); d = V((k*math.cos(a), z0, k*math.sin(a))); c = V((random.uniform(-90, 90), y, random.uniform(-40, 60))); q, n, j, _ = T.ray_cast(c-d*1500, d, 3000)
    if q is not None and n.dot(d) > .05 and not N[j].startswith(('Iris', 'Turret', 'Hangar')): hole[N[j], *(round(e/20)*20 for e in q)] += 1
say(sum(hole.values()) < M_*4e-4, 'holes in the skin:', sum(hole.values()), 'of', M_, 'lines of sight', hole.most_common(8))
print('faults', bad); sys.exit(bool(bad))
