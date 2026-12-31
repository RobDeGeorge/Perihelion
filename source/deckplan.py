"""The deck plan: single source of truth for rooms and windows.
Every exterior window belongs to a room recorded here, and every room is a real, non-overlapping space behind the wall.
Change the tables below and rebuild: the shell's windows and deck_plan.json/.csv follow.

Deck number n has its floor at height 92-4n (deck 1 = bridge at 88, deck 38 = hangar at -60). Rooms sit in a ring along the
outer wall; the space inside the ring on each deck is corridor, lifts and services, and has no windows."""
from kit import *
import json, random as _r
RWIN = 16
MOD = 4.8; PITCH = 1.6; DEPTH = 6.; SKIN = .6          # room width module, window spacing, room depth, wall thickness
WW, SILL, HEAD = .9, 1.25, 2.6                       # window width, sill and head above the floor
# type: (width in modules, windows). Same type = same interior template, so a type is modelled once and reused.
TYPES = {'Crew cabin': (2, 4), 'Officer cabin': (3, 6), 'Senior cabin': (4, 9), 'Mess hall': (7, 19), 'Galley': (3, 3), 'Lounge': (5, 13), 'Gym': (5, 10), 'Medbay': (5, 8), 'Laboratory': (4, 7),
         'Hydroponics': (6, 16), 'Office': (3, 5), 'Briefing room': (4, 8), 'Operations room': (5, 11), 'Computer room': (4, 2), 'Stores': (2, 1), 'Workshop': (5, 6), 'First aid': (5, 6), 'Suit store': (5, 6), 'EVA prep': (4, 5), 'Escape pods': (4, 4), 'Reactor control': (6, 14), 'Machinery room': (5, 3), 'Observation room': (6, 17), 'Pilot cabin': (2, 4)}
from inner import SIZE as CORE                          # rooms inside the ring, without windows (inner.py)
MODELLED = {'Crew cabin', 'Mess hall', 'Reactor control', 'Medbay', 'Hydroponics', 'Lounge', 'Machinery room', 'Gym', 'Office', 'Workshop', 'First aid', 'Suit store', 'Galley', 'Observation room', 'Stores', 'Escape pods', 'EVA prep', 'Laboratory', 'Computer room', 'Pilot cabin', 'Officer cabin', 'Briefing room', 'Operations room', 'Senior cabin', *CORE}                              # types with a furnished interior (build_rooms.py, build_room.py); their corridor doors open
# rooms in order along each wall, repeated until the wall is full
DECKS = {'T': {40: ['Stores', 'Workshop'], 44: ['Mess hall', 'Galley', 'Lounge', 'Stores'], 48: ['Crew cabin']*4+['Stores'], 52: ['Medbay', 'Laboratory', 'Crew cabin', 'Crew cabin', 'Stores'],
               56: ['Hydroponics', 'Laboratory', 'Office'], 60: ['Crew cabin']*4+['Lounge'], 64: ['Officer cabin', 'Officer cabin', 'Gym'], 68: ['Office', 'Briefing room', 'Computer room'],
               72: ['Senior cabin', 'Officer cabin'], 76: ['Observation room', 'Briefing room'], 80: ['Operations room', 'Computer room', 'Office']},
         'E': {0: ['EVA prep', 'Escape pods', 'Crew cabin', 'Crew cabin', 'Stores'], -4: ['Workshop', 'Stores', 'Machinery room', 'Escape pods']},
         'H': {-44: ['Office', 'Stores'], -48: ['Pilot cabin']*3+['Stores'], -52: ['Lounge', 'Briefing room']},
         'R': {68: ['Machinery room', 'Workshop', 'Stores'], 72: ['Reactor control', 'Computer room', 'Machinery room'], 76: ['Crew cabin', 'Crew cabin', 'Office'], 80: ['Machinery room', 'Observation room']}}
# rooms that became escape pod rooms. Written as a list by id, so that no other room moves or changes its number
SWAP = {*(f'24E{s}{i}' for s in 'SP' for i in ('03', '05', '08', '10')), '06TS02', '06TP02', '36HF01',      # forward: workshops and bow machinery rooms on deck 24, two briefing rooms on deck 6, a lounge above the hangar
        '06RS04', '06RS07', '06RP04', '06RP07', '03RS01'}                                                 # aft: the four empty generator rooms on deck 6, one machinery room on deck 3 above the cabins
BECAME = {'06RS08': 'First aid', '06RP08': 'Suit store'}      # two workshops aft, same size and windows
AREA = {'T': 'Command tower', 'E': 'Equator gallery', 'H': 'Hangar block', 'R': 'Reactor housing', 'B': 'Bridge'}
ROOMS = []; _n = {}
deck_no = lambda z: round((92-z)/4)
def _edge(a, b, z):
    a, b = V(a), V(b); t = max(0, min(1, (z-a.z)/(b.z-a.z))); return a.lerp(b, t)

