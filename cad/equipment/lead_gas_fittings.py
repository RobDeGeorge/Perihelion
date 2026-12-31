"""What the gas pipes of the lead loops still needed: holders with their loads, a throttle plate for each part, the argon supply valve on each column, drains. Starboard; port is the mirror image.
Holders: a rod from the roof with a spring can, or a post on the floor with a sliding shoe; none holds the pipe sideways, so the pipes can move with the lead loop.
First order, formulas from memory. LIFE SAFETY: an engineer has to check it.
usage: [SPACE=folder of the map] [NOSTEP=1] python lead_gas_fittings.py   with SPACE the places of the holders are found anew; without it they are read from lead_gas_holders.csv"""
import csv, math, os, sys, numpy as np
from kit import *
import lead_gas_flex as FX, lead_gas_route as RT, lead_exchangers as X
from lead_gas_space import BOX, C_
HERE = os.path.dirname(os.path.abspath(__file__)); pi = math.pi; BAD = []
G9, FAC, DOWN, SIDE = 9.81, 1.35, 1.10*9.81, 1.0; RHO_S = 7770.; RHO_I = MAT['microporous board'][0]; ZR, ZF = 24.0, -24.0
SUS, OCC = 45e6, 60e6                                                            # Pa in the pipe from its weight between two holders; from 1 m/s2 sideways
RODS = [(16, 157.), (20, 245.), (24, 353.), (30, 561.), (36, 817.), (42, 1120.)]  # thread, mm2 it bears with
POSTS = [(.05715, .0063), (.08415, .008), (.10955, .010), (.1365, .0125), (.16195, .0125)]      # outer radius, wall
MU = .15                                                                         # sliding shoe, graphite on steel
def check(n, v, ok): print(f"   {'ok  ' if ok else 'FAIL'} {n} {v}"); ok or BAD.append(n)
def un(v): return v/np.linalg.norm(v)
def per_m(sz): ro, t = FX.SIZE[sz]; i = RT.INS[sz]; return pi*(ro**2-(ro-t)**2)*RHO_S+pi*((ro+i)**2-ro**2)*RHO_I
def zmod(sz): ro, t = FX.SIZE[sz]; return pi/4*(ro**4-(ro-t)**4)/ro
def span(sz): return math.sqrt(10*SUS*zmod(sz)/(per_m(sz)*DOWN*FAC))
def fv(sz): return FX.SIZE[sz][0]/.0699
VALVES = list(csv.DictReader(open(f'{HERE}/lead_gas_valves.csv'))); CV = sum(float(r['t total']) for r in csv.DictReader(open(f'{HERE}/lead_gas_pipes_mass.csv')) if 'stop valves' in r['part'])*1e3/sum(fv(r['size'])**2.1 for r in VALVES)
def mvalve(sz): return CV*fv(sz)**2.1                                            # kg, so that all together weigh what lead_gas_pipes.py lists
def at(P, s):
    for i, (a, b) in enumerate(zip(P, P[1:])):
        l = np.linalg.norm(b-a)
        if s <= l+1e-9 or i == len(P)-2: return a+(b-a)*min(max(s/l, 0.), 1.), (b-a)/l, i
        s -= l
def where(P, p):
    run = 0.; best = (9e9, 0.)
    for a, b in zip(P, P[1:]): l = np.linalg.norm(b-a); t = min(max((p-a)@(b-a)/l/l, 0.), 1.); best = min(best, (float(np.linalg.norm(a+(b-a)*t-p)), run+t*l)); run += l
    return best[1]
def segdist(a, b, c, d):
    """least distance between two pieces of straight line"""
    u, v, w = b-a, d-c, a-c; A, B, C, D, E = u@u, u@v, v@v, u@w, v@w; den = A*C-B*B; s = min(max((B*E-C*D)/den, 0.), 1.) if den > 1e-12 else 0.; t = min(max((B*s+E)/C, 0.), 1.) if C > 1e-12 else 0.; s = min(max((B*t-D)/A, 0.), 1.) if A > 1e-12 else 0.
    return float(np.linalg.norm(a+u*s-c-v*t))
def end_moves(bay, k, P):
    n = k[0]; ex1 = lambda p: FX.moves(bay, 'exchanger 1', p)
    if n.startswith('riser'): return ex1(P[0]), ex1(P[-1])
    if n.startswith(('blower', 'opening', 'main from')): return np.zeros(3), ex1(P[-1])
    return FX.moves(bay, n, P[0]), ex1(P[-1])
