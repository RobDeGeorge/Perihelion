"""Air of the bridge as pipes and ducts of the route list: riser BR-1 from the mains of deck 3, treated air to the twelve units, supply ducts from the units to the two rows of diffusers. The plan of the bridge shows the same.   run: python mech_fore.py"""
import math, functools, numpy as np, mech_model as MM, basis as B
XS, XR, YR_, Z3, Z1 = -6.75, -5.21, 200.76, 83.43, 91.45       # BR-1: supply and return beside the main of deck 3, straight up through the empty deck 2, m; heights of the ducts under the ceilings of deck 3 and deck 1
W3, H3, HR, W1, H1 = .80, .20, .28, .70, .25       # ducts on deck 3, riser across, ducts on deck 1
WR, ZH, ZS, ZR_ = .44, -53., -54.6, -53.95
@functools.lru_cache(None)
def pipes():
    """(system, tag, points, w, h)"""
    import mech_plant as MP, mech_plan as PL; D = MP.design(); q = D.rooms['01BF01']; L = PL.lay_of(D, D.byid['01BF01']); u = D.units; s, r = 'supply air', 'return air'; t = 'DOAS-03-1'; U = [g.centroid for g in L['units']]; yb = min(p[1] for g in L['units'] for p in g.exterior.coords); y0 = max(p[1] for g in L['units'] for p in g.exterior.coords)+.5
    ym = yb-.25; o = [(s, t+' BR-1', [(-5.7, 201.4, 83.43), (-7.13, 201.4, 83.43)], .926, .296), (s, t+' BR-1', [(XS, 201.0, Z3), (XS, YR_, Z3)], W1, .28), (s, t+' BR-1', [(XS, YR_, Z3), (XS, YR_, Z1)], W1, HR), (s, t+' BR-1', [(XS, YR_, Z1), (XS, ym, Z1)], W1, H1), (s, t+' BR-1', [(min(p.x for p in U), ym, Z1), (max(p.x for p in U), ym, Z1)], .30, H1),
        (r, t+' BR-1', [(XR, 201.07, 83.16), (XR, YR_, 83.16)], WR, .18), (r, t+' BR-1', [(XR, YR_, 83.16), (XR, YR_, Z1)], WR, HR), (r, t+' BR-1', [(XR, YR_, Z1), (XR, 203.35, Z1)], WR, H1)]
    f = q.unit_q*q.duty; w, h, v, dp = MM.size_duct(f/4, B.DUCT_V['main'], hs=(.4,), wmax=1.25)
    for k in (1, -1):
        row = [p for p in L['diff'] if p[0]*k > 0]; xr = row[0][0]; ye = max(p[1] for p in row)+.5; y1 = min(p[1] for p in row)-.4; ys = (y0+ye)/2; o.append((s, f'BCU main {"S" if k > 0 else "P"}', [(k*.2, y0+w, Z1), (xr+k*w, y0+w, Z1)], 2*w+.05, h-.1))
        o += [(s, f'BCU riser {"S" if k > 0 else "P"}{i}', [(p.x, p.y, Z1), (p.x, y0+w, Z1)], .8, h-.1) for i, p in enumerate(U) if p.x*k > 0]
        o += [(s, f'BCU {"S" if k > 0 else "P"}{i}', [(xr+j*(w/2+.025), y1, Z1), (xr+j*(w/2+.025), ys, Z1)], w, h-.1) for i, j in ((1, -1), (2, 1))]+[(s, f'BCU {"S" if k > 0 else "P"}3', [(xr, ys, Z1), (xr, ye, Z1)], w, h-.1)]
    return o+hangar()
def hangar():
    """air of the hangar, unit DOAS-38-1 on the platform over the Ready room: mains over the roofs of the three rooms, drops into them, branches through the walls into both bays"""
    t = 'DOAS-38-1'; o = []; Z = ZH
    for n, x, y0 in (('supply air', -2.6, 206.), ('return air', 4.0, 206.), ('exhaust air', 6.4, 206.)): w = 1.2 if n[0] == 's' else 1.; o += [(n, t, [(x, y0, -55.6), (x, y0, Z)], w, .5), (n, t, [(x, y0, Z), (x, 230.2, Z)], w, .5), (n, t, [(x, 207.4, Z), (x, 207.4, -56.75)], .4, .3), (n, t, [(x, 217., Z), (x, 217., -53.95)], .4, .3), (n, t, [(x, 230.2, Z), (x, 230.2, -54.95)], .8, .4)]
    for k in (1, -1): o += [('supply air', t, [(-2.6, 209.2, ZS), (k*9.4, 209.2, ZS)], .8, .4), ('return air', t, [(4.0, 224.6, ZR_), (k*9.4, 224.6, ZR_)], .8, .4)]
    return o+[('supply air', t, [(-2.6, 209.2, Z), (-2.6, 209.2, ZS)], .8, .4), ('return air', t, [(4.0, 224.6, Z), (4.0, 224.6, ZR_)], .8, .4)]
def runs(run): return [run(n, t, P, w, h) for n, t, P, w, h in pipes()]
def solid(G, lo, hi, ax):
    """triangles of the hangar in the way; plates square to the duct are the walls and roofs it goes through and do not count"""
    t = G.full('hangar'); t = t[((t.max(1) > lo) & (t.min(1) < hi)).all(1)]; t = t[G.tri_box(t, lo, hi)]; return int((np.ptp(t[:, :, ax], axis=1) > .02).sum()) if len(t) else 0
def clash():
    import mech_guard as G; o = []
    for n, t, P, w, h in pipes():
        for a, b in zip(P, P[1:]):
            a, b = np.array(a), np.array(b); e = np.abs(b-a); ax = int(e.argmax()); q = [w/2, w/2, h/2]; q[ax] = 0.
            if ax == 2: q = [w/2, h/2, 0.]
            lo, hi = np.minimum(a, b)-q+.005, np.maximum(a, b)+q-.005; m = [str(i[1:]) for i in G.near(lo, hi) if 'BR-1' not in str(i[2]) and 'BCU' not in str(i[2]) and not (i[1] == n and 'DOAS-03-1' in str(i[2]))]; g = solid(G, lo, hi, ax) if hi[2] < 0 else 0; (m or g) and o.append((t, [round(float(v), 2) for v in (*lo, *hi)], g, sorted(set(m))[:6]))
    return o
if __name__ == '__main__':
    from sheet import load; load(); print('clashes'); [print(c) for c in clash()]