def window_wall(s, p, area, side, rev=False, turn=(0, 0), blocked=lambda q: False, col=OFF, skip=lambda q: False, gap=0.):
    """p: bottom-left, bottom-right, top-right, top-left seen from outside. Draws the wall and, for each deck in the plan, its rooms' windows.
    gap: half-width kept free of rooms in the middle of the wall (for stairs).
    turn: exterior angle (deg) to the neighbouring walls, used to keep corner rooms from overlapping."""
    p = [V(q) for q in p]; zlo, zhi = min(p[0].z, p[1].z), max(p[2].z, p[3].z); L = lambda z: _edge(p[0], p[3], z); Rr = lambda z: _edge(p[1], p[2], z)
    e = p[1]-p[0]+p[2]-p[3]; e.z = 0; e.normalize(); out = e.cross(V((0, 0, 1))); O = (p[0]+p[1])/2
    zs = [max(p[0].z, p[1].z)]+[z for z in range(-200, 200, 4) if max(p[0].z, p[1].z) < z < min(p[2].z, p[3].z)]+[min(p[2].z, p[3].z)]
    def at(u, z, d=0.): l, r = L(z), Rr(z); k = (u-(l-O).dot(e))/max(1e-6, (r-l).dot(e)); return l.lerp(r, k)+nrm*d
    m = (p[1]-p[0]).cross(p[3]-p[0]).normalized(); nrm = m; wall = dict(s=s, M=s.M.copy(), p=p, L=L, R=Rr, zs=zs, at=at, e=e, out=out, O=O, nrm=nrm, col=col, wins={}, blocked=blocked, skip=skip, zlo=zlo, zhi=zhi, area=area); WALLS.append(wall)      # drawn by draw_walls once every room is known
    def fill(u0, u1, z, seq):
        n = int((u1-u0)/MOD)
        if n < 2: return
        u0 += (u1-u0-n*MOD)/2; k = 0; i = 0
        while k < n:
            kind = seq[i % len(seq)]; i += 1; w = TYPES[kind][0]
            if w > n-k: kind = next((t for t in ('Office' if area != 'H' else 'Office', 'Stores') if TYPES[t][0] <= n-k), None); w = TYPES[kind][0] if kind else 0
            if not kind: break
            key = f'{deck_no(z):02d}{area}{side}'; trim = 0.
            if f'{key}{_n.get(key, 0)+1:02d}' in SWAP: kind = 'Escape pods'; trim = (w-TYPES[kind][0])*MOD/2; assert trim >= 0, key      # a pod room is 4 modules wide; what is left of a wider room is locker space at both ends
            kind = BECAME.get(f'{key}{_n.get(key, 0)+1:02d}', kind)
            a, b = (u1-(u1-u0-n*MOD)-(k+w)*MOD, u1-(u1-u0-n*MOD)-k*MOD) if rev else (u0+k*MOD, u0+(k+w)*MOD); k += w; a += trim; b -= trim
            if any(skip(at(lerp(a, b, q/8), z+2)) for q in range(9)): continue
            nw = TYPES[kind][1]; slots = round((b-a)/PITCH)
            # windows sit on a 1.6 m grid, grouped about the middle of the room, never on a party wall
            c = [a+PITCH*(q+.5) for q in range(slots)]; c = sorted(c, key=lambda q: abs(q-(a+b)/2))[:min(nw, slots)]; wins = []
            for q in sorted(c):
                pts = [at(q-WW/2, z+SILL), at(q+WW/2, z+SILL), at(q+WW/2, z+HEAD), at(q-WW/2, z+HEAD)]; mid = sum(pts, V())/4
                if any(blocked(x) for x in pts): continue
                wins.append((q, mid))
            if not wins: continue                              # nothing visible from outside: not an outer room
            inner = min((at((a+b)/2, zz)-O).dot(out) for zz in (z, z+3.4))-SKIN; g = lambda u, d: O+e*(u-0)+out*(inner-d)
            fp, claim = ([s.M @ V((*g(u, d).xy, z)) for u, d in ((a-t+.15, 0), (b+t-.15, 0), (b+t-.15, DEPTH), (a-t+.15, DEPTH))] for t in (0, trim))
            _n[key] = _n.get(key, 0)+1; rid = f'{key}{_n[key]:02d}'; rg = _r.Random(rid); lit = rg.random() < .7; tone = rg.choice((0, 0, 0, 1))
            ROOMS.append(dict(id=rid, type=kind, area=AREA[area], deck=deck_no(z), floor=z, side={'S': 'starboard', 'P': 'port', 'F': 'forward', 'A': 'aft'}[side], width=round(b-a-.3, 2), depth=DEPTH, height=3.4, fp=fp, claim=claim, wins=[s.M @ m_ for _, m_ in wins], status='modelled' if kind in MODELLED else 'to model'))
            if kind == 'Escape pods':
                r_ = 1 if BAYSIDE(s, e, out) > 0 else -1           # pods are numbered from the left as seen inside
                BAYS.append((s.M @ at((a+b)/2, z), (s.M.to_3x3() @ e).normalized(), (s.M.to_3x3() @ out).normalized(), z, ())); [pod_port(s, at((a+b)/2+k_*q, z+1.30), e, nrm, n_) for n_, (k_, q) in enumerate(((-r_, 7.7), (-r_, 4.7), (r_, 4.7), (r_, 7.7)))]
            if kind == 'EVA prep':
                r_ = 1 if BAYSIDE(s, e, out) > 0 else -1; AIRLOCKS.append(rid); air_port(s, at((a+b)/2+r_*7.40, z), e, nrm, len(AIRLOCKS)); BAYS.append((s.M @ at((a+b)/2, z), (s.M.to_3x3() @ e).normalized(), (s.M.to_3x3() @ out).normalized(), z, (r_*7.40,)))
            wall['wins'].setdefault(z, []).append((rid, [q for q, _ in wins], lit, tone, rg))
    for z, seq in DECKS[area].items():
        if z < zlo-.5 or z+4 > zhi+.6: continue
        ends = [((L(q)-O).dot(e), (Rr(q)-O).dot(e)) for q in (z+.1, min(z+3.9, zhi))]
        u0 = max(q[0] for q in ends)+(DEPTH+SKIN)*math.tan(math.radians(turn[0]/2))+.3; u1 = min(q[1] for q in ends)-(DEPTH+SKIN)*math.tan(math.radians(turn[1]/2))-.3
        for u0, u1 in ([(u0, -gap), (gap, u1)] if gap else [(u0, u1)]): fill(u0, u1, z, seq)