def lines_(bay):
    """each line with what is on it"""
    L = FX.lines(bay); J = {(r['line'], r['net']): [float(v) for v in r['joints at m along the line'].split()] for r in csv.DictReader(open(f'{HERE}/lead_gas_flex.csv')) if r['bay'] == bay}; o = {}
    for k, P in L.items():
        ln = sum(np.linalg.norm(b-a) for a, b in zip(P, P[1:])); V = [(where(P, np.array([float(r[c]) for c in 'xyz'])), np.array([float(r[c]) for c in ('drive looks to x', 'y', 'z')])) for r in VALVES if (r['bay'], r['line'], r['net']) == (bay, k[0], k[1])]
        o[k] = dict(P=P, ln=ln, valves=V, joints=J.get((k[0], k[1]), []))
    return o
def allowed(k, q):
    """places along the line where a holder can sit: level legs, clear of bends, valves, joints and of the two ends"""
    P, ln = q['P'], q['ln']; ro = FX.SIZE[k[2]][0]; Rb = 3*ro; ok = np.ones(int(ln/.05)+1, bool); S = np.arange(len(ok))*.05; run = 0.
    def no(a, b): ok[(S > a) & (S < b)] = False
    no(-1, .6); no(ln-.9, ln+1)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        l = np.linalg.norm(b-a)
        if abs((b-a)[2])/l > .3: no(run-.01, run+l+.01)
        if i: no(run-min(Rb, .45*l)-.25, run+min(Rb, .45*l)+.25)
        run += l
    for s, _ in q['valves']: no(s-.12*fv(k[2])**.5-.3, s+.12*fv(k[2])**.5+.3)
    for j in q['joints']: no(j-.2, j+FX.JL+.2)
    return S, ok
