"""Condenser water: from every chiller to its exchanger outside, chilled water from the flanges to the mains, and one pair of mains for the machines in the cold bays (sheet M-254). Flanges: 3D CAD set, chillers_connections.csv and helium_connections.csv.
Forward the pipes go down into the closed space under deck 24 and aft through the shoulder of the hull. Aft they go up through the plant rooms and the roof. The cold bays have their own pair on each side, through the roof of the pylon root.   run: python mech_cond.py out.pdf"""
import math, functools, json, os, numpy as np, mech_model as MM, mech_plant as MP, mech_big as BG, mech_lines as LI, mech_prop as PP; from sheet import *; from mech_model import N, size_pipe; from mech_plant import KW_CW; from mech_draw import *; from shapely.geometry import Point, LineString, Polygon, box
import mech_model as MM
OD = lambda n: next(p[2] for p in MM.PIPES if p[0] == n)/1000
LAG = .05                                              # m, twice the insulation: inside against sweat on chilled water, outside against the cold of space
FL = {'CH-24-1': ((65.230, 181.32), (64.870, 181.32), (66.100, 181.32), (65.720, 181.32)), 'CH-24-2': ((-43.67, 182.22), (-43.67, 182.58), (-43.67, 181.35), (-43.67, 181.73)), 'CH-24-3': ((41.78, 162.02), (41.42, 162.02), (42.65, 162.02), (42.27, 162.02)),
      'CH-24-4': ((-56.32, 181.32), (-56.68, 181.32), (-55.45, 181.32), (-55.83, 181.32)), 'CH-24-5': ((54.43, 182.22), (54.43, 182.58), (54.43, 181.35), (54.43, 181.73)), 'CH-24-6': ((-32.87, 162.02), (-33.23, 162.02), (-32.00, 162.02), (-32.38, 162.02)),
      'CH-03-1': ((-9.383, -305.275), (-9.063, -305.286), (-10.172, -305.249), (-9.833, -305.260)), 'CH-04-2': ((10.93, -291.77), (10.93, -292.09), (10.93, -290.98), (10.93, -291.32)), 'CH-05-3': ((11.202, -291.126), (10.882, -291.138), (11.992, -291.096), (11.652, -291.109)), 'CH-06-4': ((-12.879, -305.526), (-12.559, -305.539), (-13.668, -305.495), (-13.328, -305.508))}      # chilled water in 12 degC, out 6; condenser water in 38, out 45: x, y; all point up
ZF = dict(chw=1.164-.08*0, cw=1.204)                   # m over the floor
HE = {'HHC-29-S1': ((78.7, -366.2), (78.7, -364.9), -21.), 'HHC-29-S2': ((78.7, -375.2), (78.7, -373.9), -21.), 'HHC-29-P1': ((-78.7, -363.), (-78.7, -364.3), -21.), 'HHC-29-P2': ((-78.7, -372.), (-78.7, -373.3), -21.), 'OHC-29-U': ((40.9, -375.015), (40.9, -375.75), -21.8), 'OHC-29-L': ((40.9, -371.615), (40.9, -372.35), -21.8)}      # cooling water in 38, out 45, z
IN, OUT = 'condenser water return', 'condenser water flow'      # flow: warm, to the exchangers
# ---------------------------------------------------------------- collisions
@functools.lru_cache(None)
def segs():
    A, B, W, I = [], [], [], []
    for S_ in 'MPFETS':
        f = f'{HERE}/routes/{S_}.json'
        for q in json.load(open(f)) if os.path.exists(f) else []:
            if S_ == 'M' and q['tag'][:3] in ('CWF', 'CWA', 'CWH', 'CHB'): continue
            d = q.get('d'); w, h = (d, d) if d else (q.get('w') or .05, q.get('h') or .05)
            for a, b in zip(q['pts'], q['pts'][1:]): A.append(a); B.append(b); W.append((w, h)); I.append((S_, q['sys'], q['tag']))
    return np.array(A, float), np.array(B, float), np.array(W), I
def clash(P, d, skip=(), tol=.005):
    """[(mm of overlap, set, system, tag, place)] of a pipe with the runs of all sets"""
    A, B, W, I = segs(); R_ = W.max(1)/2; o = []; L, H = np.minimum(A, B)-R_[:, None], np.maximum(A, B)+R_[:, None]
    for p, r in zip(P, P[1:]):
        p, r = np.array(p, float), np.array(r, float)
        if np.linalg.norm(r-p) < 1e-6: continue
        for i in np.nonzero(((L < np.maximum(p, r)+d/2) & (H > np.minimum(p, r)-d/2)).all(1))[0]:
            S_, y, t = I[i]
            if y in skip or t in skip: continue
            w, h = W[i]
            if w == h: g = LI.seg(p, r, A[i], B[i])-d/2-w/2
            else:      # flat duct, tray or beam: box round its line, sampled along the pipe
                a, b = A[i], B[i]; e = b-a; n = np.linalg.norm(e); e = e/max(n, 1e-9); up = np.array((0, 0, 1.)) if abs(e[2]) < .9 else np.array((0, 1., 0)); s = np.cross(e, up); s /= np.linalg.norm(s); u = np.cross(s, e); k = max(2, int(np.linalg.norm(r-p)/.04)); X = p+(r-p)*np.linspace(0, 1, k)[:, None]-a
                q = np.stack((np.maximum(np.maximum(-X@e, X@e-n), 0), np.maximum(abs(X@s)-w/2, 0), np.maximum(abs(X@u)-h/2, 0))); g = float(np.sqrt((q**2).sum(0)).min())-d/2
            if g < -tol: o.append((round(-g*1000), S_, y, t, [round(float(v), 2) for v in (*A[i], *B[i])]))
    return o