PAINTED = HULL
WALLS = []; GLASS_AT = {}; EDGE = .5; STRIP_W = .32      # no window nearer than EDGE to a bend in the wall; half width of the strip that closes the joint there
def flush(w, side):
    """does this wall run straight on into the next one? (under 2 degrees)"""
    f = w['M'] @ w[side](w['zlo']); return any(v is not w and (v['M'] @ v['LR'[side == 'L']](v['zlo'])-f).length < .05 and (v['M'].to_3x3() @ v['e']).angle(w['M'].to_3x3() @ w['e']) < math.radians(2) for v in WALLS if (v['M'].determinant() < 0) == (w['M'].determinant() < 0))
def margin(w, q, z):
    """distance from a window to the nearest end of its wall, at the sill and at the head: the ends lean"""
    if 'ease' not in w: w['ease'] = [EDGE+.02 if flush(w, k) else 0 for k in 'LR']
    return min(min(q-WW/2-(w['L'](z+h)-w['O']).dot(w['e'])+w['ease'][0], (w['R'](z+h)-w['O']).dot(w['e'])-q-WW/2+w['ease'][1]) for h in (SILL, HEAD))
def gores(w):
    """texture of a wall: a whole number of bays from bend to bend at every height, like the gores of a nose cone, so there is a joint on each bend and the pattern runs on round it. Heights are true, a joint at every deck"""
    I = w['M'].inverted(); O, e, L, R = w['O'], w['e'], w['L'], w['R']; zm = (w['zlo']+w['zhi'])/2; n = max(1, round((R(zm)-L(zm)).dot(e)/MOD))
    def at(p): q = I @ p; l, r = (L(q.z)-O).dot(e), (R(q.z)-O).dot(e); return ((q-O).dot(e)-l)/max(1e-6, r-l)*n/16, p.z/64
    return at
RIM = .25; CLEAR = WW/2+.16+.12                       # how far the row of window cut-outs reaches past sill and head; nearest a joint may come to the middle of a window
def ends(w, z): return (w['L'](z)-w['O']).dot(w['e']), (w['R'](z)-w['O']).dot(w['e'])
def bays(w): l, r = ends(w, (w['zlo']+w['zhi'])/2); return max(1, round((r-l)/MOD))
def joints(w, z, us, a, b):
    """panel joints of one deck of a wall, each a function of height: on the gores of the whole wall where those are clear of the windows, or beside them; along a row of windows upright in the gap between two; else left out and the panel is wider"""
    n = bays(w); H = (a, z+SILL, z+HEAD, b); J = []; end = [[ends(w, h)[k] for h in H] for k in (0, 1)]
    def slant(t): return lambda h: (lambda l, r: l+(r-l)*t)(*ends(w, h))
    def fits(f, gap=2.):
        x = [f(h) for h in H]; last = [J[-1](h) for h in H] if J else end[0]
        return all(min(x[1:3])-q >= CLEAR or q-max(x[1:3]) >= CLEAR for q in us) and all(p-l > (gap if J else .5) for p, l in zip(x, last)) and all(r-p > .5 for p, r in zip(x, end[1]))
    for k in range(1, n):
        m = slant(k/n)(z+2); f = [slant((k+s*d*.03)/n) for d in range(11) for s in (1, -1)]+[lambda h, u=u: u for u in sorted((q+s*PITCH/2 for q in us for s in (-1, 1)), key=lambda u: abs(u-m)) if abs(u-m) < .6*MOD]
        f = next((g for g in f if fits(g)), None)
        if f: J.append(f)
    return J
