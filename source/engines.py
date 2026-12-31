"""The 18 engines inside the five fixed bells, the plate against the heat behind them, and their light. In the main bells they stand before the iris (build_ship.py), in the small ones near the lip.
Places: cad/equipment/engine_places.csv; frame, plate and liner: net() and FR in cad/equipment/engine.py, bells.py. usage: python engines.py texdir      draws the picture of the light"""
import csv, math, os, sys
PLACES = list(csv.DictReader(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../cad/equipment/engine_places.csv'))))
KIND = {p['bell']: (float(p['swing y']), float(p['exit y'])) for p in PLACES}; RE = .915                   # y of swing and nozzle exit; radius of a nozzle
FULL = {'main': 29., 'lower': 11., 'upper': 11.5}; JET = 26.                                        # radius of the bells; m of jet that can be seen
BELL = {k: [(float(p['swing x']), float(p['swing z'])) for p in PLACES if p['bell'] == k] for k in FULL}; OFFS = {'main': math.dist(BELL['main'][0], BELL['main'][3])/2, 'small': math.dist(*BELL['upper'])/2}      # of the engines from the middle of the bell
PLATE = (lambda m: {'main': -468+float(m[1])-.01, 'lower': -468+float(m[2])-.01, 'upper': -468+float(m[2])-.01})(__import__('re').search(r'yp = (-[\d.]+) if big else (-[\d.]+)', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../cad/equipment/bells.py')).read())); GAS = {'main': .74, 'lower': .905, 'upper': .905}; DEEP_ = 1.      # aft face of the plate, y, from bells.py; size of the glowing gas as a share of the bell, and how far it is before the exits: the nozzles stand out against it
SMALL = dict(n=6, R=4., lv=(0, .263, .526, .79, 1), ball=.42, col=.1095, ring=.1095, dia=.1095, spoke=.0572); FRAME = dict(main=dict(n=12, R=9., lv=(0, .25, .5, .75, 1), ball=.36, col=.1365, ring=.1095, dia=.1095, spoke=.0841), lower=SMALL, upper=SMALL)
def picture(out, n=512):
    """one picture with four tiles: light in a main bell, light in a small bell, a jet from the side, light on the two liners. Alpha says how much"""
    import numpy as np; from PIL import Image
    h = n//2; q = (np.arange(h)+.5)/h; U, W = np.meshgrid(q, q); X, Z = U*2-1, W*2-1; R = np.hypot(X, Z); P = np.zeros((n, n, 4)); DEEP, PALE = np.array((.10, .36, 1.)), np.array((.72, .88, 1.))
    MA, SM = OFFS['main']/(GAS['main']*29), OFFS['small']/(GAS['upper']*11.25)
    def tile(i, j, a, w): a = np.clip(a, 0, 1); w = np.clip(w, 0, 1)[..., None]; P[i*h:(i+1)*h, j*h:(j+1)*h] = np.concatenate([DEEP*(1-w)+PALE*w, a[..., None]], 2)
    for j, at in enumerate(([(MA*math.cos(k*math.pi/3), MA*math.sin(k*math.pi/3)) for k in range(6)], [(-SM, 0), (SM, 0)])):
        d = [np.hypot(X-x, Z-z) for x, z in at]; s, m, w = (.085, .20, .42) if j == 0 else (.16, .32, .50); edge = np.clip((.985-R)/.26, 0, 1)
        near = sum(np.exp(-(k/s)**2) for k in d); mid = sum(np.exp(-(k/m)**2) for k in d); wide = sum(np.exp(-(k/w)**2) for k in d); tile(0, j, (.25*near+(.40-.18*j)*mid+(.60-.12*j)*wide/max(1, wide.max()))*edge, .30*near+(.12-.06*j)*mid)
    c = np.exp(-(X/.36)**2)*np.clip((1-abs(X))/.2, 0, 1); tile(1, 0, .48*c*(1-W)**2.2*np.clip(W/.02, 0, 1), .30+.45*c*(1-W))
    tile(1, 1, .52-.34*W, .18*(1-W)); r = P[h:, h+h//2:]; k = np.clip((W[:, h//2:]-.55)/.35, 0, 1)[..., None]*np.clip((1.02-W[:, h//2:])/.06, 0, 1)[..., None]      # the last metres of a small liner stay dull red, 950 K
    r[:] = r*(1-k)+np.concatenate([np.broadcast_to(np.array((.30, .045, .008)), (h, h-h//2, 3)), np.full((h, h-h//2, 1), .55)], 2)*k
    P[..., :3] = np.where(P[..., :3] <= .0031308, P[..., :3]*12.92, 1.055*P[..., :3]**(1/2.4)-.055); Image.fromarray((np.clip(P, 0, 1)*255+.5).astype(np.uint8)).save(f'{out}/jets.png', optimize=True)
if __name__ == '__main__': picture(sys.argv[1]); sys.exit()
from kit import *
import flight
RI = [(.45, .50), (.70, .72), (.84, .82), (1., 1.05)]                                              # liner, bells.py: (share of the length, share of the radius)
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
    r = FULL[kind]; o = (x, 0, z); SW, END = KIND[kind]; pl = PLATE[kind]; yt = lambda t: -464-36*t; t0 = (-464-pl)/36; r0 = (.50+(t0-.45)*.88)*r; liner = [(pl, r0), *((yt(t), a*r) for t, a in RI[1:])]; n = 48 >> LOD if LOD < 2 else 12; big = kind == 'main'
    turned(s, o, liner, n, flight.METAL, GUN, False); disc(s, o, pl, r0, n, HULL, (.10, .095, .09))
    if big and LOD == 2: turned(s, o, [(-492.8, .64*r), (-493.4, .80*r)], n, flight.METAL, GUN, False)      # from afar the open iris is a ring
    E = [q for q in BELL[kind] if math.dist(q, (x, z)) < r]; assert len(E) == (6 if big else 2), (name, len(E))
    if LOD < 2:
        f = FRAME[kind]; k = f['n']; m = 8 >> LOD; H_ = SW+468+.281+f['ball']; lv = [-468-.30+(H_+.30)*q for q in f['lv']]; at = lambda l, i: V((x+f['R']*math.cos(2*math.pi*i/k), lv[l], z+f['R']*math.sin(2*math.pi*i/k)))      # net() in engine.py
        def bar(a, b, what):                            # the part of a tube aft of the plate
            if a.y <= pl and b.y <= pl: cyl(s, a, b, f[what], None, m, HULL, GREY, False)
            elif b.y < pl: cyl(s, a+(b-a)*((pl-a.y)/(b.y-a.y)), b, f[what], None, m, HULL, GREY, False)
        def ball(c): e = f['ball']; turned(s, (c.x, 0, c.z), [(c.y+e*math.cos(q), max(.01, e*math.sin(q))) for q in [math.pi*j/6 for j in range(7)]], 10, HULL, GREY)
        for l in range(4):
            for i in range(k):
                bar(at(l, i), at(l+1, i), 'col'); bar(at(l+1, i), at(l+1, i+1), 'ring')
                if not LOD: bar(*((at(l, i), at(l+1, i+1)) if (l+i) % 2 == 0 else (at(l, i+1), at(l+1, i))), 'dia')
                if l+1 >= 3: bar(V((x, lv[l+1], z)), at(l+1, i), 'spoke')
                if not LOD and lv[l+1] < pl: ball(at(l+1, i))
        bar(V((x, lv[3], z)), V((x, lv[4], z)), 'spoke')
        if not LOD: [ball(V((x, y, z))) for y in lv[3:] if y < pl]
        for u, v in E:
            p = (u, 0, v); w = 24 >> LOD; bell_ = [(-.67, .15), (-.97, .34), (-1.52, .55), (-2.32, .76), (END-SW, RE)]
            turned(s, p, [(SW+y, q) for y, q in [(0.68, .20), (-.12, .24), (-.47, .23), *bell_]], w, flight.METAL, flight.NICKEL); turned(s, p, [(SW+y, q-.02) for y, q in bell_], w, flight.METAL, GUN, False)
            if LOD == 0:
                for y in (-1.22, -1.72, -2.22, -2.72): q = lerp(.34, .55, (-.97-y)/.55) if y > -1.52 else lerp(.55, .76, (-1.52-y)/.8) if y > -2.32 else lerp(.76, RE, (-2.32-y)/.9); cyl(s, (u, SW+y+.03, v), (u, SW+y-.03, v), q+.035, None, 24, flight.METAL, GUN)
                for dx, q, ya, yb in ((.64, .21, -.17, -1.27), (-.60, .19, -.27, -1.22)):              # pumps, their inlets, and the pipes to the chamber
                    cyl(s, (u+dx, SW+ya, v), (u+dx, SW+yb, v), q, None, 14, flight.METAL, flight.NICKEL); cyl(s, (u+dx, pl, v), (u+dx, SW+ya, v), .09, None, 8, flight.METAL, flight.WHITE_PAINT, False); cyl(s, (u+dx, SW+yb+.15, v), (u, SW+yb+.35, v), .07, None, 8, flight.METAL, flight.NICKEL, False)
                cyl(s, (u, SW-.12, v+.52), (u, SW-.72, v+.52), .16, None, 12, flight.METAL, GUN); [cyl(s, (u+e*.33, SW+.48, v-.33), (u+e*.17, SW-.52, v-.17), .05, None, 8, flight.METAL, flight.WHITE_PAINT) for e in (-1, 1)]
    # light: the chamber seen through the nozzle, gas that fills the bell, light on the liner, thin jets
    b = .008; T = lambda i, j: lambda a, c: (j/2+(.5+.5*a)*.5*(1-2*b)+b/2, .5*(1-i)+(.5-.5*c)*.5*(1-2*b)+b/2)
    for u, v in E: disc(g, (u, 0, v), END+.12, RE-.05, 24 >> LOD if LOD < 2 else 6, CORE, OFF)
    w = 32 if LOD == 0 else 16; q = GAS[kind]*r; disc(g, o, END+DEEP_, q, n, GLOW, OFF, T(0, 0 if big else 1))
    w = n; L = [(y, q-.06) for y, q in liner]            # the same corners as the liner, so that the two never cross
    for (ya, ra), (yb, rb) in zip(L, L[1:]):
        for i in range(w):
            c, d = (V((math.sin(2*math.pi*k/w), 0, math.cos(2*math.pi*k/w))) for k in (i, i+1)); f = [V((x, y, z))+e*a for e, y, a in ((c, ya, ra), (d, ya, ra), (d, yb, rb), (c, yb, rb))]; k = len(g.f); g.face(f, GLOW, OFF)
            h = lambda y: 1-(liner[0][0]-y)/(liner[0][0]-liner[3][0]); c_ = .625 if big else .875; g.uvs[k] = [(c_+e, .01+.48*h(y)) for e, y in ((-.03, ya), (.03, ya), (.03, yb), (-.03, yb))]      # some width in the picture: triangles without any have no tangent and are dropped
    if big:                                             # light on the leaves of the iris: nothing at their inner edge, so that the engines stay clear
        for (ya, qa, ka), (yb, qb, kb) in (((-496.2, .60, 1.), (-496.3, .72, .78)), ((-496.3, .72, .78), (-496.4, .89, 1.))):
            for i in range(n):
                c, d = (V((math.sin(2*math.pi*k/n), 0, math.cos(2*math.pi*k/n))) for k in (i, i+1)); k = len(g.f); t = T(0, 0)
                g.face([V((x, y, z))+e*a*r for e, y, a in ((c, ya, qa), (d, ya, qa), (d, yb, qb), (c, yb, qb))], GLOW, OFF); g.uvs[k] = [t(e.x*h, e.z*h) for e, h in ((c, ka), (d, ka), (d, kb), (c, kb))]
    if LOD < 2:
        for u, v in E:                                  # three cones in one another: soft at the edge from every side
            for q, X in ((.45, .10), (.95, .30), (1.55, .52)):
                m = 12 >> LOD; Y = [END+.05-JET*k for k in ((0, .12, .35, 1) if LOD == 0 else (0, 1))]; c = [[V((u+math.sin(2*math.pi*i/m)*q*k, y, v+math.cos(2*math.pi*i/m)*q*k)) for i in range(m+1)] for y in Y for k in [1+1.2*(END-y)/JET]]
                for j in range(len(Y)-1):
                    for i in range(m): k = len(g.f); g.face([c[j+1][i], c[j+1][i+1], c[j][i+1], c[j][i]], GLOW, OFF, True); g.uvs[k] = [T(1, 0)(X+e, 2*(END+.05-y)/JET-1) for e, y in ((-.04, Y[j+1]), (.04, Y[j+1]), (.04, Y[j]), (-.04, Y[j]))]
