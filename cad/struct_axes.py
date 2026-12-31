"""Moments of inertia of the ship from a list of parts, with an error band, for the flat turn (struct_turn.py). Axes x starboard, y bow, z up.   run: python struct_axes.py"""
import math, numpy as np, trimesh, os
R = np.random.default_rng(7); HERE = os.path.dirname(os.path.abspath(__file__)); SH = .35          # t for each m2 of shell, everything on it included: the largest guess of the mass list
# part, t, how sure (one standard deviation), boxes x0 x1 y0 y1 z0 z1 ('m' = the same to port), group
P = [('shield water', 167170, .02, [(-57, 57, -384, -306, 36, 55.2)], ''), ('shield tank steel', 22700, .15, [(-57, 57, -384, -306, 32, 60)], ''), ('side water tanks', 72000, .02, [(58, 80, 172, 306, 4, 17.9), 'm'], 'water'),
     ('hydrogen 1', 4862, .02, [(47, 76, -296, -267, -36, 36), 'm'], 'hydrogen'), ('hydrogen 2', 2914, .02, [(47, 70, -264, -241, -36, 36), 'm'], 'hydrogen'), ('hydrogen 3', 465, .02, [(44.5, 57.5, -237.5, -224.5, -36, 36)], 'hydrogen'), ('oxygen balls', 7512, .02, [(-36, 36, -298, -280, 10, 28)], 'oxygen'), ('oxygen drums', 13878, .02, [(-36, 36, -297, -279, -36, -10)], 'oxygen'), ('tank steel', 9000, .2, [(44, 76, -296, -224, -36, 36), 'm'], ''),
     ('jump drive', 17100, .15, [(-30, 30, -257, -195, -30, 33)], ''), ('reactor and its hall, generators', 40000, .3, [(-34, 34, -384, -304, -32, 32)], ''), ('rear engines and pumps', 9000, .4, [(-60, 60, -470, -388, -45, 50)], ''), ('lead loops', 26000, .1, [(42, 75, -366, -318, -24, 22), 'm'], ''), ('decks and goods, fore', 36000, .4, [(-70, 70, 150, 320, -36, 68)], ''),
     ('steel: pylons', 14800, .15, [(80, 145, -400, -250, -25, 5), 'm'], ''), ('steel: spine', 12100, .1, [(-25, 25, -185, 130, -25, 25)], ''), ('steel: hull aft', 16400, .15, [(-80, 80, -468, -170, -57, 63)], ''), ('steel: jump hall floors, FW1', 14700, .1, [(-38, 38, -262, -190, -38, 42)], ''), ('steel: roofs, floors, walls of halls', 60700, .15, [(-80, 80, -425, 360, -36, 45)], ''), ('cistern: lining, posts, screen', 20000, .15, [(-60, 60, -384, -300, -57, -36)], ''),
     ('flywheels and armour in the nacelles', 32200, .1, [(152, 180, -150, -100, -36, -8), 'm'], '')]
def mirror(b): return (-b[1], -b[0], *b[2:])
def mom(m, bx):
    """m, first and second moments of evenly filled boxes"""
    b = np.array(bx, float); v = np.prod(b[:, 1::2]-b[:, ::2], axis=1); w = m*v/v.sum(); c = (b[:, 1::2]+b[:, ::2])/2; s = (b[:, 1::2]-b[:, ::2])**2/12; return np.r_[m, w@c, w@(c*c+s), (w*c[:, 1]*c[:, 2]).sum()]
def shells():
    sc = trimesh.load(os.path.join(HERE, '../bevy_demo/assets/ships/perihelion_collider.glb')); o = []
    for n in sc.graph.nodes_geometry:
        M, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(M); hu = m.convex_hull.area; t = m.triangles; a = m.area_faces; t = np.stack([t[:, :, 0], -t[:, :, 2], t[:, :, 1]], 2); c = t.mean(1); q = (t**2).sum(1)/12+9*c*c/12; yz = ((t[:, :, 1]*t[:, :, 2]).sum(1)+9*c[:, 1]*c[:, 2])/12
        o.append((n, np.r_[a.sum(), a@c, a@q, a@yz]*SH, min(1., hu/a.sum())))
    return o
def axes(L):
    """about the centre of mass: upright, across, along, share by which upright is larger, lean of the axis in degrees"""
    q = np.sum(L, 0); M = q[0]; c = q[1:4]/M; X, Y, Z = q[4:7]/M-c*c; yz = q[7]/M-c[1]*c[2]; k = M*1e3; T = np.array([[Y+Z, 0, 0], [0, X+Z, -yz], [0, -yz, X+Y]]); w = np.linalg.eigvalsh(T); lean = math.degrees(.5*math.atan2(2*yz, Y-Z)); up = w[2]; ac = Y+Z; return k*up, k*ac, k*(X+Z), (up-ac)/ac, lean, M, c
if __name__ == '__main__':
    HULL = shells(); BX = {n: [b for q in bx for b in ((q,) if q != 'm' else (mirror(bx[0]),))] for n, _, _, bx, _ in P}
    def ship(fill, hull=1., f=None, nac=1.):
        L = [m*(hull if f is None else hull*f.get(n, 1.))*(nac if n.startswith('Nacelle') else 1.) for n, m, _ in HULL]
        for n, t, s, bx, g in P:
            k = fill.get(g, 1.); k = k*(1 if f is None else f[n]); bb = BX[n]
            if g and fill.get(g, 1.) < 1: bb = [(b[0], b[1], (b[2] if b[2] < -158 else b[3]-(b[3]-b[2])*fill[g]), (b[2]+(b[3]-b[2])*fill[g] if b[2] < -158 else b[3]), b[4], b[5]) for b in bb] if fill[g] > 0 else bb          # what is left lies on the side away from the middle
            L.append(mom(t*k, bb))
        return L
    print('shells t', round(sum(m[0] for _, m, _ in HULL)), 'nacelles', round(sum(m[0] for n, m, _ in HULL if n.startswith('Nacelle'))))
    tot = []
    for n, m, _ in HULL: tot.append((m[4]-(m[6]-0), n, m[0]))
    print('largest shares in x2 - z2, 1e9 t m2:', [(n, round(v/1e6, 2), round(t)) for v, n, t in sorted(tot, key=lambda q: -abs(q[0]))[:6]])
    S_ = {'full': {}, 'half': dict(water=.5, hydrogen=.5, oxygen=.5), 'empty': dict(water=0., hydrogen=0., oxygen=0.), 'water out, propellant full': dict(water=0.), 'propellant out, water full': dict(hydrogen=0., oxygen=0.), 'hydrogen out only': dict(hydrogen=0.), 'oxygen half, rest full': dict(oxygen=.5), 'hydrogen half, rest full': dict(hydrogen=.5), 'water half, rest full': dict(water=.5)}
    for n, fl in S_.items():
        a = axes(ship(fl)); D = []
        for _ in range(3000):
            f = {p[0]: max(.2, R.normal(1, p[2])) for p in P}; f |= {q[0]: max(.3, R.normal(1, .25)) for q in HULL}; D.append(axes(ship(fl, max(.4, R.normal(1, .25)), f))[3])
        D = np.array(D)*100; print(f'{n:28s} {a[5]:9,.0f} t, middle y {a[6][1]:.0f} z {a[6][2]:.0f}: upright {a[0]:.3g}, across {a[1]:.3g}, along {a[2]:.3g} kg m2; upright larger by {a[3]:.1%}, band {np.percentile(D, .5):.1f} to {np.percentile(D, 99.5):.1f} %, least of 3,000 {D.min():.1f} %; axis leans {a[4]:.1f} deg')
