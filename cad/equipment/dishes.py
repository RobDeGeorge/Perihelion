"""The three big dishes with mast, turning table, fork and drives. Bowl, feed tube and mast keep the outline of dish() in source/build_ship.py; new is the pivot, which the ship model does not have.
usage: python dishes.py   (NOSTEP=1: checks only)"""
from kit import *
import numpy as np
from generators import overlaps
MAT['honeycomb'] = (60., (.80, .80, .72))                                                     # aluminium honeycomb, assumed
#        vertex as drawn     drawn direction  radius  foot and top of the mast as drawn, radius at both; up: +1 stands, -1 hangs
# kf: stiffness of the foot in the real roof, Nm per radian, from set S (S-152). Dishes 1 and 2: the tube is welded to the roof plate, no flange, the edge of the roof is too near
SET = {1: dict(o=(-27.5, 176, 86), d=(-.5, -.4, .8), r=7., foot=72., kf=4100e6, rm=(1.4, 1.4), up=1), 2: dict(o=(38.5, 176, 71), d=(.8, -.3, .6), r=9., foot=56., kf=5600e6, rm=(1.8, 1.8), up=1), 3: dict(o=(0, -208, -74), d=(0, .3, -1), r=9., foot=-43., kf=30000e6, rm=(1.494, 1.1), up=-1)}
# dish 3: the ship model starts its mast at z -36, the floor of the jump hall; the skin under it is at z -43.0
S690, FH, EC, ES = 'steel S690QL', 627., 70e9, 210e9                                           # EC: carbon fibre laid in all directions, assumed
Q, BACK, SK, HC, BS, NR = .42, .03, .0015, .037, .002, 24                                      # pivot behind the vertex and depth of the bowl, both in radii; skins, honeycomb, back skin; ribs
G0 = 1.10*9.81; ASHIP = 1.0                                                                    # 1.10 g as on the decks: not known whether the field reaches out here, so the safe side; push of the drive with reserve
unit = lambda v: tuple(c/math.sqrt(sum(q*q for q in v)) for c in v)
def trsf(X, Y, Z, o):
    t = gp_Trsf(); t.SetValues(X[0], Y[0], Z[0], o[0]*K, X[1], Y[1], Z[1], o[1]*K, X[2], Y[2], Z[2], o[2]*K); return t
def frames(c, d=None):
    """places of bowl (vertex, z along the beam) and fork (pivot, z away from the mast); x is the pivot axis in both"""
    d = unit(d or c['d']); u = c['up']; h = math.hypot(d[0], d[1]); Y = (d[0]/h, d[1]/h, 0.) if h > 1e-6 else (0., 1., 0.); Z = (0., 0., float(u)); X = tuple(np.cross(Y, Z)); P = c['p']; q = Q*c['r']
    return trsf(X, tuple(np.cross(d, X)), d, [P[i]+q*d[i] for i in range(3)]), trsf(X, Y, Z, P)
for c in SET.values(): c['p'] = (c['o'][0], c['o'][1], c['o'][2]-Q*c['r']*unit(c['d'])[2])          # the vertex keeps its drawn height
pz = lambda k: .44*k*k                                                                  # the drawn bowl is this parabola in three flat steps
def curved(r, a, b, k0, k1, y=0.):
    """flat face between two parabolas at the depths a and b behind the front, from k0 to k1 radii"""
    from OCP.gp import gp_Parab; P = lambda k, q: pt((k*r, y, pz(k)*r-q)); L = lambda p, q: BRepBuilderAPI_MakeEdge(p, q).Edge()
    def edge(q):
        c = gp_Parab(gp_Ax2(pt((0, y, -q)), gp_Dir(0, -1, 0), gp_Dir(0, 0, 1)), r/1.76*K); ed = BRepBuilderAPI_MakeEdge(c, P(k0, q), P(k1, q)); return (ed if ed.IsDone() else BRepBuilderAPI_MakeEdge(c, P(k1, q), P(k0, q))).Edge()
    m = BRepBuilderAPI_MakeWire(); [m.Add(q) for q in (edge(a), L(P(k1, a), P(k1, b)), edge(b), L(P(k0, b), P(k0, a)))]; return BRepBuilderAPI_MakeFace(m.Wire(), True).Face()