# ---------------------------------------------------------------- outside: height of the hull under a pipe
@functools.lru_cache(None)
def hull():
    """plates of the ship as they are seen: they stand up to 0.6 m proud of the coarse model used for collisions"""
    import trimesh; m = trimesh.load(f'{BG.SHIP}/perihelion_lod0.glb', force='mesh'); v = m.vertices; return np.c_[v[:, 0], -v[:, 2], v[:, 1]][m.faces]
@functools.lru_cache(None)
def _cells():
    """triangles in strips of 4 m along the ship"""
    t = hull(); a, b = t[:, :, 1].min(1), t[:, :, 1].max(1); return {k: t[(a < 4*k+6) & (b > 4*k-2)] for k in range(-130, 130)}
@functools.lru_cache(None)
def top(x, y, r=.7):
    """highest point of the ship model within r of (x, y), pads and frames of the hull included"""
    t = _cells()[int(math.floor(y/4))]; q = t[(t[:, :, 0].min(1) < x+r) & (t[:, :, 0].max(1) > x-r) & (t[:, :, 1].min(1) < y+r) & (t[:, :, 1].max(1) > y-r)]; z = -99.
    for a, b, c in q:
        P = Polygon([p[:2] for p in (a, b, c)])
        if P.area < 1e-6:
            z = max(z, *(p[2] for p in (a, b, c) if abs(p[0]-x) < r and abs(p[1]-y) < r), -99.); continue
        i = P.intersection(box(x-r, y-r, x+r, y+r))
        if i.is_empty: continue
        n = np.cross(b-a, c-a)
        if abs(n[2]) < 1e-9: continue
        z = max(z, *(a[2]-(n[0]*(u-a[0])+n[1]*(v-a[1]))/n[2] for g in getattr(i, 'geoms', [i]) for u, v in (g.exterior.coords if g.geom_type == 'Polygon' else g.coords)))
    return float(z)
def plates(x, y):
    """all heights of the ship model at the point (x, y), low to high"""
    t = _cells()[int(math.floor(y/4))]; t = t[(t[:, :, 0].min(1) <= x) & (t[:, :, 0].max(1) >= x) & (t[:, :, 1].min(1) <= y) & (t[:, :, 1].max(1) >= y)]; o = []
    for a, b, c in t:
        d = (b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d) < 1e-9: continue
        u = ((x-a[0])*(c[1]-a[1])-(c[0]-a[0])*(y-a[1]))/d; v = ((b[0]-a[0])*(y-a[1])-(x-a[0])*(b[1]-a[1]))/d; u >= 0 and v >= 0 and u+v <= 1 and o.append(float(a[2]+u*(b[2]-a[2])+v*(c[2]-a[2])))
    return sorted(o)
def over(W, gap=.55, step=4.):
    """a pipe laid over the hull along the points W (x, y): straight pieces that keep `gap` between its axis and the hull; few bends"""
    P = []
    for a, b in zip(W, W[1:]):
        n = max(1, round(math.dist(a, b)/step))
        for i in range(n+(b == W[-1])): x, y = (a[k]+(b[k]-a[k])*i/n for k in (0, 1)); P.append((x, y, top(round(x, 2), round(y, 2))+gap))
    s = [0.]; [s.append(s[-1]+math.dist(p[:2], q[:2])) for p, q in zip(P, P[1:])]; keep = {i for i, p in enumerate(P) if any(math.dist(p[:2], w) < .01 for w in W)}; o = []; i = 0      # then drop points that lie under the line of their neighbours
    while i < len(P)-1:
        o.append(P[i]); j = i+1
        for k in range(i+1, len(P)):
            if any(m in keep for m in range(i+1, k)): break
            if all(P[m][2] <= P[i][2]+(P[k][2]-P[i][2])*(s[m]-s[i])/(s[k]-s[i])+.12 and P[m][2] >= P[i][2]+(P[k][2]-P[i][2])*(s[m]-s[i])/(s[k]-s[i])-.6 for m in range(i+1, k)): j = k
        i = j
    o.append(P[-1]); return [(round(x, 2), round(y, 2), round(z, 2)) for x, y, z in o]
# ---------------------------------------------------------------- pipes
DF, DA, DH = OD('DN250'), OD('DN200')+LAG, OD('DN250')+LAG      # forward, bare inside the ship; aft chillers; pair of the cold bays
DOWN = {'CH-24-1': ((63.0, 181.99), (63.45, 181.62), 'y'), 'CH-24-4': ((-58.6, 181.99), (-58.15, 181.62), 'y'), 'CH-24-3': ((39.5, 162.77), (39.95, 162.33), 'y'), 'CH-24-6': ((-35.1, 162.77), (-34.65, 162.33), 'y'), 'CH-24-5': ((53.53, 183.45), (53.98, 183.45), 'x'), 'CH-24-2': ((-44.57, 183.45), (-44.12, 183.45), 'x')}      # through the floor of the room: cold pipe, warm pipe; first bend along x or y
Z_CW, Z_VOID, Y_FHX, Y_NOZ = -1.5, -5.4, 144.6, 146.4      # height of the pipes over the chiller; axis in the closed space under deck 24; middle of the exchangers outside, their nozzles
HXS = (2., 2.2, 3.)                                    # m of an exchanger with its frame: assumed
UP = {'CH-03-1': None, 'CH-06-4': ((-6.17, -306.), (-6.97, -306.)), 'CH-04-2': ((10.03, -306.), (10.48, -306.)), 'CH-05-3': ((8.65, -306.), (9.1, -306.))}      # through the plant rooms above, between the deck beams
Z_ROOF, Z_AHX, Y_AHX = 84.95, 36., -186.4
AHX = {'CH-03-1': -11.9, 'CH-06-4': -8.6, 'CH-04-2': 11.9, 'CH-05-3': 8.6}      # x of the exchangers on the front of the jump hall, over the spine
HMX = N(z=(-16.2, -15.5), y=(-367.1, -366.5), up=76.4, hx=30.4, over=((76.4, -355.), (76.4, -300.), (71., -262.), (57., -232.), (40., -206.), (30.4, -192.)))      # pair of the cold bays: height and y of the headers, cold and warm; x of the riser; way over the hull
def chillers():
    o = []
    for t, F in FL.items():
        dk = {'03': 80., '04': 76., '05': 72., '06': 68.}.get(t[3:5], -4.); zf = dk+(1.204 if dk < 0 else 1.124)      # flanges of the aft chillers 80 mm lower, cad/equipment/loops.py
        for i, nm in enumerate((IN, OUT)):
            f = F[2+i]
            if dk < 0:
                *s, ax = DOWN[t]; s = s[i]; m = (f[0], s[1]) if ax == 'y' else (s[0], f[1]); o.append((f'CWF-{t[3:]}', nm, [(*f, zf), (*f, Z_CW), (*m, Z_CW), (*s, Z_CW), (*s, Z_VOID), (s[0], Y_NOZ, Z_VOID)], DF))
            else:
                k = UP[t]; x, y = k[i] if k else f; z = dk+2.3+(.35*i if k and t != 'CH-04-2' else 0); P = [(*f, zf)]
                if k: P += [(*f, z), (x, f[1], z) if t == 'CH-04-2' else (f[0], y, z), (x, y, z)]
                xh = AHX[t]+(-.22, .22)[i]*(-1 if t == 'CH-06-4' else 1); P += [(x, y, Z_ROOF)]; P += over([(x, y), (x, -262.), (xh, -240.), (xh, -191.2)], .75)[1:]; e = P[-1]; P += [(xh, -188.3, e[2]), (xh, -188.3, Z_AHX+HXS[2]/2+.1)]; o.append((f'CWA-{t[3:]}', nm, P, DA))
    return o
