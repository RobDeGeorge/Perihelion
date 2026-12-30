"""Ways out of the big halls: cuts the doors listed in halls.WAYS and halls.REFUGES into a finished hall and builds the refuges.
A hall script calls fit() once, after everything else is modelled. Each door has its own axes: x to the right along the wall, y into the wall, z up."""
from hall_kit import *
import halls
ORANGE = (.82, .30, .05); DRED = (.6, .05, .03); NAVY = (.05, .09, .16); SEA = (.10, .34, .36); BLUE_T = (.10, .25, .55); PALE = (.70, .74, .76); WAYC = (.03, .30, .14); SOUTH = V((0, -1, 0)); VIEWS = {}
JOKES = ('SNACKS: ONE.  DISCUSS', 'BRING A BOOK', 'NO DRUM PRACTICE', 'THE CAT GOES FIRST', 'PUZZLE: ONE PIECE MISSING', 'NOT A MEETING ROOM', 'NOT A PHONE BOOTH', 'HUM QUIETLY', 'I SPY IS BANNED', 'ELBOWS IN')

def frame(p, n): n = V((*n, 0)); r = UP.cross(n); return M(((r.x, -n.x, 0, p[0]), (r.y, -n.y, 0, p[1]), (0, 0, 1, p[2]), (0, 0, 0, 1)))
def split(P, ax, v, sg):
    """parts of the polygon outside and inside the plane; inside is sg*(x-v) <= 0"""
    d = [sg*(p[ax]-v) for p in P]
    if max(d) <= 1e-6: return None, P
    if min(d) >= -1e-6: return P, None
    a, b = [], []
    for i, p in enumerate(P):
        q, e, f = P[(i+1) % len(P)], d[i], d[(i+1) % len(P)]
        if e >= 0: a.append(p)
        if e <= 0: b.append(p)
        if e*f < 0: m = p.lerp(q, e/(e-f)); a.append(m); b.append(m)
    return a, b
def carve(P, lo, hi):
    """polygon less a box: what is left, and the piece inside"""
    out = []
    for ax in range(3):
        for v, sg in ((lo[ax], -1), (hi[ax], 1)):
            a, P = split(P, ax, v, sg)
            if a and len(a) > 2: out.append(a)
            if not P or len(P) < 3: return out, None
    return out, P
def inside(s, T, lo, hi):
    """faces of a section that reach into a box: {index: (parts outside, part inside)}"""
    I = T.inverted(); r = {}; c = T @ ((V(lo)+V(hi))/2); far = (V(hi)-V(lo)).length/2
    for i, f in enumerate(s.f):
        w = [s.v[j] for j in f]
        if any(min(p[k] for p in w) > c[k]+far or max(p[k] for p in w) < c[k]-far for k in range(3)): continue
        P = [I @ p for p in w]
        if any(min(p[k] for p in P) >= hi[k] or max(p[k] for p in P) <= lo[k] for k in range(3)): continue
        o, q = carve(P, lo, hi)
        if q and (sum(((q[j]-q[0]).cross(q[j+1]-q[0]) for j in range(1, len(q)-1)), V()).length > 1e-4): r[i] = o, q
    return r
def cut(s, T, lo, hi):
    hit = inside(s, T, lo, hi)
    if not hit: return 0
    assert not any(i in s.uvs for i in hit), 'a screen stands in the doorway'
    keep = [i for i in range(len(s.f)) if i not in hit]; new = {j: k for k, j in enumerate(keep)}; f, m, c, sm = ([a[i] for i in keep] for a in (s.f, s.m, s.c, s.s)); s.uvs = {new[i]: u for i, u in s.uvs.items() if i in new}
    for i, (parts, _) in hit.items():
        for p in parts: b = len(s.v); s.v += [T @ q for q in p]; f.append(list(range(b, b+len(p)))); m.append(s.m[i]); c.append(s.c[i]); sm.append(False)
    s.f, s.m, s.c, s.s = f, m, c, sm; return len(hit)
def report(secs, T, lo, hi, what):
    for s in secs:
        h = inside(s, T, lo, hi)
        if h: q = [T.inverted() @ s.v[j] for i in h for j in s.f[i]]; print('  IN THE WAY', what, s.name, len(h), 'faces', [(round(max(min(p[k] for p in q), lo[k]), 2), round(min(max(p[k] for p in q), hi[k]), 2)) for k in range(3)])
def board(s, y, z, w, h, lines, bg):
    box(s, (0, y, z), (w, .08, h), PAINT, bg, .015)
    for t, size, dz, c in lines: text(s, t, min(size, .8*w/max(1, len(t))*1.45), (0, y-.052, z+dz), (1, 0, 0), UP, PAINT, c, 2)

def way(sh, words):
    """the hall's side of a door to the stairs; the door itself belongs to the corridor (build_corridors.py)"""
    for k in (-1, 1): solid(sh, (k*.93, -.4, 0), (k*1.12, -.01, 2.42), PAINT, YEL)
    solid(sh, (-1.12, -.4, 2.42), (1.12, -.01, 2.62), PAINT, YEL); board(sh, -.43, 2.98, 2.3, .6, [(words, .3, 0, WHT)], WAYC); box(sh, (0, -.42, 2.52), (1.5, .06, .08), GREEN)
