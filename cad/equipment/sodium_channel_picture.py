"""usage: python sodium_channel_picture.py   checks that no two parts share room and writes pictures/sodium_channel.png: starboard, lids over one loop opened"""
import os; os.environ['NOSTEP'] = '1'
import sodium_channel as C, engine_picture as EP, ship; from kit import *
A, _ = C.main(); B = [(p.name, moved(p.shape, t)) for p in A for t in p.at]; X = [ship.bb(s) for _, s in B]; bad = {}
for i in range(len(B)):
    for j in range(i):
        if B[i][0] != B[j][0] and all(X[i][k] < X[j][k+3]-1e-4 and X[j][k] < X[i][k+3]-1e-4 for k in range(3)):
            v = vol(common(B[i][1], B[j][1]))
            if v > 1e-6: k = ' / '.join(sorted((B[i][0], B[j][0]))); bad[k] = bad.get(k, 0)+v*1e6
print('shared room, cm3:', {k: round(v) for k, v in bad.items()} or 'none', flush=True)
o = []
for p in A:
    if p.name.startswith('half lid'):
        for t in p.at:
            s = moved(p.shape, t); b = ship.bb(s)
            if (b[1]+b[4])/2 < C.YM: o.append(Part(p.name, s, p.mat))
    elif 'shoulder, eight' in p.name: o.append(Part(p.name, common(p.shape, box((0, -999, 0), (99, C.Y0, 99))), p.mat))
    elif 'jacket' in p.name and 'A2 hot' in p.name: o.append(Part(p.name, common(p.shape, box((0, -999, 0), (99, 0, 70))), p.mat))
    elif 'insulation' in p.name and 'A2 hot' in p.name: o.append(Part(p.name, common(p.shape, box((0, -999, 0), (99, 0, 74))), p.mat))
    else: o.append(p)
M = EP.cached(o, .004, .15); EP.shot('sodium_channel', lambda r: EP.put(r, M, EP.at(0, 0, 0)), (54, -358, 84), (26, -383.4, 73.5), 37)
