"""Ways out of the big halls: cuts the doors listed in halls.WAYS and halls.REFUGES into a finished hall and builds the refuges.
A hall script calls fit() once, after everything else is modelled. Each door has its own axes: x to the right along the wall, y into the wall, z up."""
from hall_kit import *
from carve import *
import halls
ORANGE = (.82, .30, .05); DRED = (.6, .05, .03); NAVY = (.05, .09, .16); SEA = (.10, .34, .36); BLUE_T = (.10, .25, .55); PALE = (.70, .74, .76); WAYC = (.03, .30, .14); SOUTH = V((0, -1, 0)); VIEWS = {}
JOKES = ('SNACKS: ONE.  DISCUSS', 'BRING A BOOK', 'NO DRUM PRACTICE', 'THE CAT GOES FIRST', 'PUZZLE: ONE PIECE MISSING', 'NOT A MEETING ROOM', 'NOT A PHONE BOOTH', 'HUM QUIETLY', 'I SPY IS BANNED', 'ELBOWS IN')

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
def lined(s):
    """a cabin in the coolant cistern (S-133, A-296): 0.4 m of brick on every side and the roof, a sill 0.4 m over the hall's floor with a step on either side, and a lined cover that shuts over the door after everybody is counted. The hall's floor is 0.2 m under the cabin's"""
    B = (.52, .43, .30); D = (.34, .17, .10); q = lambda x0, x1, y0, y1, z0, z1, m=HULL, c=B, hard=True, ch=0: solid(s, (x0, y0, z0), (x1, y1, z1), m, c, ch, hard)
    for e in (-1, 1): q(min(e*.76, e*2.1), max(e*.76, e*2.1), -.4, .02, -.2, 2.9); q(min(e*1.7, e*2.1), max(e*1.7, e*2.1), .02, 2.7, -.2, 2.9)
    q(-.76, .76, -.4, .02, 2.3, 2.9); q(-1.7, 1.7, 2.3, 2.7, -.2, 2.9); q(-1.7, 1.7, .02, 2.3, 2.66, 2.9); q(-2.14, 2.14, -.44, 2.7, 2.9, 2.98, PAINT, WHT)
    q(-.55, .55, -.4, .13, -.2, .2, HULL, D); q(-.75, .75, -.72, -.4, -.2, 0., HULL, D); box(s, (0, -.69, .004), (1.46, .06, .012), PAINT, YEL); box(s, (0, -.37, .204), (1.08, .06, .012), PAINT, YEL); q(-.55, .55, .13, .43, -.2, 0.10, MECH, STEEL)
    for z in (.45, 1.75): box(s, (.86, -.47, z), (.22, .12, .14), HULL, GUN, .01); cyl(s, (.80, -.50, z-.13), (.80, -.50, z+.13), .05, None, 12, MECH, STEEL)
    q(.90, 2.10, -.90, -.50, .06, 2.16, HULL, B, True, .03); box(s, (1.5, -.47, 1.11), (1.2, .06, 2.1), HULL, (.42, .10, .05)); cyl(s, (1.5, -.90, 1.1), (1.5, -.97, 1.1), .03, None, 10, MECH, STEEL); P = [V((1.5+.19*math.cos(a*math.pi/8), -.97, 1.1+.19*math.sin(a*math.pi/8))) for a in range(17)]; [cyl(s, a, b, .015, None, 6, PAINT, YEL) for a, b in zip(P, P[1:])]; cyl(s, P[0], P[8], .011, None, 5, PAINT, YEL)
    text(s, 'COVER.  SHUTS WHEN ALL ARE IN', .062, (1.5, -.906, 1.72), (1, 0, 0), UP, PAINT, BLK, 1); text(s, 'OPENS FROM INSIDE BY HAND', .062, (1.5, -.906, 1.60), (1, 0, 0), UP, PAINT, DRED, 1); text(s, 'LINED LIKE A GOOD OVEN.  YOU ARE OUTSIDE THE OVEN', .038, (1.5, -.906, .62), (1, 0, 0), UP, PAINT, BLK, 1)
def fit(hall, secs, SOCK, side=0):
    """secs: every section of the hall, the shell first. side: 1 or -1 where the hall is built once for each side"""
    sh, old = secs[0], [(s, s.M) for s in secs+[col]]; [s.mat(M()) for s, _ in old]; mine = lambda p: not side or p[0]*side > 0
    for i, (_, p, n, words) in enumerate(w for w in halls.WAYS if w[0] == hall and mine(w[1])):
        T = frame(p, n); c = [cut(s, T, (-1.0, -.5, .012), (1.0, .28, 2.6)) for s in (sh, col)]; print('way', i, p, 'faces cut', c); report(secs[1:], T, (-1.1, -1.6, .15), (1.1, .2, 2.6), f'way {i} {p}')
        report(secs[:1]+[col], T, (-.7, -1.6, .15), (.7, -.01, 2.0), f'way {i} {p}'); sh.mat(T); way(sh, words); sh.mat(M()); q = frame(p, n); VIEWS[f'w{i}'] = tuple(q @ V((-1.6, -5.5, 1.7))), tuple(q @ V((0, 0, 1.5))), 24
    for k, r in enumerate(halls.REFUGES):
        if r['hall'] != hall or r.get('gone') or not mine(r['p']) or (hall == 'sensor' and r['room'] == 8): continue      # those two are older than this file
        T = frame(r['p'], r['n']); h = 3.1 if r['room'] == 8 else 1.7; near = inside(sh, T, (-.75, -.62, .3), (.75, .3, 2.3)) if r['wall'] else {}; f = min(.62, max([.4]+[.04-q.y for _, P in near.values() for q in P])) if r['wall'] else .4 if hall == 'cistern' else .1; c = [cut(s, T, (-.75, -.62, .012), (.75, .3, 2.3)) for s in (sh, col)] if r['wall'] else []; what = f"refuge {k+1} {r['p']}"; print(what, 'faces cut', c)
        report(secs[1:], T, (-.8, -1.6, .15), (.8, .2, 2.3), what); report(secs[:1]+[col], T, (-.5, -1.6, .15), (.5, -.01, 2.0), what)
        if not r['wall']: report(secs+[col], T, (-h, 0, .1), (h, 2.3, 2.7), what+' body')
        low = any(inside(s, T, (-.85, -f-.3, 2.4), (.85, -f-.02, 3.05)) for s in secs)      # no height for the board over the door: it goes beside it
        sh.mat(T); shelter(sh, r['room'], r['wall'], k, f, low); hall == 'cistern' and lined(sh); sh.mat(M()); SOCK.append((f'Light_Niche_Refuge{k+1}', T @ V((0, 1.1, 2.1)))); VIEWS[f'r{k+1}'] = tuple(T @ V((-1.4, -4.6, 1.7))), tuple(T @ V((0, .6, 1.45))), 22
    [s.mat(m) for s, m in old]; VIEWS.update({k: ((p[0]*(side or 1), *p[1:]), (t[0]*(side or 1), *t[1:]), f) for k, (p, t, f) in VIEWS.items()})