FABX = ((-39.4, 163.9), (-39.85, 163.9))                # pair of the fabrication hall, to its pumps FWP in 24EN138
def fab(): return [('CWF-FAB', nm, [(x, y, -2.8), (x, y, Z_VOID), (x, Y_NOZ, Z_VOID)], OD('DN200')) for nm, (x, y) in zip((IN, OUT), FABX)]
SKW = {'A1': (39.3, 38.9), 'A2': (43.6, 43.2)}         # x of the water pipes on the oil coolers, cold and warm: assumed
def bays():
    """the pair of each cold bay with its branches"""
    o = []; h = HMX
    for s, nm in ((1, 'S'), (-1, 'P')):
        X = lambda P: [(s*x, y, z) for x, y, z in P]; add = lambda i, P, d: o.append((f'CWH-{nm}', (IN, OUT)[i], X(P), d)); x0 = 38.9
        for i in (0, 1):
            y, z = h.y[i], h.z[i]; W = over([(a-(.55 if i == 0 else 0), b) for a, b in h.over], .6); hz = next(c for a, b, c in W if b > -354); W = [(a, b, hz if b < -354 else c) for a, b, c in W];      # the hull has a step of 1.7 m at y -354: over it from the riser on
            add(i, [(x0, y, z), (77.6-.5*i, y, z)], DH); add(i, [(h.up, y, z), (h.up, y, W[0][2]+.4*(1-i)), *W, (h.hx-(.55 if i == 0 else 0), -188.3, W[-1][2]), (h.hx-(.55 if i == 0 else 0), -188.3, Z_AHX+1.6)], DH)
            d8, d10 = OD('DN80')+.04, OD('DN100')+.04; xt = (77.6, 77.1)[i]; H_ = [(abs(v[i][0]), v[i][1], v[2]) for k, v in HE.items() if k[:3] == 'HHC' and (v[0][0] > 0) == (s > 0)]; ys = sorted([y, *(q[1] for q in H_)]); add(i, [(xt, ys[-1], z), (xt, ys[0], z)], d10)
            for q in H_: add(i, [(xt, q[1], z), (78.3, q[1], z), (78.3, q[1], -20.82), (q[0], q[1], -20.82), q], d8)      # under the helium pipe beside the flange
            if s > 0:
                xt = (40.0, 40.45)[i]; H_ = [(v[i][0], v[i][1], v[2]) for k, v in HE.items() if k[:3] == 'OHC']; add(i, [(xt, y, z), (xt, min(q[1] for q in H_), z)], OD('DN65')+.04); [add(i, [(xt, q[1], z), (q[0], q[1], z), q], OD('DN65')+.04) for q in H_]
            for c, xs in SKW.items(): add(i, [(xs[i], y, z), (xs[i], -364.3, z), (xs[i], -364.3, -21.7)], d10)
            xn = (45.3, 45.75)[i]; yn = -380.6+.3*(z == max(h.z)); add(i, [(xn, y, z), (xn, yn, z), (38.4+.4*i, yn, z), (38.4+.4*i, yn, -21.9)], d8); add(i, [(40.5+.4*i, yn, z), (40.5+.4*i, yn, -21.9)], d8)      # the two chillers of the nacelle at the aft wall
            xb = (60.6, 61.6)[i]; add(i, [(xb, y, z), (xb, -369.2, z), (xb, -369.2, -21.3)], DH)
    return o
MAIN = {'CH-24-1': ('x', 67.11, 67.78, (184.4, 1.15, 0), (184.85, 1.15, .38)), 'CH-24-4': ('x', -69.09, -68.41, (184.8, 2.9, 0), (192.6, 1.95, .8)), 'CH-24-5': ('y', 200.4, 201.07, (46.2, 1.15, 0), (46.6, 1.15, 0)), 'CH-24-2': ('y', 200.4, 201.07, (-51.5, 1.15, 0), (-50.72, 1.15, 0)), 'CH-24-3': ('x', 29.01, 30.12, (165.6, 2.5, 0), (166.8, 1.55, .6)), 'CH-24-6': ('x', -30.99, -30.31, (165.6, 1.15, 0), (165.2, 1.15, .16)), 'CH-03-1': ('x', -13.42, -12.72, (-311., 2.5, 0), (-309., 1.95, 0)),
        'CH-04-2': ('x', 12.09, 12.76, (-295.5, 1.15, 0), (-296.5, 1.15, .24)), 'CH-05-3': ('x', 13.19, 13.86, (-298.7, 1.15, 0), (-295.5, 1.15, .44)), 'CH-06-4': ('x', -16.85, -16.16, (-310.6, 2.5, 0), (-309., 2., 0))}      # mains of the deck, return and flow: which way the branch crosses to them, their x or y, place along the main