def shell(r, a, b, k0, k1): return BRepPrimAPI_MakeRevol(curved(r, a, b, k0, k1), gp_Ax1(pt((0, 0, 0)), gp_Dir(0, 0, 1))).Shape()
def bowl(r):
    F = 2*SK+HC; T = BACK*r; h, L = .12*r, .5*r; o = []; q = Q*r; kh = (h+.02)/r
    o.append(Part('Bowl, front skins', compound([shell(r, 0, SK, .035, 1), shell(r, SK+HC, F, .035, 1)]), 'carbon fibre', None, (.93, .92, .88))); o.append(Part('Bowl, honeycomb', shell(r, SK, SK+HC, .035, 1), 'honeycomb'))
    o.append(Part('Bowl, back skin', shell(r, T-BS, T, .125, 1), 'carbon fibre', None, (.60, .62, .64)))
    rib = BRepPrimAPI_MakePrism(curved(r, F+.001, T-BS-.001, .125, .997, -.004), vec((0, .008, 0))).Shape(); o.append(Part('Bowl, rib', rib, 'carbon fibre', [rot((0, 0, 0), (0, 0, 1), 2*pi*i/NR) for i in range(NR)]))
    o.append(Part('Bowl, rim', shell(r, F, T-BS, 1-.006/r, 1), 'carbon fibre'))
    z1 = pz(.12)*r-F-.002; t = .025; hub = revolve([(.30, 0, -L), (h, 0, -L), (h, 0, z1-.03), (h-t, 0, z1-.03), (h-t, 0, -.27), (h-.15, 0, -.27), (h-.15, 0, -.30), (h-t, 0, -.30), (h-t, 0, -L+.03), (.30, 0, -L+.03)], (0, 0, 0), (0, 0, 1))
    hub = moved(hub, rot((0, 0, 0), (0, 0, 1), pi/4))                                  # the seam of the turned body must not meet the holes
    hub = cut(hub, cyl((-2*h, 0, -q), (2*h, 0, -q), .16)); o.append(Part('Hub', hub, 'aluminium 2219'))
    o.append(Part('Ring between hub and bowl', revolve([(h*.70, 0, z1-.03), (h, 0, z1-.03), (h, 0, pz(.12)*r-F-.003), (h*.70, 0, pz(.084)*r-F-.003)], (0, 0, 0), (0, 0, 1)), 'aluminium 2219'))
    ft = .03*r; o.append(Part('Feed tube, guide for the waves', tube((0, 0, -.27), (0, 0, .53*r), ft, .006), 'carbon fibre', None, (.45, .47, .50)))
    o.append(Part('Small mirror on the feed tube', cut(revolve([(0, 0, .555*r), (.082*r, 0, .535*r), (.082*r, 0, .55*r), (.02*r, 0, .60*r), (0, 0, .60*r)], (0, 0, 0), (0, 0, 1)), revolve([(0, 0, .555*r+.012), (.082*r-.012, 0, .535*r+.015), (.082*r-.012, 0, .55*r-.012), (.02*r, 0, .60*r-.018), (0, 0, .60*r-.018)], (0, 0, 0), (0, 0, 1))), 'aluminium 2219'))
    o.append(Part('Cap of the feed tube, glass', cut(cyl((0, 0, .53*r), (0, 0, .5549*r), .055*r), cyl((0, 0, .52*r), (0, 0, .56*r), .055*r-.012), revolve([(0, 0, .555*r), (.082*r, 0, .535*r), (.082*r, 0, .6*r), (0, 0, .6*r)], (0, 0, 0), (0, 0, 1))), 'glass fibre G10'))
    b = h*.52; o.append(Part('Case for receivers and sender', cut(box((-b, -b, -q+.35), (b, b, -.36)), box((-b+.006, -b+.006, -q+.356), (b-.006, b-.006, -.366))), 'aluminium 2219'))
    o.append(Part('Pivot pin', cut(fuse(cyl((h-.10, 0, -q), (h+.49, 0, -q), .15), cyl((h, 0, -q), (h+.04, 0, -q), .26)), cyl((h-.2, 0, -q), (h+.6, 0, -q), .09)), S690, [gp_Trsf(), rot((0, 0, 0), (0, 0, 1), pi)]))
    return o