def draw_deck(w, col, z, us, a, b):
    """one deck of a wall: panels a deck high with the windows cut out of them"""
    s, at, e, O = w['s'], w['at'], w['e'], w['O']; J = joints(w, z, us, a, b); K = [lambda h: ends(w, h)[0], *J, lambda h: ends(w, h)[1]]; lo, hi = z+SILL, z+HEAD; bl, bh = max(a, lo-RIM), min(b, hi+RIM); I = w['M'].inverted()
    def put(A, B, h0, h1, i):
        def tex(p): q = I @ p; l, r = K[i](q.z), K[i+1](q.z); return (i+((q-O).dot(e)-l)/max(1e-6, r-l))/16, p.z/64
        s.face([at(A(h0), h0), at(B(h0), h0), at(B(h1), h1), at(A(h1), h1)], WIN, Skin(col, tex))
    for i, (A, B) in enumerate(zip(K, K[1:])):
        m = z+(SILL+HEAD)/2; x0, x1 = A(m), B(m)
        for h0, h1 in ((a, bl), (bh, b)):
            if h1 > h0+.01: put(A, B, h0, h1, i)
        for q in (q for q in us if x0 < q < x1): C, D = (lambda h, u=q+g*WW/2: u for g in (-1, 1)); put(A, C, bl, bh, i); put(C, D, bl, lo, i); put(C, D, hi, bh, i); A = D
        put(A, B, bl, bh, i)
    m = z+2; BELTS.append((min((abs(f(h)-q)-WW/2-.16 for f in J for q in us for h in (lo, hi)), default=9), max(g(m)-f(m) for f, g in zip(K, K[1:])), len(J), bays(w)-1))
BELTS = []
def closeouts():
    """a strip bent over the joint where two walls meet, one length per deck"""
    E = [(w, *(w['M'] @ f(z) for z in (w['zlo'], w['zhi'])), sg) for w in WALLS for f, sg in ((w['L'], 1), (w['R'], -1))]; n = 0
    for i, (w, a, b, sg) in enumerate(E):
        for v, c, d, sh in E[i+1:]:
            if sg == sh or (a-c).length > .05 or (b-d).length > .05: continue
            m = [x['M'].to_3x3() for x in (w, v)]; N = [(m[k] @ x['nrm']).normalized()*(-1 if m[k].determinant() < 0 else 1) for k, x in enumerate((w, v))]; ax = (b-a).normalized(); s = w['s']; s.mat(M())
            if N[0].angle(N[1]) < math.radians(2): continue
            N = [k if k.dot(m[j] @ (w, v)[j]['out']) > 0 else -k for j, k in enumerate(N)]; F = [(N[j].cross(ax)).normalized() for j in (0, 1)]; F = [f if f.dot(m[j] @ (w, v)[j]['e'])*(sg, sh)[j] > 0 else -f for j, f in enumerate(F)]
            n += 1; tip = (N[0]+N[1])/(1+N[0].dot(N[1]))*.09; k = max(1, round((b.z-a.z)/4)); at = lambda p, a=a, f=F[0]: ((.4+(p-a).dot(f)/MOD)/24, p.z/4/24); col = Skin(shade(w['col'], .9), at)
            def quad(q, nn): s.face(q if (q[1]-q[0]).cross(q[3]-q[0]).dot(nn) > 0 else q[::-1], HULL, col)
            for j in range(k):
                p, q = a.lerp(b, j/k), a.lerp(b, (j+1)/k)
                for f, nn in zip(F, N): g, h = f*STRIP_W, nn*.09; quad([p+tip, p+g+h, q+g+h, q+tip], nn); quad([p+g+h, p+g, q+g, q+g+h], f)
    print('PLAN bends closed out', n)
# GLASS_AT: room id -> the four corners of every window, in ship space, for build_shells.py
def shaped_windows(r):
    """windows in every wall of a corner room that lies along the hull -> how many"""
    fp = [q.xy for q in r['fp']]; z = r['floor']; r['reveals'] = []; rg = _r.Random(r['id']); lit = rg.random() < .7; tone = rg.choice((0, 0, 0, 1))
    for w in WALLS:
        if z < w['zlo']-.5 or z+4 > w['zhi']+.6: continue
        m3 = w['M'].to_3x3(); O, e, out = (w['M'] @ w['O']).xy, (m3 @ w['e']).xy.normalized(), (m3 @ w['out']).xy.normalized(); inner = min((w['M'] @ w['at'](0, q)).xy.dot(out) for q in (z, z+3.4))-SKIN
        for a, b in zip(fp, fp[1:]+fp[:1]):
            L = (b-a).length
            if L < 2.2 or abs((b-a).normalized().dot(e)) < .9995 or abs(((a+b)/2).dot(out)-inner) > .12: continue
            u0, u1 = sorted(((a-O).dot(e), (b-O).dot(e)))
            if u1 < (w['L'](z)-w['O']).dot(w['e']) or u0 > (w['R'](z)-w['O']).dot(w['e']): continue
            n = int((L-1.9)/PITCH+1e-6)+1; got = []
            for k in range(n):
                q = (u0+u1)/2+(k-(n-1)/2)*PITCH; pts = [w['at'](q+i*WW/2, z+h) for i in (-1, 1) for h in (SILL, HEAD)]
                if margin(w, q, z) < EDGE or any(w['blocked'](x) for x in pts) or w['skip'](w['at'](q, z+2)): continue
                got.append(q); r['wins'].append(w['M'] @ (sum(pts, V())/4)); r['reveals'].append((V((*(O+e*q+out*(inner-O.dot(out))), z)), V((*e, 0)), V((*out, 0))))
            if got: w['wins'].setdefault(z, []).append((r['id'], got, lit, tone, rg))
    return len(r['wins'])