def place(bay, Ls, space):
    """holders of one bay: where, what on, what load"""
    lo = np.array(BOX[bay][0]); legs = [(k, a, b, FX.SIZE[k[2]][0]+RT.INS[k[2]]) for k, q in Ls.items() for a, b in zip(q['P'], q['P'][1:])]; drives = [(at(q['P'], s)[0]+e*(.10*fv(k[2])**.75+.3), .35*fv(k[2])**.5) for k, q in Ls.items() for s, e in q['valves']]; H = []; rods = []
    def free(k, p, up, clear, side=None):
        """a straight way from the pipe (or from the end of the beam under it, side) to roof or floor"""
        r = FX.SIZE[k[2]][0]+RT.INS[k[2]]; q_ = p if side is None else p+side; a = q_+(0, 0, (r+.05)*(1 if up else -1) if side is None else -r-.08); b = np.array((q_[0], q_[1], ZR if up else ZF))
        for z in np.arange(max(min(a[2], b[2]), ZF+.5), min(max(a[2], b[2]), ZR-.5), C_/2):       # the map counts floor and roof as solids too
            i = np.floor((np.array((q_[0], q_[1], z))-lo)/C_).astype(int)
            if (i >= 0).all() and (i < space.shape).all() and space[tuple(i)] < clear: return False
        for k2, c, d, r2 in legs:
            if side is None and k2 == k and segdist(p, p, c, d) < 1e-3: continue
            if segdist(a, b, c, d) < r2+.10: return False
        if any(w[0]-.2 < q_[0] < w[3]+.2 and w[1]-.2 < q_[1] < w[4]+.2 and w[2] < max(a[2], b[2]) and w[5] > min(a[2], b[2]) for w in sets): return False
        return all(segdist(a, b, c, c) > w+.1 for c, w in drives) and all(math.hypot(q_[0]-x, q_[1]-y) > .35 or z1 < min(a[2], b[2]) or z0 > max(a[2], b[2]) for x, y, z0, z1 in rods)
    left = []; import ship, lead_gas; sets = [ship.bb(b_) for _, b_ in lead_gas.ship_parts()]      # blower sets and bottles as they are now; the map may be older
    for k, q in Ls.items():
        if k[0].startswith('riser'): continue                                             # tied to exchanger 1, lead_gas_pipes.py
        P, ln = q['P'], q['ln']; S, ok = allowed(k, q); Lm = span(k[2]); h = .12*fv(k[2])**.5
        def snap(s, w=1.2):
            c = S[ok & (abs(S-s) <= w)]; return float(c[np.argmin(abs(c-s))]) if len(c) else None
        W = [snap(s+sg*(h+.5)) for s, _ in q['valves'] for sg in (-1, 1)][:1]+[snap(j+d_) for j in q['joints'] for d_ in (-.5, FX.JL+.5)]; W = sorted(s for s in W if s is not None); T = []; got = []; r = FX.SIZE[k[2]][0]+RT.INS[k[2]]
        for s in W: (not T or s-T[-1] > .9) and T.append(s)
        def hold(s2):
            """a holder at this place, if a rod or a post has a free way from it"""
            i = int(round(s2/.05))
            if not (0 <= i < len(ok) and ok[i]) or any(abs(s2-t) < .6 for t in got): return False
            p, d, _ = at(P, s2); dn, up = p[2]-r-ZF, ZR-p[2]-r; n_ = un(np.cross(d, (0, 0, 1.))); kind = None; e = 0.
            if dn <= 6. and free(k, p, False, .30): kind = 'post'
            elif free(k, p, True, .25): kind = 'rod'
            elif dn <= 16. and free(k, p, False, .30): kind = 'post'
            else:                                                                         # a beam under the pipe, a rod or a post at each of its ends: past what stands right above or below
                for e in (r+.30, r+.45, r+.65):
                    if all(free(k, p, True, .25, n_*sg*e) for sg in (-1, 1)): kind = 'two rods'; break
                    if dn <= 16. and all(free(k, p, False, .30, n_*sg*e) for sg in (-1, 1)): kind = 'two posts'; break
            if not kind: return False
            got.append(s2); isrod = 'rod' in kind
            for sg in ((-1, 1) if 'two' in kind else (0,)): c = p+n_*sg*e; rods.append((c[0], c[1], p[2], ZR) if isrod else (c[0], c[1], ZF, p[2]))
            H.append(dict(k=k, s=s2, p=p, kind=kind, len=up if isrod else dn, e=float(e) if 'two' in kind else 0.)); return True
        for s in T:                                                                       # beside valves and joints: the nearest place that can be held
            any(hold(s+off) for off in sorted(np.arange(-2., 2.01, .2), key=abs)) or left.append((k, s))
        dead = set()
        for _ in range(60):                                                               # then the long ways between: every place in them, from the middle outwards
            E = sorted([0.]+got+[ln]); G = [(E[i+1]-E[i], E[i], E[i+1]) for i in range(len(E)-1) if E[i+1]-E[i] > Lm and (E[i], E[i+1]) not in dead]
            if not G: break
            g, a_, b_ = max(G); C = S[ok & (S > a_+.6) & (S < b_-.6)][::4]
            if not any(hold(float(s2)) for s2 in sorted(C, key=lambda v: abs(v-(a_+b_)/2))): dead.add((a_, b_))
    place.left = left; return H
def loads(Ls, H):
    """share of each holder: all that is nearer to it along the line than to the next holder or to an end"""
    for k, q in Ls.items():
        mine = [h for h in H if h['k'] == k]; E = [0.]+[h['s'] for h in mine]+[q['ln']]; m = np.zeros(len(E)); w = per_m(k[2])
        for s in np.arange(.025, q['ln'], .05): m[int(np.argmin([abs(s-e) for e in E]))] += w*.05
        for s, _ in q['valves']: m[int(np.argmin([abs(s-e) for e in E]))] += mvalve(k[2])
        for h, kg in zip(mine, m[1:-1]): h['kg'] = float(kg)
        q['ends'] = (float(m[0]), float(m[-1])); q['gaps'] = [b-a for a, b in zip(sorted(E), sorted(E)[1:])]