def shelter(sh, room, wall, k, f, low=False):
    h = 3.1 if room == 8 else 1.7; d, z = 2.3, 2.5; t = .13;
    def b(x0, x1, y0, y1, z0, z1, m=HULL, c=ORANGE, hard=True): solid(sh, (x0, y0, z0), (x1, y1, z1), m, c, 0, hard)
    b(-h, -.55, .02, t, 0, z); b(.55, h, .02, t, 0, z); b(-.55, .55, .02, t, 2.1, z); b(-h, h, d-t, d, 0, z); b(-h, -h+t, t, d-t, 0, z); b(h-t, h, t, d-t, 0, z); b(-h-.04*(not wall), h+.04*(not wall), .02-.06*(not wall), d, z, z+.16, PAINT, WHT)
    b(-h+t, h-t, t, d-t, -.08, .03, FLOOR, STEEL); b(-.55, .55, -f, t, -.08, .025, FLOOR, STEEL)
    for e in (-1, 1): b(e*.55, e*.76, -f, .02, 0, 2.3, PAINT, WHT)
    b(-.55, .55, -f, .02, 2.1, 2.3, PAINT, WHT); b(.6, 1.6, t+.03, t+.12, .05, 2.1, PAINT, WHT); b(-.6, 1.65, t, t+.15, 2.12, 2.24, MECH, GUN, False); b(.72, .78, t+.12, t+.17, .9, 1.25, PAINT, DRED, False)      # the door slides behind the wall
    box(sh, (0, -f-.02, 2.2), (.8, .05, .08), GREEN); sh.mat(sh.M @ M.Translation((1.75, 0, -1.2))) if low else None; board(sh, -f-.03, 2.68, 1.7, .74, [('REFUGE', .34, .15, WHT), (f'{room} PEOPLE, 24 HOURS', .12, -.12, YEL), (JOKES[k % len(JOKES)], .1, -.27, YEL)], DRED); low and sh.mat(sh.M @ M.Translation((-1.75, 0, 1.2)))
    n = room; L = .63*n+.1; x0 = -h+t+.02 if n == 4 else -L/2; x1 = x0+L; b(x0, x1, d-.62, d-t, .38, .48, CLOTH, SEA); b(x0+.08, x1-.08, d-.56, d-t, 0, .38, PAINT, PALE); [box(sh, (x0+.05+.63*(i+.5), d-t-.04, .95), (.5, .08, .6), CLOTH, SEA, .03) for i in range(n)]
    for i in range(3 if n == 8 else 2): cyl(sh, (-h+t+.18, .36+.32*i, .03), (-h+t+.18, .36+.32*i, 1.45), .13, None, 14, PAINT, (BLUE_T, WHT)[i % 2])
    box(sh, (0, d/2, z-.03), (h*1.1, .3, .06), WHITE); text(sh, 'SIT DOWN.  SHUT DOOR', .11, (0, d-t-.01, 1.62), (1, 0, 0), UP, PAINT, WHT, 1); text(sh, 'HELP KNOWS WHERE YOU ARE', .09, (0, d-t-.01, 1.42), (1, 0, 0), UP, PAINT, WHT, 1)
def fit(hall, secs, SOCK, side=0):
    """secs: every section of the hall, the shell first. side: 1 or -1 where the hall is built once for each side"""
    sh, old = secs[0], [(s, s.M) for s in secs+[col]]; [s.mat(M()) for s, _ in old]; mine = lambda p: not side or p[0]*side > 0
    for i, (_, p, n, words) in enumerate(w for w in halls.WAYS if w[0] == hall and mine(w[1])):
        T = frame(p, n); c = [cut(s, T, (-1.0, -.5, .012), (1.0, .28, 2.6)) for s in (sh, col)]; print('way', i, p, 'faces cut', c); report(secs[1:], T, (-1.1, -1.6, .15), (1.1, .2, 2.6), f'way {i} {p}')
        report(secs[:1]+[col], T, (-.7, -1.6, .15), (.7, -.01, 2.0), f'way {i} {p}'); sh.mat(T); way(sh, words); sh.mat(M()); q = frame(p, n); VIEWS[f'w{i}'] = tuple(q @ V((-1.6, -5.5, 1.7))), tuple(q @ V((0, 0, 1.5))), 24
    for k, r in enumerate(halls.REFUGES):
        if r['hall'] != hall or not mine(r['p']) or (hall == 'sensor' and r['room'] == 8): continue      # those two are older than this file
        T = frame(r['p'], r['n']); h = 3.1 if r['room'] == 8 else 1.7; near = inside(sh, T, (-.75, -.62, .3), (.75, .3, 2.3)) if r['wall'] else {}; f = min(.62, max([.4]+[.04-q.y for _, P in near.values() for q in P])) if r['wall'] else .1; c = [cut(s, T, (-.75, -.62, .012), (.75, .3, 2.3)) for s in (sh, col)] if r['wall'] else []; what = f"refuge {k+1} {r['p']}"; print(what, 'faces cut', c)
        report(secs[1:], T, (-.8, -1.6, .15), (.8, .2, 2.3), what); report(secs[:1]+[col], T, (-.5, -1.6, .15), (.5, -.01, 2.0), what)
        if not r['wall']: report(secs+[col], T, (-h, 0, .1), (h, 2.3, 2.7), what+' body')
        low = any(inside(s, T, (-.85, -f-.3, 2.4), (.85, -f-.02, 3.05)) for s in secs)      # no height for the board over the door: it goes beside it
        sh.mat(T); shelter(sh, r['room'], r['wall'], k, f, low); sh.mat(M()); SOCK.append((f'Light_Room_Refuge{k+1}', T @ V((0, 1.1, 2.1)))); VIEWS[f'r{k+1}'] = tuple(T @ V((-1.4, -4.6, 1.7))), tuple(T @ V((0, .6, 1.45))), 22
    [s.mat(m) for s, m in old]; VIEWS.update({k: ((p[0]*(side or 1), *p[1:]), (t[0]*(side or 1), *t[1:]), f) for k, (p, t, f) in VIEWS.items()})