def draw_walls():
    """the plating between the windows, the window frames, and one pane object per room (`Pane_<room id>`): hide it once the room behind is loaded and you look straight in"""
    panes = {}
    for w in WALLS:
        s, at, L, Rr, zs, col, p = (w[k] for k in ('s', 'at', 'L', 'R', 'zs', 'col', 'p')); col = Skin(col, gores(w)); s.mat(w['M']); nc = 1 if LOD == 2 else 6; e, O = w['e'], w['O']
        def strip(a, b, n=nc):
            la, ra, lb, rb = L(a), Rr(a), L(b), Rr(b)
            for i in range(n): s.face([la.lerp(ra, i/n), la.lerp(ra, (i+1)/n), lb.lerp(rb, (i+1)/n), lb.lerp(rb, i/n)], WIN, col)
        if abs(p[0].z-p[1].z) > .01: s.face([p[0], p[1], Rr(zs[0]), L(zs[0])], WIN, col)
        for a, b in zip(zs, zs[1:]):
            row = [(z, r) for z, r in w['wins'].items() if a-.6 <= z < b and z+HEAD < b+.01 and z+SILL > a-.01]
            if LOD or not row: strip(a, b); continue
            z = row[0][0]; us = sorted(q for r in row[0][1] for q in r[1]); draw_deck(w, col, z, us, a, b)
        for z, rows in w['wins'].items():
            for rid, us, lit, tone, rg in rows:
                if LOD == 0:
                    if rid not in panes: panes[rid] = Sec(f'Pane_{rid}')
                    g = panes[rid]; g.mat(w['M'])
                else: g = s
                def pane(x0, x1, d, cell):
                    g.face([at(x0, z+SILL, d), at(x1, z+SILL, d), at(x1, z+HEAD, d), at(x0, z+HEAD, d)], RWIN, OFF); g.uvs[len(g.f)-1] = [((cell+x)/8, y) for x, y in ((.06, .06), (.94, .06), (.94, .94), (.06, .94))]
                cell = lambda: (6+rg.randrange(2)) if not lit or rg.random() < .08 else (4+rg.randrange(2) if tone else rg.randrange(4))
                if LOD == 2: pane(us[0]-WW/2, us[-1]+WW/2, .1, (7 if not lit else 5 if tone else 1)); continue
                for q in us:
                    if LOD == 0: GLASS_AT.setdefault(rid, []).append([w['M'] @ at(q+i*WW/2, z+h, -.08) for i, h in ((-1, SILL), (1, SILL), (1, HEAD), (-1, HEAD))])
                    pane(q-WW/2, q+WW/2, .03 if LOD == 0 else .09, cell())
                    if LOD: continue
                    c = lambda k, d: [at(q-k-WW/2, z+SILL-k, d), at(q+k+WW/2, z+SILL-k, d), at(q+k+WW/2, z+HEAD+k, d), at(q-k-WW/2, z+HEAD+k, d)]; A, B, C, D = c(.16, 0.), c(.16, .06), c(0., .06), c(0., -.08)
                    for P, Q in ((A, B), (B, C), (C, D)): [s.face([P[i], P[(i+1) % 4], Q[(i+1) % 4], Q[i]], PAINTED, DARK) for i in range(4)]      # raised frame and the reveal behind it
        s.mat(M())
    if LOD < 2: closeouts()
    if BELTS: print('PLAN decks with windows', len(BELTS), 'nearest joint to a window frame', round(min(b[0] for b in BELTS), 2), 'm, widest panel', round(max(b[1] for b in BELTS), 1), 'm, joints', sum(b[2] for b in BELTS), 'of', sum(b[3] for b in BELTS)); assert min(b[0] for b in BELTS) > .1, 'a joint runs into a window'