def size(bay, Ls, H):
    for h in H:
        k = h['k']; q = Ls[k]; u0, u1 = end_moves(bay, k, q['P']); u = u0+(u1-u0)*h['s']/q['ln']; h['uh'], h['uz'] = float(np.hypot(u[0], u[1])), float(u[2]); N = h.get('kg', 0.)*DOWN*FAC; h['N'] = N; h['n'] = 2 if 'two' in h['kind'] else 1; N1 = N/h['n']; h['ang'] = h['spring'] = h['side'] = 0.
        if 'rod' in h['kind']: h['part'] = next((d, a) for d, a in RODS if N1/a <= 100.); h['ang'] = math.degrees(math.atan2(h['uh']/2, h['len'])); h['side'] = N1*math.tan(math.radians(h['ang'])); h['spring'] = .25*N1/abs(h['uz']*1e3) if abs(h['uz']) > 2e-3 else 0.
        elif 'post' in h['kind']:
            Lp = h['len']; I_ = lambda r, t: pi/4*(r**4-(r-t)**4); h['part'] = next(((r, t) for r, t in POSTS if 3*N1 <= pi**2*210e9*I_(r, t)/(2*Lp)**2 and MU*N1*Lp/(I_(r, t)/r) <= 150e6), POSTS[-1]); r, t = h['part']; h['buck'] = pi**2*210e9*I_(r, t)/(2*Lp)**2/max(N1, 1.); h['bend'] = MU*N1*Lp/(I_(r, t)/r)/1e6; h['side'] = MU*N1
        if h['n'] == 2: h['beam'] = N1*(h['e']-.1)/2.2e-5/1e6                                 # MPa in the beam under the pipe, a box 100 x 100 x 6: the pipe sits on it 0.2 m wide
def solids(bay, Ls, H):
    cl, rod, can, post, plate, beam = [], [], [], [], [], []
    for h in H:
        if h['kind'] == 'none': continue
        k = h['k']; p, d, _ = at(Ls[k]['P'], h['s']); r = FX.SIZE[k[2]][0]+RT.INS[k[2]]+.0005; cl.append(tube(tuple(p-d*.06), tuple(p+d*.06), r+.014, .014)); n_ = un(np.cross(d, (0, 0, 1.))); e = h['e']; two = h['n'] == 2; zb = p[2]-r-.014
        if two: a, b = p+n_*(e+.08)+(0, 0, zb-p[2]-.10), p-n_*(e+.08)+(0, 0, zb-p[2]-.10); w = d*.05; beam.append(prism([tuple(a-w), tuple(b-w), tuple(b+w), tuple(a+w)], (0, 0, .10)))
        for sg in ((-1, 1) if two else (0,)):
            x, y, _ = p+n_*sg*e
            if 'rod' in h['kind']: dm = h['part'][0]/1e3; rod.append(cyl((x, y, zb-.10 if two else p[2]+r+.014), (x, y, ZR-.42), dm/2)); can.append(cyl((x, y, ZR-.42), (x, y, ZR-.02), .07+dm)); plate.append(box((x-.15, y-.15, ZR-.02), (x+.15, y+.15, ZR)))
            else: ro, t = h['part']; top = zb-(.10 if two else .05); post.append(tube((x, y, ZF+.02), (x, y, top-(.02 if not two else 0.)), ro, t)); plate.append(box((x-.2, y-.2, ZF), (x+.2, y+.2, ZF+.02))); two or (plate.append(box((x-max(.2, h['uh']/2+.12), y-max(.2, h['uh']/2+.12), top-.02), (x+max(.2, h['uh']/2+.12), y+max(.2, h['uh']/2+.12), top))), cl.append(box((x-.08, y-.08, top), (x+.08, y+.08, top+.05))))
    return [(n, compound(B), m, c) for n, B, m, c in (('holders: cradles round the insulation, with a hard block inside', cl, 'steel S355', (.30, .45, .75)), ('holders: rods from the roof', rod, 'steel S355', (.25, .35, .70)), ('holders: spring cans under the roof', can, 'steel S355', (.85, .70, .20)), ('holders: posts on the floor', post, 'steel S355', (.30, .45, .75)), ('holders: plates on roof and floor, sliding plates', plate, 'steel S355', (.40, .50, .70)), ('holders: beams under the pipe where two rods or posts bear it', beam, 'steel S355', (.30, .45, .75))) if B]
def throttles(bay, Ls):
    """a plate with a hole in each supply branch, beside its stop valve; sizes from lead_gas_pressure.csv"""
    R = [r for r in csv.DictReader(open(f'{HERE}/lead_gas_pressure.csv')) if r['bay'] == bay]; kh = next(c for c in R[0] if c.startswith('hole of its orifice')); o = []; n = 0
    for r in R:
        k = next((k for k in Ls if k[0] == r['part']+', supply'), None)
        if k is None or not Ls[k]['valves']: continue
        ro, t = FX.SIZE[k[2]]; hole = float(r[kh])/1e3
        if hole >= 2*(ro-t)-.002: continue                                                 # the part that sets the sum has none
        s = Ls[k]['valves'][0][0]+.12*fv(k[2])**.5+.06; p, d, _ = at(Ls[k]['P'], s); o.append(cut(cyl(tuple(p), tuple(p+d*.010), ro-t-.0004), cyl(tuple(p-d), tuple(p+d), hole/2))); n += 1
    return o, n
