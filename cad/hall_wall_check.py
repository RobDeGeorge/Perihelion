"""Pipes, ducts and trays that run inside a wall, roof or floor of the big halls (S-154 to S-157) in place of crossing it.   run: python hall_wall_check.py [letters]"""
import json, sys, csv
B = [r for r in json.load(open('routes/S_halls.json')) if r['tag'] and r['tag'][:2] in ('GW', 'HW', 'AW', 'EW', 'XW', 'OW', 'LW', 'FL', 'GR', 'HR', 'AR', 'ER', 'EF', 'XR', 'XF', 'PR', 'OR', 'LR', 'SR', 'NR') and not r['tag'].startswith('AW1')]
def bx(r):
    a, b = r['pts'][0], r['pts'][-1]; i = max(range(3), key=lambda i: abs(a[i]-b[i])); lo, hi = [min(p, q) for p, q in zip(a, b)], [max(p, q) for p, q in zip(a, b)]; w, h = r['w'], r['h']
    for j in range(3):
        if j != i: e = (h if j == 2 else w)/2; lo[j] -= e; hi[j] += e
    t = min(range(3), key=lambda j: hi[j]-lo[j]); return lo, hi, t
out = []
for L in (sys.argv[1] if len(sys.argv) > 1 else 'MPFET'):
    for r in json.load(open(f'routes/{L}.json')):
        s = r.get('d') or max(r.get('w', 0), r.get('h', 0))
        for a, b in zip(r['pts'], r['pts'][1:]):
            for q in B:
                lo, hi, t = bx(q); u0, u1 = 0., 1.
                for j in range(3):
                    d = b[j]-a[j]
                    if abs(d) < 1e-9:
                        if not lo[j]+.02 < a[j] < hi[j]-.02: u0 = 2.
                    else: p, v = sorted(((lo[j]-a[j])/d, (hi[j]-a[j])/d)); u0, u1 = max(u0, p), min(u1, v)
                if u1 > u0:
                    g = [abs(b[j]-a[j])*(u1-u0) for j in range(3)]; al = max(g[j] for j in range(3) if j != t)
                    if al > 1.: out.append((L, q['tag'], r['tag'], r['sys'], round(s, 3), round(al, 1), *(round(a[j]+(b[j]-a[j])*u0, 1) for j in range(3))))
if __name__ == '__main__':
    w = csv.writer(open('schedules/S_inside_walls.csv', 'w')); w.writerow(('set', 'in', 'tag', 'system', 'size_m', 'length_inside_m', 'x', 'y', 'z')); w.writerows(sorted(out)); print(len(out), 'inside;', sum(o[4] > .6 for o in out), 'over 0.6 m')
    import collections; [print(k, v) for k, v in sorted(collections.Counter((o[0], o[1], 'BIG' if o[4] > .6 else '') for o in out).items())]