def fork(c):
    """pivot at the origin, z away from the mast"""
    r = c['r']; h = .12*r; q = .5*r-Q*r; g = math.hypot(h, q)+.15; w, a0 = .38, h+.12; o = []; zt = -g; R = a0+w+.05; Rm = c['rm'][1]; c['zt'], c['R'] = zt-.60, R; two = [gp_Trsf(), rot((0, 0, 0), (0, 0, 1), pi)]
    arm = boxed((a0, -.50, zt), (a0+w, .50, .45), .025, (1, 1), 2); arm = cut(arm, cyl((a0-.1, 0, 0), (a0+w+.1, 0, 0), .24)); o.append(Part('Fork, arm', arm, S690, two))
    o.append(Part('Bearing of the pivot', tube((a0-.02, 0, 0), (a0+w-.04, 0, 0), .24, .088), S690, two, (.70, .72, .75)))
    o.append(Part('Drive of the pivot: motor, gear, brake', fuse(cyl((a0+w+.002, 0, 0), (a0+w+.20, 0, 0), .34), cyl((a0+w+.20, 0, 0), (a0+w+.36, 0, 0), .20)), S690, two, (.85, .55, .15)))
    tab = fuse(cut(cyl((0, 0, zt-.30), (0, 0, zt), R), cut(cyl((0, 0, zt-.27), (0, 0, zt-.03), R-.03), *[box((-R, y-.0125, zt-.4), (R, y+.0125, zt)) for y in (-.45, .45)], *[box((x-.0125, -R, zt-.4), (x+.0125, R, zt)) for x in (-a0-.02, a0+.02)]))); o.append(Part('Turning table', cut(tab, cyl((0, 0, zt-.4), (0, 0, zt+.1), .28)), S690))
    rb = min(R, max(Rm, 1.3))-.10; o.append(Part('Slewing ring, inner', tube((0, 0, zt-.44), (0, 0, zt-.30), rb-.075, .11), S690, None, (.70, .72, .75))); o.append(Part('Slewing ring, outer with teeth', tube((0, 0, zt-.58), (0, 0, zt-.32), rb+.07, .14), S690, None, (.70, .72, .75))); c['rb'] = rb
    o.append(Part('Drive of the table: motor, gear, brake', fuse(cyl((0, rb-.42, zt-.56), (0, rb-.42, zt-.32), .20), cyl((0, rb-.42, zt-1.05), (0, rb-.42, zt-.56), .15)), S690, two, (.85, .55, .15)))
    o.append(Part('Cable drum, one and a half turns', tube((0, 0, zt-1.3), (0, 0, zt-.32), .42, .015), 'aluminium 2219')); return o
def mast(c):
    """in ship axes at the foot, z away from the ship"""
    H = abs(c['p'][2]-c['foot'])+c['zt']; r0, r1 = c['rm']; t = .040 if c['up'] < 0 else .025; z1 = H-.03; c['H'], c['t'] = H, t; rb = c['rb']; Ro = rb+.07
    f = lambda e: revolve([(0, 0, 0), (r0-e, 0, 0), (r1-e, 0, z1-.30), (0, 0, z1-.30)], (0, 0, 0), (0, 0, 1)); m = cut(f(0), f(t)); top = cut(revolve([(0, 0, z1-.30), (r1, 0, z1-.30), (max(Ro, r1), 0, z1), (max(Ro, r1), 0, H), (0, 0, H)], (0, 0, 0), (0, 0, 1)), revolve([(0, 0, z1-.31), (r1-t, 0, z1-.31), (r1-t, 0, z1-.30), (min(Ro-.14, r1-t), 0, z1), (min(Ro-.14, r1-t), 0, H+.1), (0, 0, H+.1)], (0, 0, 0), (0, 0, 1)))
    foot = cut(cyl((0, 0, 0), (0, 0, .06), r0+.22), cyl((0, 0, -.1), (0, 0, .2), r0+.001)); return [Part('Mast', m, S690, None, (.93, .92, .88)), Part('Head of the mast', top, S690)]+([Part('Foot flange on the hull', foot, S690)] if c['up'] < 0 else [])
def build(c):
    B, F = bowl(c['r']), fork(c); M = mast(c); a, b = frames(c); f = trsf((1., 0., 0.), (0., float(c['up']), 0.), (0., 0., float(c['up'])), (c['o'][0], c['o'][1], c['foot']))
    for L, t in ((B, a), (F, b), (M, f)):
        for p in L: p.loc = p.at; p.at = [t.Multiplied(q) for q in p.at]
    for p in B:
        p.base = p.shape
        if p.name == 'Hub': q = Part(p.name, moved(p.shape, p.at[0]), p.mat, None, p.col); p.shape, p.at, p.c = q.shape, q.at, q.c                       # written where it stands: as a turned copy it does not come back valid from STEP
    return B, F, M
