"""The piece of pipe between the mains of a deck and the riser beside its corridor: one joint for each deck, side and pipe. The way is searched so that it clears the runs of all sets. joints(o) -> new runs"""
import json, math, itertools, numpy as np
from sheet import HERE
NM = ('chilled water flow', 'chilled water return', 'heating water flow', 'heating water return'); FREE = .02      # m between the outsides, insulation is in the sizes
def boxes(r):
    """boxes round the straight pieces of a run"""
    d = r.get('d'); w, h = (d, d) if d else (r['w'], r['h']); o = []
    for a, b in zip(r['pts'], r['pts'][1:]):
        a, b = np.array(a, float), np.array(b, float); v = np.abs(b-a); n = 1 if (v > .03).sum() < 2 else max(1, math.ceil(math.dist(a, b)/.25)); up = v[2] > max(v[0], v[1])
        hx = w/2 if up else (h if v[0] > v[1] and False else 0 if v[0] > .03 and v[1] < .03 else w/2); hy = (h or w)/2 if up else (0 if v[1] > .03 and v[0] < .03 else w/2); hz = 0 if up else h/2
        for i in range(n): p, q = a+(b-a)*i/n, a+(b-a)*(i+1)/n; o.append((*(np.minimum(p, q)-(hx, hy, hz)), *(np.maximum(p, q)+(hx, hy, hz))))
    return o
def way(P): return [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i-1]) > .015]
def joints(o, run):
    """o: runs of this set. -> [new runs], {(part, deck height): text} of joints that touch something"""
    R = [r for r in o]; [R.extend(json.load(open(f'{HERE}/routes/{s}.json'))) for s in 'SPFET']; ri = {}
    for r in o:
        if str(r['tag']).startswith('riser') and r['sys'] in NM: ri.setdefault((r['tag'], r['sys']), []).append(r)
    new, bad = [], {}
    for part in sorted({t for t, _ in ri}):
        c = np.mean([ri[part, n][0]['pts'][0][:2] for n in NM], 0); near = lambda p: abs(p[0]-c[0]) < 4.5 and abs(p[1]-c[1]) < 4.5
        ob = [(r['sys'], *b) for r in R for b in ((boxes(r)) if any(abs(q[0]-c[0]) < 90 and abs(q[1]-c[1]) < 90 for q in r['pts']) else ()) if b[0] < c[0]+4.5 and b[3] > c[0]-4.5 and b[1] < c[1]+4.5 and b[4] > c[1]-4.5]; OS = [q[0] for q in ob]; OB = np.array([q[1:] for q in ob])
        zs = sorted({round(z, 2) for n in NM for r in ri[part, n] for z in (r['pts'][0][2], r['pts'][1][2])}); lv = {}
        for r in o:      # mains near the riser, by deck
            if r['sys'] in NM and not str(r['tag']).startswith('riser'):
                for a, b in zip(r['pts'], r['pts'][1:]):
                    if abs(a[2]-b[2]) > .05: continue
                    L = math.dist(a, b)
                    for t in np.linspace(0, 1, max(2, int(L/.2)+1)) if L < 60 else np.linspace(0, 1, int(L/.2)):
                        p = [a[k]+t*(b[k]-a[k]) for k in range(3)]
                        if near(p) and min(zs)-3 < p[2] < max(zs)+3: lv.setdefault(round(p[2]/4-.35), {}).setdefault(r['sys'], []).append((math.dist(p[:2], c), p, r.get('d') or r['w']))
        for k in sorted(lv):
            got = {n: sorted(q, key=lambda e: e[0]) for n, q in lv[k].items()}; best = None; z_ = np.mean([q[0][1][2] for q in got.values()]); m = (OB[:, 2] < z_+2) & (OB[:, 5] > z_-2); B_, S_ = OB[m], [s for s, u in zip(OS, m) if u]
            for od in list(itertools.permutations(got))[:24]:
                mine, tot, ways = [], 0., {}
                for n in od:
                    if min(math.dist(e[1][:2], ri[part, n][0]['pts'][0][:2]) for e in got[n]) < .2: ways.setdefault(n, None); continue      # ends in the riser already
                    xr, yr = ri[part, n][0]['pts'][0][:2]; near_ = got[n][0][0]; C = [e for e in got[n] if e[0] < near_+2.6][::2][:22]; d = min(e[2] for e in C); opt = None; keep = np.array([s != n for s in S_]); O = np.vstack([B_[keep], *[np.array(q) for q in mine]]) if mine else B_[keep]
                    for (e, p, _), dz, ym in itertools.product(C, (0., -.09, -.12, -.16, -.2, -.24, -.28, -.32, -.36, -.4, -.44, -.52, -.62, -.72, -.85, .09, .12, .2, .28), (None, .22, .3, .5)):
                        z = p[2]+dz; s = math.copysign(1, p[1]-yr) if abs(p[1]-yr) > .05 else 1.; P = way([tuple(p), (p[0], p[1], z), (p[0], yr, z), (xr, yr, z)] if ym is None else [tuple(p), (p[0], p[1], z), (p[0], yr+s*ym, z), (xr, yr+s*ym, z), (xr, yr, z)])
                        if len(P) < 2: continue
                        bx = np.array(boxes(dict(pts=P, d=d))); g = (np.minimum(bx[:, None, 3:], O[None, :, 3:])-np.maximum(bx[:, None, :3], O[None, :, :3])+FREE).min(2); hit = np.clip(g, 0, None).max(0).sum(); L = sum(math.dist(a, b) for a, b in zip(P, P[1:])); v = 100*hit+L+.15*len(P)
                        if opt is None or v < opt[0]: opt = (v, hit, P, d)
                    if opt is None: continue
                    tot += opt[0]; ways[n] = opt; mine.append(boxes(dict(pts=opt[2], d=opt[3])))
                if best is None or tot < best[0]: best = (tot, ways)
                if all(w is None or w[1] <= FREE+.001 for w in ways.values()): break      # nothing touches: good enough
            for n, w_ in best[1].items():
                if w_ is None: continue
                v, hit, P, d = w_
                new.append(run(n, f'joint {part[6:]} z {z_:.0f}', [tuple(round(float(q), 3) for q in p) for p in P], dia=round(d, 3)))
                if hit > FREE+.001: bad[part[6:], round(float(z_), 1), n] = round(float(hit), 3)
    return new, bad
if __name__ == '__main__':
    import route as R, sys; o = [r for r in json.load(open(f'{HERE}/routes/M.json')) if not str(r['tag']).startswith('joint')]; a, b = joints(o, R.run); print(len(a), 'joints', len(b), 'touch'); [print(k, v) for k, v in b.items()]; print(a[:3])
    if 'write' in sys.argv: R.write('M', o+a); print('written; lowest and highest y', [(q, min(p[1] for r in a if q in r['tag'] for p in r['pts']), max(p[1] for r in a if q in r['tag'] for p in r['pts'])) for q in ('fwd', 'aft')])