ZM = (3.24, 2.92); ZX = 3.80                           # m over the floor: mains, return and flow; branch where it crosses the corridor, over ducts and trays, between two deck beams
def branch(t, i, at=None, v=None, dl=None):
    """flange, up, along the room, up between two beams at v in front of the wall, over all lanes of the corridor, down beside the duct (dl before the main), main"""
    F = FL[t]; dk = {'03': 80., '04': 76., '05': 72., '06': 68.}.get(t[3:5], -4.); d = OD('DN200' if dk < 0 else 'DN150')+(.05 if (t, i) != ('CH-24-3', 1) else .02); ax, a, b, A_, B_ = MAIN[t]; m = (a, b)[i]; k = (A_, B_)[i]; u = at if at is not None else k[0]; v = v if v is not None else k[1]; dl = dl if dl is not None else k[2]; f = F[i]; z, zx = dk+ZM[i], dk+ZX
    q = (lambda a: (a, u)) if ax == 'x' else (lambda a: (u, a)); e = f[0] if ax == 'x' else f[1]; g = 1 if e > m else -1; v = m+g*v if v else e; return [(*f, dk+1.164), (*f, z), (*(q(e) if ax == 'x' else (u, e)), z), (*q(v), z), (*q(v), zx), (*q(m+g*dl), zx), (*q(m+g*dl), z), (*q(m), z)], d
def branches():
    """chilled water from the flanges to the mains of the deck"""
    return [(f'CHB-{t[3:]}', nm, *branch(t, i)) for t in FL for i, nm in enumerate(('chilled water return', 'chilled water flow'))]
@functools.lru_cache(None)
def pipes(): return [(t, nm, [tuple(round(float(v), 3) for v in p) for i, p in enumerate(P) if i == 0 or math.dist(p, P[i-1]) > .02], d) for t, nm, P, d in chillers()+fab()+bays()+branches()]
def runs(run): return [run(nm, t, P, dia=round(d, 3)) for t, nm, P, d in pipes()]
def self_hits():
    W = pipes(); bad = []
    for i, (t, nm, P, d) in enumerate(W):
        for u, n2, Q, e in W[:i]:
            if t == u and nm == n2: continue
            for a, b in zip(P, P[1:]):
                for p, q in zip(Q, Q[1:]):
                    g = LI.seg(*map(np.array, (a, b, p, q)))-(d+e)/2
                    if g < .02: bad.append((round(g, 2), t, nm, u, n2, a, b, p, q))
    return bad
FHX = {f'IFHX-F-{i}': x for i, x in ((1, 63.22), (2, -44.35), (3, 39.72), (4, -58.38), (5, 53.75), (6, -35.1), (7, -39.75), (8, -48.6))}      # x of the exchangers forward; 7 and 8 fabrication hall, one standby
AFX = {**{f'IFHX-A-{t[-1]}': x for t, x in AHX.items()}, 'IFHX-A-5': 30.1, 'IFHX-A-6': -30.1}
def solids(): x_, y_, z_ = (v/2 for v in HXS); return [(k, (x-x_/(1 if abs(x) > 14 or y > 0 else 1.33), y-y_, z-z_, x+x_/(1 if abs(x) > 14 or y > 0 else 1.33), y+y_, z+z_)) for H, y, z in ((FHX, Y_FHX, Z_VOID), (AFX, Y_AHX, Z_AHX)) for k, x in H.items()]
def length(P): return sum(math.dist(a, b) for a, b in zip(P, P[1:]))
@functools.lru_cache(None)
def size():
    """lengths, losses and heat of the circuits"""
    import mech_sodium as SO; D = MP.design(); f, a = D.plant['fwd'], D.plant['aft']; q = PP.size(); g = SO.size(); L = {}
    for t, nm, P, d in pipes(): L.setdefault((t, nm), []).append(length(P))
    L = {k: (sum(v) if k[0][:3] != 'CWH' else v[0]+v[1]) for k, v in L.items()}; o = N(L=L, f=f, a=a); kpa = lambda l, pa, extra: 5*math.ceil((l*1.4*pa*1.15/1000+extra)*1.1/5)
    o.cw = {t: (L[('CWF-' if f'CWF-{t[3:]}' in {k[0] for k in L} else 'CWA-')+t[3:], IN], (f if '-24-' in t else a)) for t in FL}; ex = 45.+50.+30.; o.dp = {t: kpa(2*l, p.cw_sz[2], ex) for t, (l, p) in o.cw.items()}
    r = {m.tag: m for m in q.M}; oil = g.cw/3; nac = D.nac.rej/2; o.side = {'S': [('Helium machine for the hydrogen tanks, HHC-29-S1 or S2', r['S'].rej, r['S'].cw), ('Helium machines of the oxygen rooms, OHC-29-U, -L', r['U'].rej+r['L'].rej, r['U'].cw+r['L'].cw), ('Oil coolers of the generators, both sets of the side run', 2*oil, 2*g.o.wq), ('Chiller of the nacelle drive hall', D.nac.rej, D.nac.cw)],
        'P': [('Helium machine for the hydrogen tanks, HHC-29-P1 or P2', r['P'].rej, r['P'].cw), ('Oil coolers of the generators, both sets of the side run', 2*oil, 2*g.o.wq), ('Chiller of the nacelle drive hall', D.nac.rej, D.nac.cw)]}
    o.kw = {k: sum(v[1] for v in R) for k, R in o.side.items()}; o.lps = {k: v/KW_CW for k, v in o.kw.items()}; o.all = q.rej+g.cw+D.nac.rej; o.bh = D.fin.q; o.hx = 100*math.ceil(max(o.kw.values())*1.05/100); o.sz = size_pipe(max(o.bh, *o.lps.values())); o.Lh = L['CWH-S', IN]; pa = MM.pipe_dp(max(o.lps.values()), 260.4)[1]; o.v = MM.pipe_dp(max(o.lps.values()), 260.4)[0]; o.dph = kpa(2*o.Lh, pa, ex+20); o.dpb = kpa(2*(o.Lh+20), MM.pipe_dp(o.bh, 260.4)[1], 50+30+50); o.pk = max(o.lps.values())*o.dph/1000/MP.PUMP_EFF; o.pb = o.bh*o.dpb/1000/MP.PUMP_EFF; o.vol = sum(2*length(P)*math.pi/4*di**2 for P, di in ((next(P for t, nm, P, d in pipes() if t == 'CWH-S' and abs(d-DH) < .001 and len(P) > 9), .2604),)); o.old = (f.cw_L, f.cw_dp, a.cw_L, a.cw_dp, D.fin.L, D.fin.dp); return o
