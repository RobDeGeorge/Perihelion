"""Do the cables and the bridge clear the ship?  For every vertical line: where it lands on the hull and how near it passes to anything higher up. run: python study/twin/clear.py"""
import json, os
import numpy as np, trimesh
H = os.path.dirname(os.path.abspath(__file__)); sc = trimesh.load(H+'/../../bevy_demo/assets/ships/perihelion_lod1.glb'); P = []
for n in sc.graph.nodes_geometry:
    M, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(M); P.append(trimesh.sample.sample_surface(m, max(200, int(m.area/1.5)), seed=1)[0]); P.append(m.vertices)
P = np.vstack(P); P = np.c_[P[:, 0], -P[:, 2], P[:, 1]]                       # x starboard, y bow, z up
def look(x, y, r):
    d = np.hypot(P[:, 0]-x, P[:, 1]-y); near = P[d < r+.8]; z = near[:, 2].max() if len(near) else None
    if z is None: return None, None
    return z, d[P[:, 2] > z+3].min()
out = []
for x in (30, 52, 62, 72):
    for y in (330, 215, 90, -30, -150, -290, -410): z, c = look(x, y, .8); out.append((f'hull x {x}', x, y, z, c))
for x in (150, 166, 180):
    for y in (-130, -370): z, c = look(x, y, .8); out.append((f'nacelle x {x}', x, y, z, c))
for y in (130, 110, 60, 30, 0, -60, -100): z, c = look(0, y, 6); out.append(('bridge', 0, y, z, c))
for o in out: print(o[0], 'y', o[2], 'lands at z', None if o[3] is None else round(float(o[3]), 1), ' clear of higher parts by', None if o[4] is None else round(float(o[4]), 1), 'm')
r = P[(np.abs(P[:, 0]) < 8) & (P[:, 1] < -290) & (P[:, 2] > 95)]; print('radiator: x', r[:, 0].min(), r[:, 0].max(), 'y', r[:, 1].min(), r[:, 1].max(), 'top', r[:, 2].max())