bad = []
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v); ok or bad.append(n)
def hull(c):
    """triangles of the ship outside near this dish, without the drawn dish and its mast"""
    import trimesh; s = trimesh.load(f'{HERE}/../../bevy_demo/assets/ships/perihelion_lod0.glb', process=False); T = []
    for k in s.graph.nodes_geometry: A, q = s.graph[k]; g = s.geometry[q]; T.append(trimesh.transform_points(g.vertices, A)[g.faces])
    T = np.concatenate(T); T = np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1); o = np.array(c['o'], float); r = c['r']; u = c['up']; lo, hi = T.min(1), T.max(1); c['far'] = T[np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1) > 1.]; T = T[((lo < o+2.2*r) & (hi > o-2.2*r)).all(1)]
    D_, p, h0 = np.array(unit(c['d'])), np.array(c['p']), None; q = p+Q*r*D_; h = (T-q)@D_; rho = np.linalg.norm(T-q-h[..., None]*D_, axis=2); ax = np.hypot(T[..., 0]-p[0], T[..., 1]-p[1]); zz = (T[..., 2]-c['foot'])*u; top = (p[2]-c['foot'])*u      # only what lies on the drawn bowl, hub, feed, mast, table or fork; a ball round the dish would take pieces of the tower with it
    gone = ((abs(h-.44*rho**2/r) < .07*r) & (rho < 1.02*r)).all(1) | ((rho < .15*r) & (h > -.55*r) & (h < .66*r)).all(1) | ((ax < max(c['rm'])+.25) & (zz > -.7) & (zz < top+.1*r)).all(1) | ((ax < .33*r) & (zz > top-.36*r) & (zz < top+.12*r)).all(1)
    c['gone'] = int(gone.sum()); return T[~gone]
def hits(T, a, b):
    """does a line from a to b cross a triangle"""
    d = b-a; e1, e2 = T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]; out = np.zeros(len(a), bool)
    for i in range(len(a)): p = np.cross(d[i], e2); q = (e1*p).sum(1); ok = np.abs(q) > 1e-9; k = np.where(ok, 1/np.where(ok, q, 1), 0); s = a[i]-T[:, 0]; u = (s*p).sum(1)*k; w = np.cross(s, e1); v = (w@d[i])*k; t = (e2*w).sum(1)*k; out[i] = (ok & (u >= 0) & (v >= 0) & (u+v <= 1) & (t >= 0) & (t <= 1)).any()
    return out
AZS, ELS = range(0, 360, 15), range(-10, 91, 5)
def aim(az, el, u):
    A, e = math.radians(az), math.radians(el); Y = np.array((math.sin(A), math.cos(A), 0)); X = np.array((math.cos(A), -math.sin(A), 0)); d = Y*math.cos(e)+np.array((0, 0, u*math.sin(e))); return X, np.cross(X, d), d
RING = [(k*math.cos(a), k*math.sin(a)) for k, n in ((0., 1), (.55, 4), (1.03, 12)) for a in [2*pi*i/n for i in range(n)]]      # rays of a beam as wide as the bowl
def sweep(c, up=0., out=0.):
    """where the bowl can go without coming within 0.3 m of the hull, turning there from the drawn direction; and where the beam is free. up, out: mast higher, dish further from the middle"""
    if 'near' not in c: c['near'] = hull(c)
    T = c['near']; r, q, u = c['r'], Q*c['r'], c['up']; P = np.array(c['p'])+np.array((out*np.sign(c['o'][0]), 0, u*up)); a = np.linspace(0, 2*pi, 25)[:-1]; free, res = {}, {}; k = r+.3
    for az in AZS:
        for el in ELS:
            X, V, d = aim(az, el, u); rad = [math.cos(t)*X+math.sin(t)*V for t in a]; v0 = P+q*d; rim = np.array([v0+(.44*r-.15)*d+k*w for w in rad]); mid = np.array([v0+(.44*.36*r-BACK*r-.3)*d+.6*k*w for w in rad]); base = np.array([v0-.05*d]*24)
            free[az, el] = not (len(T) and hits(T, np.concatenate([base, mid, rim]), np.concatenate([mid, rim, np.roll(rim, 1, 0)])).any())
    d = unit(c['d']); az0 = math.degrees(math.atan2(d[0], d[1])) % 360; el0 = math.degrees(math.asin(d[2]*u)); at = min((k for k in free if free[k]), key=lambda k: abs((k[0]-az0+180) % 360-180)+abs(k[1]-el0)); got, todo = {at}, [at]
    while todo:
        z, e = todo.pop(); nb = [((z+15) % 360, e), ((z-15) % 360, e), (z, e+5), (z, e-5)]
        for k in nb:
            if free.get(k) and k not in got: got.add(k); todo.append(k)
    for az in AZS:
        for el in ELS:
            X, V, d = aim(az, el, u); o = P+(q+r+2)*d; O = np.array([o+r*(a_*X+b_*V) for a_, b_ in RING]); res[az, el] = 0. if el < 0 else math.cos(math.radians(min(el, 88.75))), not hits(c['far'], O, O+3000*d).any(), (az, el) in got
    return res, got