@functools.lru_cache(None)
def sodium_gap():
    """least distance between the skins of a water pipe of this sheet and a sodium pipe: (m, water, sodium)"""
    b = (99.,)
    for t, nm, P, d in pipes():
        for u, n2, Q, e in LI.pipes():
            if n2[:6] != 'sodium': continue
            for p, q in zip(P, P[1:]):
                for r, w in zip(Q, Q[1:]):
                    g = LI.seg(*map(lambda v: np.array(v, float), (p, q, r, w)))-(d+e)/2
                    if g < b[0]: b = (g, t, u)
    return b
def outside(t, P):
    """first point of an outside way: from here the pipe lies over the hull"""
    return next((i for i, p in enumerate(P) if t[:3] == 'CWA' and p[2] >= Z_ROOF-.01 or t[:3] == 'CWH' and p[2] > 40), 99)
@functools.lru_cache(None)
def hits():
    bad = []
    for t, nm, P, d in pipes():
        k = outside(t, P)
        for part, skip in ((P[:k+1], ()), (P[k:], ('Hull frame',))):      # the runs of the hull frames stand upright deck by deck, where the hull leans they stick out of it. Outside only the hull itself counts
            for h in clash(part, d) if len(part) > 1 else []:
                if h[2] == nm or skip and h[2].startswith(skip): continue
                bad.append((t, nm, *h))
        if t[:3] == 'CWH': bad += [(t, nm, h, 'model', [round(v, 1) for v in (*a, *b)]) for a, b in zip(P, P[1:]) if max(a[2], b[2]) < 24 for h in (BG.hits('heat_s' if P[0][0] > 0 else 'heat_p', a, b, d, d),) if h]
    return bad
@functools.lru_cache(None)
def checks():
    o = size(); g = sodium_gap(); h = hits(); s = self_hits(); low = min(min(p[2]-top(round(p[0], 2), round(p[1], 2), .35) for p in P[outside(t, P)+1:-2])-d/2 for t, nm, P, d in pipes() if t[:3] in ('CWA', 'CWH') and outside(t, P) < 90)
    return [('Condenser water and branches of the chillers clear the runs of all sets and the halls', not h, f'{len(pipes())} pieces '+'; '.join(map(str, h[:4]))), ('The same against each other', not s, 'at least 20 mm' if not s else str(s[:3])), ('Pipes over the hull stay clear of it', low > .1, f'at least {low:.2f} m'), ('Pumps CWP: the head of the pump list is enough for the real way', o.dp['CH-24-1'] <= o.f.cw_dp and max(v for k, v in o.dp.items() if '-24-' not in k) <= o.a.cw_dp, f"forward {max(v for k, v in o.dp.items() if '-24-' in k)} of {o.f.cw_dp}, aft {max(v for k, v in o.dp.items() if '-24-' not in k)} of {o.a.cw_dp} kPa"),
        ('Pair of a cold bay carries its machines', max(o.lps.values()) <= o.bh, f"{o.lps['S']:.0f} and {o.lps['P']:.0f} L/s, {o.sz[0]} is good for {o.bh:.0f}"), ('Condenser water stays away from sodium', g[0] > 3., f'{g[0]:.1f} m, {g[1]} to {g[2]}')]