def argon(bay):
    """stop valve DN100 on the argon neck of the column, with a short pipe and a blind flange where the supply line will come"""
    cx, cy = X.BAYS[bay]['col']; d = np.array((-math.sqrt(.5), -math.sqrt(.5), 0.)); p = np.array((cx, cy, 22.62))+d*2.45; P = lambda s: tuple(p+d*s)
    fl = cut(fuse(cyl(P(0), P(.03), .11), cyl(P(.27), P(.30), .11), cyl(P(.60), P(.63), .11)), cyl(P(-.1), P(.7), .05)); body = cut(cyl(P(.03), P(.27), .085), cyl(P(-.1), P(.7), .05)); disc = cyl(P(.145), P(.155), .0495); drive = fuse(box(tuple(np.array(P(.15))+(-.08, -.08, .12)), tuple(np.array(P(.15))+(.08, .08, .36))), cyl(tuple(np.array(P(.15))+(0, 0, .0855)), tuple(np.array(P(.15))+(0, 0, .121)), .012)); pipe = tube(P(.30), P(.60), .0572, .0036); blind = cyl(P(.63), P(.65), .11)
    return [('argon supply: stop valve DN100 on the neck of the column', compound([fl, body]), 'steel 304L', (.35, .55, .40)), ('argon supply: disc', disc, 'steel 304L', None), ('argon supply: drive', drive, 'aluminium 2219', (.90, .75, .20)), ('argon supply: pipe and blind flange, the line from the store comes here', compound([pipe, blind]), 'steel 304L', None)], p+d*.65
def drains(bay, Ls):
    """at the lowest place of each main a pipe DN25 down with two stop valves one behind the other and a cap"""
    o = []; W = []
    for net in ('supply', 'ret'):
        c = [(min(a[2], b[2]), k, a, b) for k, q in Ls.items() if k[1] == net and k[2] in RT.MAINS for a, b in zip(q['P'], q['P'][1:]) if abs(a[2]-b[2]) < .01 and np.linalg.norm(b-a) > 2.5]
        if not c: continue
        z, k, a, b = min(c, key=lambda v: v[0]); p = a+(b-a)*.5; ro = FX.SIZE[k[2]][0]; i = RT.INS[k[2]]; x, y = p[0], p[1]; z0 = p[2]-ro+.01; z1 = max(ZF+.12, p[2]-ro-i-.75)
        o.append(fuse(tube((x, y, z1), (x, y, z0), .0167, .0034), *[cut(box((x-.045, y-.045, zz), (x+.045, y+.045, zz+.09)), cyl((x, y, zz-1), (x, y, zz+1), .0168)) for zz in (z1+.12, z1+.26) if zz+.09 < p[2]-ro-i-.02], cyl((x, y, z1-.012), (x, y, z1), .03))); W.append((net, k[0], *np.round(p, 2), round(float(z1), 2)))
    return o, W