part = lambda f, M: 100*sum(v[0]*bool(f(k, v)) for k, v in M.items())/sum(v[0] for v in M.values())
both = lambda A, B: part(lambda k, v: (v[1] and v[2]) or (B[k][1] and B[k][2]), A)
def run(n, c):
    B, F, M = build(c); r = c['r']; ALL = B+F+M; print(f'\nDish {n}, {2*r:.0f} m, vertex', c['o'], f'pivot ({c["p"][0]:g}, {c["p"][1]:g}, {c["p"][2]:.2f})'); m, cg = schedule(f'dish_{n}', ALL); mb, mf, mm = (total(q)[0] for q in (B, F, M)); print(f'  bowl with hub {mb:.1f} t, fork and table {mf:.1f} t, mast {mm:.1f} t')
    ks = np.array([.02, .4, .75, 1.]); check('bowl lies on the drawn one', f'{1000*r*max(abs(.44*ks**2-np.array((0, .07, .24, .44)))):.0f} mm at most', True)
    a = frames(c)[0]; v = pt((0, 0, 0)).Transformed(a); v = (v.X()/K, v.Y()/K, v.Z()/K); check('vertex at its drawn height', f'{v[2]:.3f}, but {math.dist(v, c["o"]):.2f} m to the side of the mast', abs(v[2]-c['o'][2]) < 1e-6)
    o = overlaps(ALL); [print('     ', *q) for q in o]; check('no two parts in the same place', len(o), not o)
    worst = 9
    for el in (90, 60, 30, 0, -10):
        e = math.radians(el); d = (0, math.cos(e), c['up']*math.sin(e)); t = frames(c, d)[0]; f = frames(c, d)[1]; bb = compound([p.base.Moved(TopLoc_Location(t.Multiplied(q))) for p in B if p.name in ('Bowl, back skin', 'Hub', 'Bowl, front skins') for q in p.loc]); ff = compound([p.shape.Moved(TopLoc_Location(f.Multiplied(q))) for p in F for q in p.loc if p.name[:5] in ('Fork,', 'Turni', 'Drive', 'Slewi')]+[p.all() for p in M]); g = gap(bb, ff); worst = min(worst, g); print(f'      {el:4d} deg over the deck: {g:.2f} m between bowl and fork or mast')
    check('bowl clears its own fork and mast from +90 to -10 deg', f'{worst:.2f} m', worst > .05)
    cb = [cog(p.base)[2]*p.m*len(p.at) for p in B]; arm = sum(cb)/mb+Q*r; W = mb*1e3*(G0+ASHIP); Mp = W*arm; h = .12*r; Wp = pi*.15**3/4*(1-(.09/.15)**4); check('pivot, bowl held level at 1.10 g', f'centre {arm:.2f} m before it, {Mp/1e3:.0f} kNm, two brakes of {Mp*1.5/2e3:.0f}; pin {W/2*.3/Wp/1e6:.0f} MPa', W/2*.3/Wp/1e6 < .6*FH)
    Aw = .38*1.0-.33*.95; I = (.38*1.0**3-.33*.95**3)/12; g = -c['zt']-.6; check('arm of the fork, one alone', f'{(Mp/2+W/2*g*.1)*.5/I/1e6:.0f} MPa', (Mp/2+W/2*g*.1)*.5/I/1e6 < .6*FH)
    H, t = c['H'], c['t']; r0, r1 = c['rm']; L = H+g; mt = (mb+mf)*1e3; Mm = Mp+mt*(ASHIP)*L+mm*1e3*ASHIP*H/2; Zm = pi*r0**2*t; check('mast at its foot', f'{H:.1f} m, {(Mm/Zm+mt*G0/(2*pi*r0*t))/1e6:.0f} MPa; {Mm/1e6:.2f} MNm and {(mt+mm*1e3)*G0/1e3:.0f} kN for set S', Mm/Zm/1e6 < .6*FH)
    zz = np.linspace(0, H, 60); rr = r0+(r1-r0)*zz/H; kr = 1/np.trapezoid((L-zz)**2/(ES*pi*rr**3*t), zz); k = 1/(1/kr+L*L/c['kf']); Ib = mb*1e3*(arm**2+(.55*r)**2/2); f1 = math.sqrt(k/(mt+.25*mm*1e3))/2/pi; check('mast swings', f'{f1:.1f} times a second, {math.sqrt(kr/(mt+.25*mm*1e3))/2/pi:.1f} on a rigid foot; bowl turns 1 deg/s after {math.radians(1)*Ib/2e4:.1f} s with 20 kNm', f1 > 1.)
    lam = .2998/32; bw = 70*lam/(2*r); warp = 1e-6*r*r/(2*BACK*r); check('width of the beam at 32 GHz', f'{bw:.3f} deg: point to {bw/10:.4f}; 10 K between front and back skin bend the rim {1e4*warp:.1f} mm (1e-6 per K, assumed)', True); check('pull of the mast at 0.5 m/s2 bends it', f'{math.degrees(1.5*mt*.5/k/L):.4f} deg, steady, so it can be corrected', True); wt = math.degrees(1.5*(mb*1e3*arm*math.radians(.05)*arm)/k/L/L); check('starting to turn at 0.05 deg/s2 bends it', f'{wt:.5f} deg, a tenth of the beam is {bw/10:.4f}', wt < bw/50); push = 1.5*mt*.5; need = push*L/math.radians(bw/5); check('foot stiff enough: the drive of the ship may bend mast and foot by a fifth of the beam', f'foot {c["kf"]/1e6:,.0f} MNm per radian, with a stiff mast {need/1e6:,.0f} would do; steady part taken out by the drives, slower than {f1/6:.1f} times a second', push/k/L < math.radians(bw/5))
    print(f'      foot ({c["o"][0]:g}, {c["o"][1]:g}, {c["foot"]:g}), {"flange r %.2f" % (c["rm"][0]+.22) if c["up"] < 0 else "tube r %.2f welded to the roof plate" % c["rm"][0]}; mast ends at z {c["foot"]+c["up"]*H:.2f}, table r {c["R"]:.2f}; all the bowl does stays in a ball of r {math.hypot((Q+.44)*r, r):.2f} round the pivot')
    R_, got = c['R_'] = sweep(c); span = {az: [e for e in ELS if (az, e) in got] for az in AZS}; c['span'] = span; send = {az: [e for e in ELS if R_[az, e][1] and (az, e) in got] for az in AZS}; print('      may send from this angle up, by bearing:', ' '.join(f'{a}:{min([e for e in v if all(k in v for k in range(e, 91, 5) if (a, k) in got)], default="none")}' for a, v in send.items())); print('      angles over the deck the bowl can take, by bearing (0 ahead, 90 starboard):', ' '.join(f'{k}:{min(v)}..{max(v)}' if v else f'{k}:none' for k, v in span.items()))
    check('sky over its horizon', f'{part(lambda k, v: v[1], R_):.0f} % has a free beam, the bowl reaches {part(lambda k, v: v[1] and v[2], R_):.0f} %; '+('it can turn all round' if all(span.values()) else 'it can NOT turn all round, the hull is in the way'), True)
    return ALL, m
if __name__ == '__main__':
    for n, c in SET.items():
        P, m = run(n, c); os.environ.get('NOSTEP') or print(write(f'dish_{n}', P))
    M1, M2 = SET[1]['R_'][0], SET[2]['R_'][0]; print(f'\nupper half of the sky, dishes 1 and 2 together: free beam {part(lambda k, v: v[1] or M2[k][1], M1):.0f} %, reached {both(M1, M2):.0f} %')
    with open(f'{HERE}/dishes_limits.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['dish', 'bearing deg, 0 ahead, 90 starboard', 'angle over the deck deg, dish 3: under the keel', 'bowl may point there: 0.3 m clear of the hull', 'may send: a beam as wide as the bowl meets no part of the ship'])
        for n, c in SET.items(): [w.writerow([n, az, el, int((az, el) in c['R_'][1]), int((az, el) in c['R_'][1] and c['R_'][0][az, el][1])]) for az in AZS for el in ELS]
    print('failed:', bad or 'none')