WARM, COLD_, CHF, CHR = '#b3261e', '#1f5f99', '#0f766e', '#5b8def'
COLR = {OUT: WARM, IN: COLD_, 'chilled water flow': CHF, 'chilled water return': CHR}
def sheet(no, pdf):
    o = size(); D = MP.design(); s = Sheet(no, 'Condenser water, chilled water at the chillers', 'As shown', 'From every chiller and helium machine to the exchangers outside', where=[(-4., box(-70, 143, 70, 200)), (80., box(-16, -314, 16, -290)), (-24., box(37, -384, 83, -354)), (-24., box(-83, -384, -37, -354))]); W = pipes(); X = lambda x, y: t2((x, y))
    def lay(a, k, f, sel, lw=.4, z=6):
        for t, nm, P, d in W:
            if sel(t):
                for p, q in zip(P, P[1:]):
                    if f(p, q) and math.dist([p[i] for i in k], [q[i] for i in k]) > .02: m = lambda v: t2(v[:2]) if k == (1, 0) else tuple(v[i] for i in k); g = LineString([m(p), m(q)]); draw(a, g.buffer(max(d/2, .3*a.mm), join_style=2), COLR[nm], COLR[nm], .1, z)
    # 1 forward plan
    s.t(24, 558, '1  Forward, deck 24 and the closed space under it, 1:400', 10, w='bold'); a = s.view(24, 184, 158, 366, 141.5, -73.2, 400, z=-4.); draw(a, T2(box(-73, 149.4, 73, 204.7)), '#f4f5f7', SOFT, .3, 1)
    for r in DK[-4].rooms:
        if r.fp.intersects(box(-73, 150, 73, 204)): q = r.id in o.f.rooms; draw(a, T2(r.fp.intersection(box(-73, 150, 73, 204.7))), '#fdf0d8' if q else 'w', INK if q else SOFT, .3 if q else .15, 2)
    for t, F in FL.items():
        if '-24-' in t: x, y = F[0]; m = D.byid[o.f.rooms[int(t[-1])-1]]; label(a, *X(m.c.x, m.fp.bounds[3]-3.4), t, 2.1)
    lay(a, (1, 0), lambda p, q: True, lambda t: t[:3] in ('CWF',) or t[:6] == 'CHB-24')
    for k, x in FHX.items(): draw(a, T2(box(x-1, Y_FHX-1.1, x+1, Y_FHX+1.1)), '#dfeee9', INK, .4, 7); label(a, *X(x+(-1.9 if k[-1] == '8' else 1.9), Y_FHX), k[5:], 1.8)
    leader(a, X(FHX['IFHX-F-1'], Y_FHX), X(69, 145.2), 'exchangers IFHX,\noutside', 1.9, INK, 'left'); leader(a, X(-39.6, 156), X(-26, 152.5), 'fabrication hall,\nto FWP', 1.9, INK, 'left'); label(a, *X(0, 175), 'hull ends at y 150,\nspine goes on aft', 2., SOFT); s.bar(24, 174, 400); s.bow(110, 175)
    # 2 forward section
    s.t(200, 558, '2  Forward, section at chiller CH-24-1, 1:250', 10, w='bold'); a = s.view(200, 488, 184, 60, 141.5, -9.3, 250, kind='section'); draw(a, box(149.6, -8, 187.5, 3.4), '#f4f5f7', SOFT, .3, 1); draw(a, box(149.6, -4.4, 187.5, -4), '#c9d0d6', INK, .3, 3); draw(a, box(149.6, -.35, 187.5, 0), '#c9d0d6', INK, .3, 3); draw(a, box(176, -9.3, 187.5, -8), '#eef1f4', SOFT, .3, 2); draw(a, box(156, -9.3, 172, -8), '#eef1f4', SOFT, .3, 2); line(a, [(180.75, -4), (180.75, -.35)], INK, .8, 4); draw(a, box(181.4, -4, 185.6, -1.9), '#fdf0d8', INK, .4, 3); label(a, 183.6, -3, 'CH-24-1', 2.)
    lay(a, (1, 2), lambda p, q: True, lambda t: t in ('CWF-24-1', 'CHB-24-1')); draw(a, box(Y_FHX-1.1, Z_VOID-1.5, Y_FHX+1.1, Z_VOID+1.5), '#dfeee9', INK, .5, 7); label(a, Y_FHX, Z_VOID, 'IFHX\nF-1', 2.); label(a, 165, -2.2, 'deck 24', 2.2); label(a, 163, -6.8, 'closed space: welded, no valve', 2.2, INK); label(a, 164, -8.75, 'fore stores', 1.9, SOFT); label(a, 181.5, -8.75, 'vehicle hold', 1.9, SOFT); leader(a, (149.6, -5.4), (146.2, -1.2), 'hull, sleeve', 1.9); s.bar(200, 478, 250)
    # 3 aft from starboard
    s.t(200, 464, '3  Aft from starboard, 1:750. Behind it port the same', 10, w='bold'); a = s.view(200, 292, 292, 164, -388., -30., 750, kind='section')
    ys = np.arange(-388, -169, 2.); pr = [(y, max(top(round(x, 2), round(float(y), 2), .3) for x in (9., 30.))) for y in ys]; pr2 = [(y, top(76.4 if y < -262 else 60., round(float(y), 2), .3)) for y in ys if y < -226]
    draw(a, Polygon([(ys[0], -30), *[(y, max(z, -30)) for y, z in pr], (ys[-1], -30)]), '#f4f5f7', SOFT, .4, 1); line(a, [(y, z) for y, z in pr2 if z > -30], SOFT, .5, 2, '--'); draw(a, box(-384, -24, -354.4, 24), '#eaf0f3', INK, .3, 2); label(a, -369, 12, 'cold bay', 2.); draw(a, box(-433, 84.3, -278.5, 93.3), '#dfe4e8', SOFT, .3, 1.5); label(a, -340, 88.8, 'pump housing, sodium inside', 1.9)
    for z in (68, 72, 76, 80, 84): line(a, [(-320, z), (-262, z)], SOFT, .2, 2)
    lay(a, (1, 2), lambda p, q: True, lambda t: t[:3] == 'CWA'); lay(a, (1, 2), lambda p, q: min(p[0], q[0]) > 0, lambda t: t == 'CWH-S'); [draw(a, box(Y_AHX-1.1, Z_AHX-1.5, Y_AHX+1.1, Z_AHX+1.5), '#dfeee9', INK, .5, 7)]
    leader(a, (Y_AHX+1.1, Z_AHX), (-181, 47), 'IFHX-A-1 to 6', 2., INK, 'left'); leader(a, (-300, 82), (-318, 63), 'chillers, decks 3 to 6: up through\nplant rooms and roof', 2., INK, 'left'); leader(a, (-235, 57.5), (-226, 66), 'four pairs down the front', 2., INK, 'left'); leader(a, (-300, 46.6), (-296, 34), 'pair of the cold bay over the hull,\ninsulated, heated by a trickle', 2., INK, 'left'); s.bar(200, 282, 750); s.bow(300, 283)
    # 4 aft plan
    s.t(200, 268, '4  Aft from above, 1:1000', 10, w='bold'); a = s.view(200, 74, 219, 186, -388., -93., 1000, z=80.)
    from geom import hull as hull_
    draw(a, T2(hull_(40.).intersection(box(-93, -388, 93, -169))), '#f4f5f7', SOFT, .3, 1); draw(a, T2(hull_(80.).intersection(box(-93, -388, 93, -169))), '#e8ebee', SOFT, .3, 1.5)
    for k in (1, -1): draw(a, T2(box(min(k*37, k*83), -384, max(k*37, k*83), -354.4)), 'none', INK, .3, 2, ls='--'); label(a, *X(k*60, -378), 'cold bay', 1.9)
    draw(a, T2(box(-3.5, -388, 3.5, -278.5)), '#cfd6dc', SOFT, .3, 2); lay(a, (1, 0), lambda p, q: True, lambda t: t[:3] in ('CWA', 'CWH'))
    for k, x in AFX.items(): w_ = 1. if abs(x) > 14 else .75; draw(a, T2(box(x-w_, Y_AHX-1.1, x+w_, Y_AHX+1.1)), '#dfeee9', INK, .4, 7)
    leader(a, X(30.1, -185.3), X(40, -180.5), 'A-5', 1.9, INK, 'left'); leader(a, X(-30.1, -185.3), X(-40, -180.5), 'A-6', 1.9, INK, 'left'); leader(a, X(12, -185.3), X(17, -180), 'A-1 to 4', 1.9, INK, 'left'); s.bar(200, 64, 1000); s.bow(300, 65)
    # 5 cold bay
    s.t(510, 558, '5  Starboard cold bay from above, floor -24, 1:250', 10, w='bold'); a = s.view(510, 364, 126, 186, -385., -83.5, 250, z=-24.); draw(a, T2(box(37, -384, 83, -354.4)), '#f4f5f7', INK, .5, 1); lay(a, (1, 0), lambda p, q: min(p[0], q[0]) > 0 and max(p[2], q[2]) < 24, lambda t: t == 'CWH-S')
    for t, (x, y, l, w) in dict(S1=(79., -364.4, 2.4, 5.), S2=(79., -373.4, 2.4, 5.)).items(): draw(a, T2(box(x-l/2, y-w/2, x+l/2, y+w/2)), '#efe3f3', INK, .3, 3); label(a, *X(81.4, y), 'HHC-\n29-'+t, 1.9)
    for t, y in (('U', -375.5), ('L', -372.1)): draw(a, T2(box(40.2, y-.8, 41.8, y+.8)), '#efe3f3', INK, .3, 3); label(a, *X(38.4, y-(.6 if t == 'U' else -.6)), 'OHC-'+t, 1.7)
    for c, x in (('A1', 40.4), ('A2', 44.8)): draw(a, T2(box(x-1.8, -365.25, x+1.8, -363.95)), '#fdf0d8', INK, .3, 3); label(a, *X(x+.3, -367.), f'oil {c}', 1.8)
    for x, y in BG.cw_at()['ch']: draw(a, T2(box(x-.65, y-1.6, x+.65, y+1.6)), '#e6f0f8', INK, .3, 3)
    label(a, *X(46.5, -381.), 'chillers of the\nnacelle hall', 1.9); draw(a, T2(box(60., -370.4, 62.2, -368.)), '#dfeee9', INK, .4, 3); label(a, *X(61, -372.4), 'BHX, to the\nshield tank', 1.9); draw(a, T2(box(55.3, -379.3, 59.7, -365.3)), 'w', SOFT, .3, 2); label(a, *X(57.5, -374), 'tank', 1.9, SOFT); leader(a, X(76.4, -363.6), X(73, -358), 'up through the roof', 1.9); s.bar(510, 354, 250)
    # tables
    f = lambda v: f'{v:.0f}'; mx = lambda t: max(v for (k, n), v in o.L.items() if k == t); R = [(t, o.a.cw_sz[0] if '-24-' not in t else o.f.cw_sz[0], f'{(o.f if "-24-" in t else o.a).cw:.1f}', f(l), f(o.dp[t])) for t, (l, p) in sorted(o.cw.items(), key=lambda e: e[0][3:5] != '24')]
    y1 = s.table(436, 268, [('Condenser water', 40, 'l'), ('Pipe', 24, 'c'), ('L/s', 20, 'r'), ('One way, m', 28, 'r'), ('Pump, kPa', 26, 'r')], R+[('Cold bay S', o.sz[0], f(o.lps['S']), f(o.Lh), f(o.dph)), ('Cold bay P', o.sz[0], f(o.lps['P']), f(o.Lh), f(o.dph))], size=7.4, head='6  Circuits, glycol 45/38 degC')
    T_ = [(a_, f(b), f'{c:.1f}') for a_, b, c in o.side['S']]+[('TOGETHER, starboard', f(o.kw['S']), f"{o.lps['S']:.1f}"), ('The same, port, no oxygen machines', f(o.kw['P']), f"{o.lps['P']:.1f}")]; y2 = s.table(436, y1-16, [('One cold bay', 150, 'l'), ('kW', 24, 'r'), ('L/s', 22, 'r')], T_, size=7.2, head='7  What hangs on the pair of a cold bay')
    wrap_text(s, 24, 164, ['#Forward', 'Each chiller has its own pair to its own exchanger. Down through the floor beside it, aft in the closed space over the vehicle hold, out through the shoulder. The exchangers move from the spine to this shoulder: ways of 25 to 45 m instead of up to 117. The ammonia headers get about 12 m longer.', '#Chilled water', 'From the flanges to the mains in the corridor. The corridor is crossed over all ducts and trays, between two deck beams.'], 160, 8.6, low=20)
    wrap_text(s, 436, y2-12, ['#Cold bays', f'Own pair on each side, own exchanger outside. If it fails, BHX gives the heat to the shield tank. In the state of M-227 the aft chillers send their heat down the same pair, {o.bh:.0f} L/s: valves outside join the circuits. The pump BCWP then needs {o.dpb} kPa.', '#Glycol outside', 'If a circuit stands, a trickle of 2 L/s keeps it from freezing. A pipe outside that leaks empties one circuit into space, not into the ship.', '#Sodium', f'No water pipe of this sheet is in the reactor hall or over a sodium pipe. Nearest to sodium, the double wall between them: {sodium_gap()[0]:.1f} m, {sodium_gap()[2][4:]}.'], 240, 8.4, low=20)
    import mech_prop as PP; Q = [q for q in PP.tie_sleeves() if q[2] > 0]; s.table(24, 90, [('Through the tie TB1, y -265.5', 74, 'l'), ('x', 20, 'r'), ('z', 18, 'r'), ('Pipe', 18, 'r'), ('Sleeve', 22, 'r')], [(q[1], f'{q[2]:.2f}', f'{q[3]:.2f}', f'{q[4]:.0f}', f'{q[5]:.0f}') for q in Q], size=6.6, head='8  Holes in the tie, starboard; port the same')
    s.table(440, 104, [('Reducer at the flange of the machine', 90, 'l'), ('Pipe', 30, 'r'), ('Flange', 30, 'r')], [('HHC-29 and HCB-23, helium return', '273', '219 / 220'), ('HHC-29 and HCB-23, helium 1,600 kPa', '139.7', '89 / 90'), ('OHC-29-U, OCB-21-U, return / 1,600 kPa', '76 / 35', '114 / 42'), ('OHC-29-L, OCB-32-L, return / 1,600 kPa', '114 / 60', '114 / 42')], size=6.6, head='9  Helium pipes: outside mm')
    s.key([('line', WARM, '-', 'Condenser water, warm', .8), ('line', COLD_, '-', 'Condenser water, cooled', .8), ('line', CHF, '-', 'Chilled water, 6 degC', .8), ('line', CHR, '-', 'Chilled water back, 12 degC', .8), ('#dfeee9', INK, None, 'Exchanger water / ammonia'), ('#fdf0d8', INK, None, 'Chiller room, oil coolers'), ('line', SOFT, '--', 'Edge of the hull at x 60 to 76', .5)], 566)
    s.notes(['#Flanges', '3D CAD set: chillers_connections.csv, helium_connections.csv.', '#Outside', 'All pipes outside: stainless steel 304L, because of the cold.', '#Tested', 'Against the runs of all sets, the model of the halls and the hull.', '#Assumed', f'Exchangers {HXS[0]:g} x {HXS[1]:g} x {HXS[2]:g} m. Water ends of oil coolers, BHX and nacelle chillers.', '#Not tested', 'Equipment on the floors of the plant rooms. Growth and supports. Insulation outside.', '#Set S', 'Sleeves in deck 24, decks 3 to 6, roof, shoulder and roof of the cold bays; feet on the hull.', '#Set P', 'Glycol fill, 28 m3 for each cold bay.', '#Sheets', 'M-227, M-238, M-703, M-704.'], 430); s.save(pdf)
