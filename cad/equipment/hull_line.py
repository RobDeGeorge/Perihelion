"""Height of the outer hull over or under a point, read from the model of the game (bevy_demo/assets/ships/perihelion_lod0.glb)."""
from kit import HERE
import functools, numpy as np
@functools.lru_cache(None)
def tri():
    import trimesh; s = trimesh.load(f'{HERE}/../../bevy_demo/assets/ships/perihelion_lod0.glb', process=False); T = []
    for k in s.graph.nodes_geometry: M, q = s.graph[k]; g = s.geometry[q]; T.append(trimesh.transform_points(g.vertices, M)[g.faces])
    T = np.concatenate(T); return np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1)
def heights(x, y):
    """all heights where a vertical line meets the hull, from low to high"""
    T = tri(); a, b, c = T[:, 0], T[:, 1], T[:, 2]; x += .013; y += .017; d = (b[:, 0]-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(b[:, 1]-a[:, 1]); ok = np.abs(d) > 1e-9; d = np.where(ok, d, 1)
    u = ((x-a[:, 0])*(c[:, 1]-a[:, 1])-(c[:, 0]-a[:, 0])*(y-a[:, 1]))/d; v = ((b[:, 0]-a[:, 0])*(y-a[:, 1])-(x-a[:, 0])*(b[:, 1]-a[:, 1]))/d; m = ok & (u >= 0) & (v >= 0) & (u+v <= 1)
    return sorted(map(float, (a[:, 2]+u*(b[:, 2]-a[:, 2])+v*(c[:, 2]-a[:, 2]))[m]))