def main():
    A = []; rows = []; feet = []; space_dir = os.environ.get('SPACE'); old = list(csv.DictReader(open(f'{HERE}/lead_gas_holders.csv'))) if not space_dir and os.path.exists(f'{HERE}/lead_gas_holders.csv') else None
    print('   longest way between two holders, m:', ', '.join(f'{s} {span(s):.1f}' for s in ('DN125', 'DN150', 'DN200', 'DN350', 'DN450')), f'(weight alone then gives {SUS/1e6:.0f} MPa in the pipe)')
    for bay in ('fore', 'aft'):
        Ls = lines_(bay)
        if space_dir: H = place(bay, Ls, np.load(f'{space_dir}/space_{bay}.npy'))
        else:
            assert old, 'no lead_gas_holders.csv: run with SPACE=folder of the map'; H = []
            for r in old:
                if r['bay'] != bay: continue
                k = next(k for k in Ls if (k[0], k[1]) == (r['line'], r['net'])); p = np.array([float(r[c]) for c in 'xyz']); H.append(dict(k=k, s=where(Ls[k]['P'], p), p=p, kind=r['held by'].split(' from ')[0].split(' on ')[0], len=float(r['length m']), e=float(r['apart m'] or 0)/2))
        none = []; good = H; loads(Ls, H); size(bay, Ls, H); space_dir and getattr(place, 'left', None) and print(f'      {len(place.left)} places beside a valve or a joint have no free way to roof or floor and stay without a holder:', ', '.join(sorted({k[0] for k, _ in place.left}))[:400])      # where no way is free the pipe goes without that holder, if it bears the longer way between its neighbours
        for h in none: print(f"      no free way up or down: {h['k'][0]} at {np.round(h['p'], 1)}")
        gaps = sorted(((max(q['gaps']), k) for k, q in Ls.items() if not k[0].startswith('riser')), key=lambda v: -v[0]/span(v[1][2])); far = [(round(g, 1), k[0], k[2]) for g, k in gaps if g > span(k[2])*1.001 and not all(h['kind'] != 'none' for h in H if h['k'] == k and False)]
        long_ = [(g, k) for g, k in gaps if g > span(k[2])*1.001]
        for g, k in long_[:12]: print(f'      {k[0]} {k[2]}: {g:.1f} m between two holders, {span(k[2]):.1f} wanted: {SUS/1e6*(g/span(k[2]))**2:.0f} MPa from the weight')
        worst = max((SUS/1e6*(g/span(k[2]))**2, k[0]) for g, k in gaps); print(f'   {bay}: {len(good)} holders: {sum(h["kind"] == "rod" for h in H)} on a rod from the roof, {sum(h["kind"] == "post" for h in H)} on a post on the floor, {sum(h["kind"] == "two rods" for h in H)} on two rods, {sum(h["kind"] == "two posts" for h in H)} on two posts; ')
        check(f'{bay}: weight between two holders', f'{worst[0]:.0f} MPa at most ({worst[1]}); 80 allowed, {SUS/1e6:.0f} wanted; {len(long_)} lines over the wanted', worst[0] <= 80.)
        sd = []
        for k, q in Ls.items():                                                           # 1 m/s2 sideways: no holder takes it; each leg bends between its corners, with half of its neighbours
            if k[0].startswith('riser'): continue
            l = [float(np.linalg.norm(b-a)) for a, b in zip(q['P'], q['P'][1:])]; Le = max(l[i]+.5*(l[i-1] if i else 0.)+.5*(l[i+1] if i < len(l)-1 else 0.) for i in range(len(l))); sd.append((per_m(k[2])*SIDE*FAC*Le**2/10/zmod(k[2])/1e6, k[0]))
        check(f'{bay}: 1 m/s2 sideways, the pipes bear themselves', f'{max(sd)[0]:.0f} MPa at most ({max(sd)[1]}), {OCC/1e6:.0f} allowed', max(sd)[0] <= OCC/1e6)
        rd = [h for h in good if 'rod' in h['kind']]; ps = [h for h in good if 'post' in h['kind']]; tw = [h for h in good if h['n'] == 2]
        rd and check(f'{bay}: rods', f"{max(h['N']/h['n']/h['part'][1] for h in rd):.0f} MPa at most, 100 allowed; longest {max(h['len'] for h in rd):.1f} m; they swing {max(h['ang'] for h in rd):.1f} degrees at most, set half way when cold; largest load {max(h['N'] for h in rd)/1e3:.1f} kN", all(h['N']/h['n']/h['part'][1] <= 100. and h['ang'] <= 4. for h in rd))
        tw and check(f'{bay}: beams under the pipe', f"{max(h['beam'] for h in tw):.0f} MPa at most, 150 allowed; rods or posts {2*min(h['e'] for h in tw):.2f} to {2*max(h['e'] for h in tw):.2f} m apart", all(h['beam'] <= 150. for h in tw))
        ps and check(f'{bay}: posts', f"buckle at {min(h['buck'] for h in ps):.1f} times the load at least, 3 wanted; {max(h['bend'] for h in ps):.0f} MPa from the shoe that drags, 150 allowed; highest {max(h['len'] for h in ps):.1f} m; shoes slide {max(h['uh'] for h in ps)*1e3:.0f} mm at most", all(h['buck'] >= 3. and h['bend'] <= 150. for h in ps))
        e = max((max(q['ends'])*DOWN*FAC/1e3, k[0]) for k, q in Ls.items() if not k[0].startswith('riser')); print(f'      the largest share of weight left on a connection or a main: {e[0]:.1f} kN ({e[1]})')
        for h in H:
            k = h['k']; kind = h['kind']; isrod = 'rod' in kind; n_ = un(np.cross(at(Ls[k]['P'], h['s'])[1], (0, 0, 1.)))
            rows.append([bay, k[0], k[1], k[2], *(f'{v:.2f}' for v in h['p']), 'none' if kind == 'none' else kind+(' from the roof' if isrod else ' on the floor'), f"{h['len']:.2f}", f"{2*h['e']:.2f}" if h['e'] else '', '' if kind == 'none' else f"M{h['part'][0]}" if isrod else f"{2e3*h['part'][0]:.0f} x {1e3*h['part'][1]:.1f}", f"{h['N']/1e3:.1f}", f"{h['uh']*1e3:.0f}", f"{h['uz']*1e3:.0f}", f"{h['spring']:.0f}" if isrod and h['spring'] else ''])
            for sg in ((-1, 1) if h.get('n') == 2 else (0,)) if kind != 'none' else ():
                c = h['p']+n_*sg*h['e']; feet.append([f'{bay} gas pipe {k[0]}', 'spring can under the roof, pulls' if isrod else 'post on the floor, presses', f"{c[0]:.2f}", f"{c[1]:.2f}", f'{ZR if isrod else ZF:.1f}', '300 x 300, 4 bolts M16' if isrod else '400 x 400, 4 bolts M20', f"{h['N']/h['n']/1e3:.1f}", f"{h['side']/1e3:.1f}"])
        th, nt = throttles(bay, Ls); ar, pa = argon(bay); dr, W = drains(bay, Ls); print(f'      {nt} throttle plates; argon supply ends at {np.round(pa, 2)}; drains: {W}')
        for n, s, m, c in solids(bay, Ls, H): A.append(Part(f'{bay}: {n}', s, m, None, c))
        th and A.append(Part(f'{bay}: throttle plates in the supply branches', compound(th), 'steel 304L', None, (.85, .30, .25)))
        for n, s, m, c in ar: A.append(Part(f'{bay}: {n}', s, m, None, c))
        dr and A.append(Part(f'{bay}: drains DN25 with two stop valves and a cap', compound(dr), 'steel 304L', None, (.35, .55, .40)))
    schedule('lead_gas_fittings', A)
    with open(f'{HERE}/lead_gas_holders.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['bay', 'line', 'net', 'size', 'x', 'y', 'z', 'held by', 'length m', 'apart m', 'rod or post', 'kN down at 1.1 g with factor 1.35', 'pipe moves sideways mm', 'pipe moves up mm', 'spring N/mm of a can']); c.writerows(rows)
    with open(f'{HERE}/lead_gas_holders_feet.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['what', 'kind', 'x', 'y', 'z', 'plate', 'kN along z at 1.1 g with factor 1.35', 'kN sideways']); c.writerows(feet)
    if not os.environ.get('NOSTEP'): print(write('lead_gas_fittings', A))
    print('failed:', BAD or 'none')
def simple_parts():
    """for places_check.py: rods, posts, cans, the argon valves and the drains"""
    o = []
    for bay in ('fore', 'aft'):
        Ls = lines_(bay); H = []
        for r in csv.DictReader(open(f'{HERE}/lead_gas_holders.csv')):
            if r['bay'] != bay or r['held by'] == 'none': continue
            k = next(k for k in Ls if (k[0], k[1]) == (r['line'], r['net'])); p = np.array([float(r[c]) for c in 'xyz']); H.append(dict(k=k, s=where(Ls[k]['P'], p), p=p, kind=r['held by'].split(' from ')[0].split(' on ')[0], len=float(r['length m']), e=float(r['apart m'] or 0)/2))
        loads(Ls, H); size(bay, Ls, H); o += [(f'{bay} {n}', s) for n, s, _, _ in solids(bay, Ls, H) if 'cradles' not in n and 'plates' not in n]+[(f'{bay} {n}', s) for n, s, _, _ in argon(bay)[0]]+[(f'{bay} drain', s) for s in drains(bay, Ls)[0]]
    return o
if __name__ == '__main__': main()