def open_points():
    o = size(); return [('Condenser water: places of the exchangers outside', f'Forward they move to the shoulder of the hull at y {Y_FHX:g}, aft to the front of the jump hall at y {Y_AHX:g}, M-254. Ammonia headers forward get 12 m longer. IFHX-A-5 and A-6 grow from 799 to {o.hx:,.0f} kW, one for each cold bay', 'Exterior, structure'),
        ('Sleeves for the condenser water', f'14 in the floor of deck 24, 14 in the shoulder at y 150, 2 in the floors and roof of decks 3 to 6 for each aft chiller, 4 DN250 in the roof of the cold bays at x 76.4, y -365.6 and -366.2: schedules/mech_cond.csv', 'Structure'),
        ('Pumps BCWP of the second way out', f'The way that is drawn is {o.Lh:.0f} m: {o.dpb} kPa, {o.pb:.1f} kW, twice as much as set E had before. New pumps HCWP for the cold bays, two a side: {max(o.lps.values()):.0f} L/s, {o.dph} kPa, {o.pk:.0f} kW', 'Electrical'),
        ('Fabrication hall: cooling water to the machines', 'M-254 ends at the pumps FWP in 24EN138. The way from there to the furnaces waits for the list of machines', 'Owner: list of machines')]
def write_sleeves():
    rows = []
    for t, nm, P, d in pipes():
        k = 'warm' if nm == OUT else 'cold' if nm == IN else nm[14:]
        for a, b in zip(P, P[1:]):
            if abs(a[0]-b[0])+abs(a[1]-b[1]) < .02:
                for z, m in ((-4.2, 'deck 24'), (71.85, 'deck 5'), (75.85, 'deck 4'), (79.85, 'deck 3'), (83.95, 'roof')):
                    if min(a[2], b[2]) < z < max(a[2], b[2]) and t[:3] != 'CWH': rows.append((t, k, m, f'{a[0]:.2f}', f'{a[1]:.2f}', f'{z:.2f}', f'{d*1000+60:.0f}'))
                if t[:3] == 'CWH' and max(a[2], b[2]) > 40 > min(a[2], b[2]): rows += [(t, k, 'gallery z 0 to roof of the cold bay', f'{a[0]:.2f}', f'{a[1]:.2f}', '24.00', f'{d*1000+60:.0f}'), (t, k, 'hull', f'{a[0]:.2f}', f'{a[1]:.2f}', f'{top(a[0], a[1], .3):.2f}', f'{d*1000+60:.0f}')]
            if t[:3] == 'CWF' and min(a[1], b[1]) < 149.6 < max(a[1], b[1]): rows.append((t, k, 'shoulder of the hull', f'{a[0]:.2f}', '149.60', f'{a[2]:.2f}', f'{d*1000+60:.0f}'))
    import mech_prop as PP; rows += [(q[0], q[1], 'tie TB1, S-147B', f'{q[2]:.2f}', '-265.50', f'{q[3]:.2f}', f'{q[5]:.0f}') for q in PP.tie_sleeves()]
    write_csv('mech_cond', ['circuit', 'pipe', 'through', 'x', 'y', 'z', 'mm'], rows)
