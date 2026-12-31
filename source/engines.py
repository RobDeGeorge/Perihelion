"""The 18 engines inside the five fixed bells, the plate against the heat behind them, and their light.
Places: cad/equipment/engine_places.csv; frame, plate and liner: cad/equipment/engine.py and bells.py. usage: python engines.py texdir      draws the picture of the light"""
import csv, math, os, sys
PLACES = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../cad/equipment/engine_places.csv'))))
PLATE, END, RE = -488., -497., .915                 # y of the plate and of the nozzle exits, radius of a nozzle
FRAME = {'main': (12, 12., .1365), 'lower': (6, 4., .11), 'upper': (6, 4., .11)}                     # points round the lattice drum, its radius, radius of a tube
FULL = {'main': 29., 'lower': 11., 'upper': 11.5}; JET = 26.                                        # radius of the bells; m of jet that can be seen
def picture(out, n=512):
    """one picture with four tiles: light in a main bell, light in a small bell, a jet from the side, light on the two liners. Alpha says how much"""
    import numpy as np; from PIL import Image
    h = n//2; q = (np.arange(h)+.5)/h; U, W = np.meshgrid(q, q); X, Z = U*2-1, W*2-1; R = np.hypot(X, Z); P = np.zeros((n, n, 4)); DEEP, PALE = np.array((.10, .36, 1.)), np.array((.72, .88, 1.))
    def tile(i, j, a, w): a = np.clip(a, 0, 1); w = np.clip(w, 0, 1)[..., None]; P[i*h:(i+1)*h, j*h:(j+1)*h] = np.concatenate([DEEP*(1-w)+PALE*w, a[..., None]], 2)
    for j, at in enumerate(([(12/29*math.cos(k*math.pi/3), 12/29*math.sin(k*math.pi/3)) for k in range(6)], [(-4/11, 0), (4/11, 0)])):
        d = [np.hypot(X-x, Z-z) for x, z in at]; s, m, w = (.075, .19, .42) if j == 0 else (.16, .32, .50); edge = np.clip((.985-R)/.26, 0, 1)
        near = sum(np.exp(-(k/s)**2) for k in d); mid = sum(np.exp(-(k/m)**2) for k in d); wide = sum(np.exp(-(k/w)**2) for k in d); tile(0, j, (.60*near+.50*mid+.62*wide/max(1, wide.max()))*edge, near+.45*mid+.18*wide)
    c = np.exp(-(X/.36)**2)*np.clip((1-abs(X))/.2, 0, 1); tile(1, 0, .62*c*(1-W)**2.2*np.clip(W/.02, 0, 1), .55+.45*c*(1-W))
    tile(1, 1, .62-.40*W, .35*(1-W)); r = P[h:, h+h//2:]; k = np.clip((W[:, h//2:]-.55)/.35, 0, 1)[..., None]*np.clip((1.02-W[:, h//2:])/.06, 0, 1)[..., None]      # the last metres of a small liner stay dull red, about 1,120 K
    r[:] = r*(1-k)+np.concatenate([np.broadcast_to(np.array((.30, .045, .008)), (h, h-h//2, 3)), np.full((h, h-h//2, 1), .75)], 2)*k
    P[..., :3] = np.where(P[..., :3] <= .0031308, P[..., :3]*12.92, 1.055*P[..., :3]**(1/2.4)-.055); Image.fromarray((np.clip(P, 0, 1)*255+.5).astype(np.uint8)).save(f'{out}/jets.png', optimize=True)
if __name__ == '__main__': picture(sys.argv[1]); sys.exit()
from kit import *
import flight
CORE, GLOW = 19, 20                                 # materials in build_ship.py
def turned(s, o, prof, n, mat, col, out=True):
    """surface of revolution along the engine; prof: (y, radius) from bow to stern; seen from outside, or from the axis"""
    P = [(o[0]+math.sin(2*math.pi*i/n)*r, y, o[2]+math.cos(2*math.pi*i/n)*r) for y, r in prof for i in range(n)]
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; s.shared(P, [f[::-1] if out else f for f in F], mat, col)
def disc(s, o, y, r, n, mat, col, uv=None):
    """faces aft"""
    b = len(s.f); a = [2*math.pi*i/n for i in range(n)][::-1]; s.face([(o[0]+math.sin(t)*r, y, o[2]+math.cos(t)*r) for t in a], mat, col)
    if uv: s.uvs[b] = [uv(math.sin(t), math.cos(t)) for t in a]
def inside(s, g, kind, x, z, name):
    """all there is in one bell from the plate aft. s: section for the metal, g: for the light"""
    r = FULL[kind]; o = (x, 0, z); yt = lambda t: -464-36*t; liner = [(yt(t), a*r) for t, a in ((2/3, .69), (.70, .72), (.84, .82), (1., 1.05))]; n = 48 >> LOD if LOD < 2 else 12; big = kind == 'main'
    turned(s, o, liner, n, flight.METAL, GUN, False); disc(s, o, PLATE, r*.69, n, HULL, (.10, .095, .09))
    E = [(float(p['swing x']), float(p['swing z'])) for p in PLACES if p['bell'] == kind and math.hypot(float(p['swing x'])-x, float(p['swing z'])-z) < r]; assert len(E) == (6 if big else 2), (name, len(E))
    if LOD < 2:
        k, R_, t = FRAME[kind]; y1 = -493.14; y0 = PLATE+.1; at = lambda i, y: V((x+R_*math.cos(2*math.pi*i/k), y, z+R_*math.sin(2*math.pi*i/k))); m = 8 >> LOD
        for i in range(k):
            for a, b, q in ((at(i, y0), at(i, y1), t), (at(i, y1), at(i+1, y1), t*.8), (at(i+(i % 2), y0), at(i+1-(i % 2), y1), t*.8), (V((x, y1, z)), at(i, y1), t*.6)): LOD and q < t or cyl(s, a, b, q, None, m, HULL, GREY, False)
        cyl(s, (x, y0, z), (x, y1-.3, z), t*.6, None, m, HULL, GREY, False)
        for u, v in E:
            p = (u, 0, v); w = 24 >> LOD; bell_ = [(-494.45, .15), (-494.75, .34), (-495.3, .55), (-496.1, .76), (END, RE)]
            turned(s, p, [(-493.1, .20), (-493.9, .24), (-494.25, .23), *bell_], w, flight.METAL, flight.NICKEL); turned(s, p, [(y, q-.02) for y, q in bell_], w, flight.METAL, GUN, False)
            if LOD == 0:
                for y in (-495.0, -495.5, -496.0, -496.5): q = lerp(.34, .55, (-494.75-y)/.55) if y > -495.3 else lerp(.55, .76, (-495.3-y)/.8) if y > -496.1 else lerp(.76, RE, (-496.1-y)/.9); cyl(s, (u, y+.03, v), (u, y-.03, v), q+.035, None, 24, flight.METAL, GUN)
                for dx, q, ya, yb in ((.64, .21, -493.95, -495.05), (-.60, .19, -494.05, -495.0)):              # pumps, their inlets, and the pipes to the chamber
                    cyl(s, (u+dx, ya, v), (u+dx, yb, v), q, None, 14, flight.METAL, flight.NICKEL); cyl(s, (u+dx, PLATE, v), (u+dx, ya, v), .09, None, 8, flight.METAL, flight.WHITE_PAINT, False); cyl(s, (u+dx, yb+.15, v), (u, yb+.35, v), .07, None, 8, flight.METAL, flight.NICKEL, False)
                cyl(s, (u, -493.9, v+.52), (u, -494.5, v+.52), .16, None, 12, flight.METAL, GUN); [cyl(s, (u+e*.33, -493.3, v-.33), (u+e*.17, -494.3, v-.17), .05, None, 8, flight.METAL, flight.WHITE_PAINT) for e in (-1, 1)]
    # light: the chamber seen through the nozzle, gas that fills the bell, light on the liner, thin jets
    b = .008; T = lambda i, j: lambda a, c: (j/2+(.5+.5*a)*.5*(1-2*b)+b/2, .5*(1-i)+(.5-.5*c)*.5*(1-2*b)+b/2)
    for u, v in E: disc(g, (u, 0, v), END+.12, RE-.05, 24 >> LOD if LOD < 2 else 6, CORE, OFF)
    w = 32 if LOD == 0 else 16; q = .935*r; disc(g, o, END-.35, q, n, GLOW, OFF, T(0, 0 if big else 1))
    w = n; L = [(y, q-.06) for y, q in liner]            # the same corners as the liner, so that the two never cross
    for (ya, ra), (yb, rb) in zip(L, L[1:]):
        for i in range(w):
            c, d = (V((math.sin(2*math.pi*k/w), 0, math.cos(2*math.pi*k/w))) for k in (i, i+1)); f = [V((x, y, z))+e*a for e, y, a in ((c, ya, ra), (d, ya, ra), (d, yb, rb), (c, yb, rb))]; k = len(g.f); g.face(f, GLOW, OFF)
            h = lambda y: 1-(liner[0][0]-y)/(liner[0][0]-liner[3][0]); c_ = .625 if big else .875; g.uvs[k] = [(c_+e, .01+.48*h(y)) for e, y in ((-.03, ya), (.03, ya), (.03, yb), (-.03, yb))]      # some width in the picture: triangles without any have no tangent and are dropped
    if LOD < 2:
        for u, v in E:                                  # three cones in one another: soft at the edge from every side
            for q, X in ((.45, .10), (.95, .30), (1.55, .52)):
                m = 12 >> LOD; Y = [END+.05-JET*k for k in ((0, .12, .35, 1) if LOD == 0 else (0, 1))]; c = [[V((u+math.sin(2*math.pi*i/m)*q*k, y, v+math.cos(2*math.pi*i/m)*q*k)) for i in range(m+1)] for y in Y for k in [1+1.2*(END-y)/JET]]
                for j in range(len(Y)-1):
                    for i in range(m): k = len(g.f); g.face([c[j+1][i], c[j+1][i+1], c[j][i+1], c[j][i]], GLOW, OFF, True); g.uvs[k] = [T(1, 0)(X+e, 2*(END+.05-y)/JET-1) for e, y in ((-.04, Y[j+1]), (.04, Y[j+1]), (.04, Y[j]), (-.04, Y[j]))]