BAYSIDE = lambda s, e, out: (s.M.to_3x3() @ out).cross(V((0, 0, 1))).dot(s.M.to_3x3() @ e)
AIRLOCKS = []
BAYS = []                                              # escape pod and EVA rooms: middle of the outer wall at the floor, direction along it, outward, floor height, places of the airlocks along the wall
PODS = []                                              # outer end of every pod: middle of the cap and the way out, in ship space
def pod_port(s, c, e, n, k):
    """outside end of one escape pod (see pods.py): hazard ring, bolts and an orange nose cap with a porthole. c = centre on the hull, e along it, n outward.
    Pods lie level. In a wall that leans, the ring sits on the end of a level tube, as far out as the lean needs"""
    lean = 1.42*abs(n.z)/math.hypot(n.x, n.y); n = V((n.x, n.y, 0)).normalized(); c = c+n*lean; back = -2*lean-.05 if lean > .02 else 0.; PODS.append((s.M @ c, (s.M.to_3x3() @ n).normalized()))
    up = n.cross(e) if n.cross(e).z > 0 else e.cross(n); P = lambda r, t, d: c+(e*math.cos(t)+up*math.sin(t))*r+n*d; N = (24, 16, 10)[LOD]; T = [2*math.pi*i/N for i in range(N+1)]; ccw = e.cross(up).dot(n) > 0
    def turn(prof, col, m_=IRISM):
        for (r0, d0), (r1, d1) in zip(prof, prof[1:]):
            for i, (t, u) in enumerate(zip(T, T[1:])):
                q = [P(r0, t, d0), P(r0, u, d0), P(r1, u, d1), P(r1, t, d1)] if r1 > 1e-6 else [P(r0, t, d0), P(r0, u, d0), P(0, 0, d1)]; s.face(q if ccw else q[::-1], m_, col[i % len(col)], len(col) == 1)
    BK = (.03, .03, .035); Y = (.95, .60, .05); OR = (.95, .26, .03); CR = (.85, .80, .68)
    if LOD == 2: turn([(1.25, back or .05), (1.25, .25), (0, .45)], (OR,)); return
    turn([(1.42, back), (1.42, .14)], (GREY,)); turn([(1.42, .14), (1.18, .14)], (Y, BK) if LOD else (Y, Y, BK, BK)); turn([(1.18, .14), (1.15, .06)], (BK,)); turn([(1.15, .06), (1.08, .06)], (OFF,), BAY); turn([(1.08, .06), (1.06, .30), (.94, .46), (.62, .58), (.60, .56)], (OR,)); turn([(.60, .56), (0, .57)], (CR,))
    disc_ = lambda o, r, d, m_, col, n_=16: s.face([o+(e*math.cos(t)+up*math.sin(t))*r+n*d for t in [2*math.pi*i/n_ for i in range(n_)]][::1 if ccw else -1], m_, col)
    o = c+up*.50; q = o-c; disc_(o-up*.16, .24, .585, IRISM, BK); b = len(s.f); disc_(o-up*.16, .17, .600, RWIN, OFF, 12); s.uvs[b] = [((1+.5+.40*math.cos(2*math.pi*i/12))/8, .5+.40*math.sin(2*math.pi*i/12)) for i in range(12)][::1 if ccw else -1]
    if LOD: return
    for i in range(6): p = P(1.30, math.pi*(i+.5)/3, .13); cyl(s, p, p+n*.06, .05, None, 5, MECH, GUN)
    for i in range(4): t = math.pi*(i+.5)/2; w = P(.90, t, .44); cyl(s, w, w+n*.10+(w-c-n*.44)*.10, .07, .10, 6, MECH, GUN)       # small steering jets
    hull_text(s, str(k+1), .44, c-up*.20+n*.585, e, up, n)
def hull_text(s, txt, size, o, e, up, n, col=(.03, .03, .035)):
    import bpy
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = cu.align_y = 'CENTER'; cu.resolution_u = 1; ob = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); flip = s.M.determinant() < 0
    r = (e if e.cross(up).dot(n) > 0 else -e)*(-1 if flip else 1)
    for p in me.polygons: s.face([o+r*me.vertices[i].co.x+up*me.vertices[i].co.y for i in p.vertices][::-1 if flip else 1], IRISM, col)
    bpy.data.objects.remove(ob)
