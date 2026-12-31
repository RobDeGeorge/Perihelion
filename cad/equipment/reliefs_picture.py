"""usage: python reliefs_picture.py   writes pictures/reliefs.png: both reliefs cut in the middle, and checks that no two parts share room"""
import os, sys; os.environ['NOSTEP'] = '1'
import reliefs as R, engine_picture as EP; from kit import *
def half(L, P, dx):
    """one relief, moved to the middle, cut open towards the viewer"""
    o = []
    for p in L:
        S_ = [moved(p.shape, move((-P[0], -P[1], -P[2])).Multiplied(t)) for t, q in zip(p.at, p.points()) if abs(q[0]-P[0]) < 2.5 and abs(q[1]-P[1]) < 2.5]
        for s in S_:
            c = common(s, box((-3, 0, -1), (3, 3, 20)))
            if vol(c) > 1e-7: o.append(Part(p.name, moved(c, move((dx, 0, 0))), p.mat))
    return o
def clash(L, P, nm):
    B = [(p.name, moved(p.shape, t)) for p in L for t, q in zip(p.at, p.points()) if abs(q[0]-P[0]) < 2.5 and abs(q[1]-P[1]) < 2.5]; import ship; X = [ship.bb(s) for _, s in B]; bad = {}
    for i in range(len(B)):
        for j in range(i):
            if all(X[i][k] < X[j][k+3]-1e-4 and X[j][k] < X[i][k+3]-1e-4 for k in range(3)):
                v = vol(common(B[i][1], B[j][1]))
                if v > 2e-6: k = tuple(sorted((B[i][0], B[j][0]))); bad[k] = bad.get(k, 0)+v*1e6
    print(nm, 'shared room, cm3:', {' / '.join(k): round(v) for k, v in bad.items()} or 'none', flush=True)
C, H = R.main(); clash(C, R.CP[0], 'cistern'); clash(H, R.HP[0], 'hall')
M = EP.cached(half(C, R.CP[0], -1.9)+half(H, R.HP[0], 1.9), .002, .15); EP.shot('reliefs', lambda r: EP.put(r, M, EP.at(0, 0, 0)), (.6, -9.5, 2.6), (.1, 0, 1.55), 33)
