"""Hangar deck 38: the inner walls at x = +-8 are pressure walls 0.9 m deep (strip |x| 8.0 to 8.9, y 186 to 248, z -60 to -42; A_hangar_wall_openings.csv).
usage: python hangar_sleeves.py     reads routes/*.json of M, P, F, E, T and writes schedules/S_hangar_wall_sleeves.csv for set S: one row for each place where a route goes through a wall
(set, tag, size mm, x, y, z of the middle of the sleeve). Prints what still runs inside the depth of a wall and what does not cross it square. Nothing is moved here: the generators of the sets do that."""
import os, json, csv, math
HERE = os.path.dirname(os.path.abspath(__file__)); X0, X1, Y0, Y1, Z0, Z1 = 8.0, 8.9, 186., 248., -60., -42.; CLEAR = 9.1
def rows():
    out, inside, skew = [], [], []
    for s in 'MPFET':
        f = f'{HERE}/routes/{s}.json'
        for r in json.load(open(f)) if os.path.exists(f) else []:
            d = r.get('d'); size = f'{round(d*1000)}' if d else f"{round(r['w']*1000)} x {round(r['h']*1000)}"; h = (d or max(r['w'], r['h']))/2
            for a, b in zip(r['pts'], r['pts'][1:]):
                for k in (1, -1):
                    xa, xb = k*a[0], k*b[0]; lo, hi = min(xa, xb), max(xa, xb)
                    if hi+h <= X0 or lo-h >= X1 or max(a[1], b[1]) < Y0 or min(a[1], b[1]) > Y1 or max(a[2], b[2]) < Z0 or min(a[2], b[2]) > Z1: continue
                    if lo <= X0 and hi >= X1:                                              # goes through the whole depth
                        t = ((X0+X1)/2-xa)/(xb-xa); p = [a[i]+t*(b[i]-a[i]) for i in range(3)]
                        if not (Y0 <= p[1] <= Y1 and Z0 <= p[2] <= Z1): continue
                        out.append([s, f"{r['tag']}, {r['sys']}", size, round(p[0], 2), round(p[1], 2), round(p[2], 2)])
                        if abs(b[1]-a[1]) > .02 or abs(b[2]-a[2]) > .02: skew.append((s, r['tag'], round(math.degrees(math.atan2(math.hypot(b[1]-a[1], b[2]-a[2]), abs(b[0]-a[0]))), 1)))
                    else: inside.append((s, r['tag'], r['sys'], size, [round(v, 2) for v in a], [round(v, 2) for v in b]))
    return sorted(out), inside, skew
if __name__ == '__main__':
    out, inside, skew = rows()
    with open(f'{HERE}/schedules/S_hangar_wall_sleeves.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['set', 'tag', 'size mm', 'x', 'y', 'z']); w.writerows(out)
    print(len(out), 'sleeves', {s: sum(r[0] == s for r in out) for s in 'MPFET'}); print(len(inside), 'pieces still inside a wall or ending in it'); [print('  ', *q) for q in inside]; print(len(skew), 'not square'); [print('  ', *q) for q in skew]