def air_port(s, c, e, n, k):
    """outside of one airlock (see eva.py): hatch in a striped frame with a porthole, lamps, hand rails and a ledge to stand on. c = foot of the hatch on the hull"""
    up = n.cross(e) if n.cross(e).z > 0 else e.cross(n); ccw = e.cross(up).dot(n) > 0; N = (32, 16, 8)[LOD]; BK = (.03, .03, .035); Y = (.95, .60, .05); OR = (.95, .26, .03); CR = (.85, .80, .68); m = c+up*1.12
    O = lambda i, w, h, d: (lambda t: (lambda q: m+e*q*math.cos(t)+up*q*math.sin(t)+n*d)((abs(math.cos(t)/w)**5+abs(math.sin(t)/h)**5)**-.2))(2*math.pi*(i % N)/N); put = lambda q, m_, col, sm=False: s.face(q if ccw else q[::-1], m_, col, sm)
    def band(a, b, col, m_=IRISM): [put([O(i, *a), O(i+1, *a), O(i+1, *b), O(i, *b)], m_, col[i*len(col)//4 % len(col)] if len(col) > 2 else col[i % len(col)]) for i in range(N)]
    A, B, C_, D = (.86, 1.30, 0), (.86, 1.30, .16), (.66, 1.10, .16), (.66, 1.10, .05); E_ = (.56, 1.0, .05); F = (.54, .98, .13)
    if LOD == 2: band(A, B, (GREY,)); put([O(i, *B) for i in range(N)], IRISM, OR); return
    ob = lambda o, a, b, d, col, m_=HULL: obox(s, o, e if ccw else -e, up, n, a, b, d, m_, col, .0, True)
    band(A, B, (GREY,)); band(B, C_, (Y, Y, BK, BK) if not LOD else (Y, BK)); band(C_, D, (BK,)); band(D, E_, (OFF,), BAY); band(E_, F, (BK,)); put([O(i, *F) for i in range(N)], IRISM, OR)
    dk = lambda o, r, m_, col, q=16: put([o+(e*math.cos(t)+up*math.sin(t))*r for t in [2*math.pi*i/q for i in range(q)]], m_, col)
    p = m+up*.50; dk(p+n*.140, .27, IRISM, BK); b = len(s.f); dk(p+n*.150, .20, RWIN, OFF, 12); s.uvs[b] = [((1+.5+.40*math.cos(2*math.pi*i/12))/8, .5+.40*math.sin(2*math.pi*i/12)) for i in range(12)][::1 if ccw else -1]
    ob(c-up*.16+n*.75, 1.20, .07, 1.5, GREY); [ob(c-up*.085+n*(.2+.3*i), 1.12, .012, .10, DARK) for i in range(5) if not LOD]; ob(c-up*.16+n*1.50, 1.20, .075, .03, (.95, .60, .05), IRISM)
    if LOD: return
    for q in (-1, 1):
        x = c+e*q*1.08; tube_ = [x+up*.35, x+up*.35+n*.16, x+up*1.95+n*.16, x+up*1.95]; [cyl(s, a, b, .035, None, 6, IRISM, Y) for a, b in zip(tube_, tube_[1:])]; x = c+e*q*1.14; [cyl(s, x+n*d, x+n*d+up*1.0, .03, None, 6, IRISM, Y) for d in (.75, 1.42)]; cyl(s, x+n*.10+up*1.0, x+n*1.45+up*1.0, .03, None, 6, IRISM, Y); cyl(s, x+n*.10+up*.5, x+n*1.45+up*.5, .025, None, 6, IRISM, Y)
        lx = c+e*q*.55+up*2.62; ob(lx, .20, .10, .12, GREY); ob(lx+n*.12, .15, .06, .02, OFF, (GREEN, BAY)[q > 0])
    w = m-up*.15+n*.20; [cyl(s, w, w+(e*math.sin(t)+up*math.cos(t))*.24, .025, None, 6, MECH, GUN) for t in (0, 2.0944, 4.1888)]; cyl(s, w-n*.08, w+n*.03, .06, None, 8, MECH, GUN)
    ob(c+up*2.95, .62, .16, .05, CR, IRISM); hull_text(s, f'AIRLOCK {k}', .20, c+up*2.95+n*.056, e, up, n)

def finish(outdir, plan=()):
    """validate the plan and write it out in Bevy coordinates (x, y up, -z = bow)"""
    B = lambda v: [round(v.x, 2), round(v.z, 2), round(-v.y, 2)]; bad = []
    def sep(a, b):
        for poly in (a, b):
            for i in range(4):
                d = poly[(i+1) % 4]-poly[i]; ax = V((-d.y, d.x)); pa = [ax.dot(q.xy) for q in a]; pb = [ax.dot(q.xy) for q in b]; ln = ax.length
                if max(pa) <= min(pb)+.05*ln or max(pb) <= min(pa)+.05*ln: return True
        return False
    from itertools import combinations
    from shapely.geometry import Polygon; SP = lambda r: Polygon([q.xy for q in r['fp']]); by = {}
    for r in ROOMS: by.setdefault(r['floor'], []).append(r)
    for rs in by.values():
        for a, b in combinations(rs, 2):
            if not sep(a['fp'], b['fp']) if not (a.get('shaped') or b.get('shaped')) else SP(a).intersection(SP(b)).area > .05: bad.append((a['id'], b['id']))
    out = [dict(id=r['id'], type=r['type'], area=r['area'], deck=r['deck'], floor_y=r['floor'], side=r['side'], width=r['width'], depth=r['depth'], height=r['height'], footprint=[B(q) for q in r['fp']], windows=[B(q) for q in r['wins']], **({'cut': r['cut']} if 'cut' in r else {}), status='shell' if r.get('shaped') else r['status'], **({'door': B(r['door'])} if 'door' in r else {}), **({'shaped': True} if r.get('shaped') else {})) for r in ROOMS]
    halls = [dict(section=d['section'], deck=deck_no(d['floor']), floor_y=d['floor'], paths=[dict(points=[B(V((*q, d['floor']))) for q in p], width=w, loop=c) for p, w, c in d['paths']]) for d in plan]
    json.dump(dict(units='metres, ship space, Bevy axes (x starboard, y up, -z bow)', window=dict(width=WW, sill=SILL, head=HEAD), rooms=out, corridors=halls), open(f'{outdir}/deck_plan.json', 'w'), indent=1)
    with open(f'{outdir}/deck_plan.csv', 'w') as f:
        f.write('id,type,area,deck,floor_y,side,width_m,depth_m,windows,status\n')
        for r in sorted(out, key=lambda r: (r['deck'], r['id'])): f.write(f"{r['id']},{r['type']},{r['area']},{r['deck']},{r['floor_y']},{r['side']},{r['width']},{r['depth']},{len(r['windows'])},{r['status']}\n")
    if plan:
        json.dump([dict(section=d['section'], floor=d['floor'], paths=d['paths'], doors=d['doors'], skips=d['skips'], **({'windows': d['windows']} if 'windows' in d else {}), **({'shafts': [[[round(v, 3) for v in q] for q in g.exterior.coords[:-1]] for g in d['shafts']]} if 'shafts' in d else {})) for d in plan], open(f'{outdir}/layout.json', 'w'))
        import corridors; probs = corridors.check(plan, ROOMS); print('PLAN corridors', round(sum((V(b)-V(a)).length for d in plan for p, w, c in d['paths'] for a, b in zip(p, p[1:]+(p[:1] if c else [])))), 'm, doors', sum(len(d['doors']) for d in plan), 'problems', len(probs)); [print('PLAN  ', q) for q in probs]
    from collections import Counter
    print('PLAN rooms', len(ROOMS), 'windows', sum(len(r['wins']) for r in ROOMS), 'types', len({r['type'] for r in ROOMS}), 'overlaps', len(bad), bad[:8]); print('PLAN by area', dict(Counter(r['area'] for r in ROOMS))); print('PLAN by type', dict(Counter(r['type'] for r in ROOMS).most_common()))

VOLUMES = []                                           # convex spaces that must be empty: lists of (point, outward normal)
def hollow_tier(A, B, skin=.5):
    c = sum((V(q) for q in list(A)+list(B)), V())/(len(A)*2); pl = [(V((0, 0, A[0][2]+.03)), V((0, 0, -1))), (V((0, 0, B[0][2]-.03)), V((0, 0, 1)))]
    for i in range(len(A)):
        j = (i+1) % len(A); a, b, d = V(A[i]), V(A[j]), V(B[i]); n = (b-a).cross(d-a).normalized(); n = n if n.dot(a-c) > 0 else -n; pl.append((n*(min(n.dot(V(q)) for q in (A[i], A[j], B[i], B[j]))-skin), n))      # walls can be twisted: stay inside all four corners
    VOLUMES.append((pl, [V(q) for q in list(A)+list(B)]))
def hollow_rooms():
    for r in ROOMS:
        if r['area'] in ('Hangar', 'Bridge') or (r['side'] == 'core' and r['area'] != 'Reactor housing'): continue
        if r.get('shaped'):                               # hollow_tier needs convex pieces
            from shapely.ops import triangulate; from shapely.geometry import Polygon; p = Polygon([q.xy for q in r['fp']]).buffer(.05, join_style=2)
            for t in ([p] if p.convex_hull.area-p.area < .05 else [t for t in triangulate(p) if p.contains(t.centroid)]): q = list(t.exterior.coords)[:-1]; hollow_tier([(*k, r['floor']-.045) for k in q], [(*k, r['floor']+3.5) for k in q], 0.)
            for o_, e_, n_ in r.get('reveals', ()): q = [o_-e_*.6, o_+e_*.6, o_+e_*.6+n_*.54, o_-e_*.6+n_*.54]; hollow_tier([p_+V((0, 0, 1.1)) for p_ in q], [p_+V((0, 0, 2.75)) for p_ in q], 0.)
            continue
        lo = [q+V((0, 0, -.045)) for q in r['fp']]; hi = [q+V((0, 0, 3.5)) for q in r['fp']]; hollow_tier(lo, hi, 0.)
        if r['type'] == 'Escape pods': a, b, d = r['fp'][0], r['fp'][1], r['fp'][3]; o = (a-d).normalized()*.54; hollow_tier([q+V((0, 0, .05)) for q in (a, b, b+o, a+o)], [q+V((0, 0, 2.75)) for q in (a, b, b+o, a+o)], 0.)
        if r['status'] == 'modelled':                      # keep the window reveals clear, short of the hull plating itself
            a, b, d = r['fp'][0], r['fp'][1], r['fp'][3]; o = (a-d).normalized()*.54; hollow_tier([q+V((0, 0, 1.1)) for q in (a, b, b+o, a+o)], [q+V((0, 0, 2.75)) for q in (a, b, b+o, a+o)], 0.)
def clip_all():
    """cut every hull face back to the outside of the hollow volumes, so no plating or framing sticks into a room"""
    hollow_rooms(); cut = 0
    vols = [(pl, V(map(min, *pts)), V(map(max, *pts))) for pl, pts in VOLUMES]
    for s in Sec.all:
        v = s.v; F = [[] for _ in range(5)]; keep = []
        def emit(poly, i, whole):
            if whole: idx = s.f[i]
            else: idx = list(range(len(v), len(v)+len(poly))); v.extend(tuple(q) for q in poly)
            if i in s.uvs and whole: uv[len(F[0])] = s.uvs[i]
            F[0].append(idx); F[1].append(s.m[i]); F[2].append(s.c[i]); F[3].append(s.s[i])
        uv = {}
        for i, f in enumerate(s.f):
            P = [V(v[k]) for k in f]; lo, hi = V(map(min, *P)), V(map(max, *P)); pieces = [P]; touched = False
            for pl, a, b in vols:
                if any(lo[k] > b[k] or hi[k] < a[k] for k in range(3)): continue
                new = []
                for poly in pieces:
                    rest, out = poly, []
                    for p0, n in pl:
                        d = [n.dot(q-p0) for q in rest]
                        if max(d) < 1e-4: continue
                        if min(d) > -1e-4: out.append(rest); rest = None; break
                        ins, ous = [], []
                        for k in range(len(rest)):
                            q, r, dq, dr = rest[k], rest[(k+1) % len(rest)], d[k], d[(k+1) % len(rest)]
                            (ins if dq <= 0 else ous).append(q)
                            if (dq <= 0) != (dr <= 0): x = q.lerp(r, dq/(dq-dr)); ins.append(x); ous.append(x)
                        if len(ous) > 2: out.append(ous)
                        rest = ins
                    if rest is None and len(out) == 1 and out[0] is poly: new.append(poly)
                    elif rest is None: new.append(poly)        # misses the volume after all: leave it uncut
                    else: new += out; touched = True
                pieces = new
            cut += touched
            for poly in pieces: emit(poly, i, not touched)
        s.f, s.m, s.c, s.s, s.uvs = F[0], F[1], F[2], F[3], uv
    print('PLAN hull faces cut back from rooms', cut)
