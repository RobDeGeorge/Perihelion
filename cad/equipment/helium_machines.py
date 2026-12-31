"""The machines that keep hydrogen and oxygen cold, as solids: compressor sets HHC (4), OHC (2) and cold boxes HCB (4), OCB (2).
Number, cold, places, outlines: set M (places_mech.json). Flow, power and exchangers: helium_cycle.py. The inside is an own first design.
usage: python helium_machines.py   (NOSTEP=1: check only)
Axes of one machine: x along it, y to the front with the panel, z = 0 on the floor."""
from generators import *
from ship import *
import helium_cycle as HC
D = json.load(open(f'{HERE}/places_mech.json')); M = {m['gas']+m['tag']: m for m in HC.machines()}; UV = 48.                        # kW/K in a m3 of brazed aluminium exchanger: assumed
MAT.update({'motor, mean': (3900., (.25, .45, .30)), 'screw block, mean': (5000., (.30, .42, .50)), 'steel, shell': (7850., (.35, .50, .60)), 'electronics': (750., (.80, .82, .80)), 'exchanger core, aluminium': (1050., (.80, .82, .86)), 'plate cooler with water': (3600., (.60, .62, .66)), 'charcoal': (520., (.15, .15, .15)), 'oil': (980., (.80, .65, .25)), 'filter, mean': (400., (.85, .80, .65)), 'turbine, mean': (5000., (.70, .35, .30))})
# outline L x W x H, motor (length, radius), screw (length, radius), axis height, place of motor and vessels (x, y, radius, height), coolers (x, y, l, w, h), pipes
BIG = dict(L=5.8, W=2.6, H=3.0, fr=(5.6, 2.4, .24), y=-.62, xm=-2.65, mo=(1.55, .43), sc=(1.05, .36), za=.95, sep=(1.35, -.62, .46, 2.35), coa=[(2.20, -.72, .23, 2.0), (2.20, -.10, .23, 2.0)], ads=(2.20, .62, .36, 2.35), cool=[(-1.9, .30, 1.0, .42, 1.25), (-.6, .30, .6, .42, 1.25)], pan=(.55, .98, 1.5, .40, 2.1), lp=.2191, hp=.0889, cw=.0889, feet=(-2.65, -.90, .90, 2.65))
SMALL = dict(L=2.4, W=2.2, H=2.2, fr=(2.3, 2.1, .14), y=-.68, xm=-1.05, mo=(.90, .27), sc=(.62, .22), za=.55, sep=(.86, -.68, .24, 1.75), coa=[(.90, -.10, .13, 1.5), (.90, .24, .13, 1.5)], ads=(.86, .70, .22, 1.75), cool=[(-.75, .0, .55, .28, .85), (-.05, .0, .40, .28, .85)], pan=(-.40, .84, 1.0, .30, 1.8), lp=.1143, hp=.0424, cw=.0603, feet=(-1.05, 1.05))
def vessel(add, nm, x, y, r, z0, h, t, fill=None):
    """standing vessel on a skirt with flat ends (dished ends do not matter here), filling in the lower part"""
    add(nm+', skirt', tube((x, y, z0), (x, y, z0+.25), r, .008), 'steel S355'); add(nm, tube((x, y, z0+.25), (x, y, z0+h), r, t), 'steel, shell'); add(nm+', ends', cyl((x, y, z0+.2505), (x, y, z0+.2505+1.6*t), r-t-.0005), 'steel, shell', at=[gp_Trsf(), move((0, 0, h-.251-1.6*t))])
    if fill: add(nm+', filling', cyl((x, y, z0+.26+1.6*t), (x, y, z0+.26+1.6*t+fill[1]*(h-.35)), r-t-.002), fill[0])
def compressor(g, big):
    P_ = []; add = lambda n, s, m, **k: P_.append(Part(n, s, m, **k)); fl, fw, fh = g['fr']; b, tf = (.20, .015) if big else (.12, .011); tw = .009 if big else .0065; I = lambda x0, x1, y: fuse(box((x0, y-b/2, .04), (x1, y+b/2, .04+tf)), box((x0, y-b/2, .04+fh-.04-tf), (x1, y+b/2, fh)), box((x0, y-tw/2, .04), (x1, y+tw/2, fh)))
    yy = (-fw/2+b/2, 0., fw/2-b/2); add('Frame, long beam', I(-fl/2, fl/2, 0), 'steel S355', at=[move((0, y, 0)) for y in yy]); add('Frame, plate', box((-fl/2, -fw/2, fh), (fl/2, fw/2, fh+.012)), 'steel S355'); z = fh+.012
    FP = [(x, y) for x in g['feet'] for y in yy]; add('Foot, rubber and steel', box((-.09, -.06, 0), (.09, .06, .04)), 'steel S355', at=[move((x*(1-.0), y, 0)) for x, y in FP])
    xm, (lm, rm), (ls, rs), za, ya = g['xm'], g['mo'], g['sc'], g['za'], g['y']; add('Motor', cyl((xm, ya, za), (xm+lm, ya, za), rm), 'motor, mean'); xc = xm+lm; gc = .20 if big else .10; add('Coupling with guard', tube((xc, ya, za), (xc+gc, ya, za), rs*.8, .006), 'steel S355'); add('Shaft', cyl((xc, ya, za), (xc+gc, ya, za), .05 if big else .03), 'steel S355'); xs = xc+gc; add('Screw compressor', cyl((xs, ya, za), (xs+ls, ya, za), rs), 'screw block, mean')
    for n, a, l, r in (('Motor', xm, lm, rm), ('Screw compressor', xs, ls, rs)): add(n+', support', cut(box((a+.15*l, ya-.8*r, z), (a+.15*l+.03, ya+.8*r, za)), cyl((a-1, ya, za), (a+l+1, ya, za), r+.0005)), 'steel S355', at=[gp_Trsf(), move((.65*l, 0, 0))])
    x, y, r, h = g['sep']; t = .012 if big else .008; vessel(add, 'Oil separator with oil', x, y, r, z, h, t, ('oil', .30)); rd = g['hp']*.75; add('Discharge to the separator', cut(tube((xs+ls-.0, ya, za), (x, ya, za), rd, .006), cyl((x, y, 0), (x, y, 4), r+.0005)), 'steel, shell')
    [vessel(add, f'Coalescer {i+1}', *c[:3], z, c[3], .007, ('filter, mean', .9)) for i, c in enumerate(g['coa'])]; x, y, r, h = g['ads']; vessel(add, 'Charcoal adsorber', x, y, r, z, h, .010 if big else .007, ('charcoal', .85))
    for nm, (x, y, l, w, h) in zip(('Oil cooler', 'Helium cooler'), g['cool']): add(nm, box((x, y-w/2, z), (x+l, y+w/2, z+h)), 'plate cooler with water')
    x, y, l, w, h = g['pan']; add('Panel with drive', box((x-l/2, y-w/2, z), (x+l/2, y+w/2, z+h)), 'electronics'); C = []
    H = g['H']; xl = xs+ls*.45; zf = za+rs+(.45 if big else .25); f = g['lp']*.75; add('Suction filter', cut(box((xl-f, ya-f, za), (xl+f, ya+f, zf)), cyl((xs-1, ya, za), (xs+ls+1, ya, za), rs+.0005)), 'filter, mean'); add('Suction pipe', tube((xl, ya, zf), (xl, ya, H), g['lp']/2, .0063), 'steel, shell'); C.append(('Helium return, 200 kPa', (xl, ya, H), g['lp']))
    x, y, r, h = g['ads']; add('Pressure pipe', tube((x, y, z+h), (x, y, H), g['hp']/2, .0045), 'steel, shell'); C.append(('Helium, 1,600 kPa', (x, y, H), g['hp']))
    for i, (nm, (x, y, l, w, h)) in enumerate(zip(('Cooling water in, 38 degC', 'Cooling water out, 45 degC'), g['cool'])): xx = x+(.5*l if i else .3*l); add(nm, tube((xx, y, z+h), (xx, y, H), g['cw']/2, .0035), 'steel S355'); C.append((nm, (xx, y, H), g['cw']))
    x, y, l, w, h = g['pan']; C.append(('Power 480 V', (x, y, z+h), None)); return P_, FP, C
def coldbox(m, L, W, H, big):
    """vacuum vessel; everything cold hangs from its top plate and is lifted out upwards"""
    P_ = []; add = lambda n, s, mt, **k: P_.append(Part(n, s, mt, **k)); R = .98 if big else .52; hv = 2.62 if big else 1.92; yc = -W/2+R+.09; t = .010 if big else .006; tp = .045 if big else .028; z0 = .22; cx = (0., yc)
    a = R*.72; FP = [(sx*a, yc+sy*a) for sx in (-1, 1) for sy in (-1, 1)]; add('Leg', box((-.06, -.06, .02), (.06, .06, z0)), 'steel S355', at=[move((x*.92, yc+(y-yc)*.92, 0)) for x, y in FP]); add('Foot plate', box((-.10, -.10, 0), (.10, .10, .02)), 'steel S355', at=[move((x*.92, yc+(y-yc)*.92, 0)) for x, y in FP]); FP = [(x*.92, yc+(y-yc)*.92) for x, y in FP]
    add('Vacuum vessel, bottom', cyl((*cx, z0), (*cx, z0+1.6*t), R), 'steel 304L'); add('Vacuum vessel', tube((*cx, z0+1.6*t), (*cx, hv-.03), R, t), 'steel 304L'); add('Vacuum vessel, flange', cut(cyl((*cx, hv-.03), (*cx, hv), R+.06), cyl((*cx, 0), (*cx, 9), R-t)), 'steel 304L')
    V = m['ua']/UV; hc, zt, xo = (1.95, hv-.10, -.30*R) if big else (1.30, hv-.27, -.10); sx = math.sqrt(V/hc) if big else .78*R; sy = V/hc/sx; core = box((xo-sx/2, yc-sy/2, zt-hc), (xo+sx/2, yc+sy/2, zt)); add('Exchangers', core, 'exchanger core, aluminium')
    add('Hanger', cyl((0, 0, zt), (0, 0, hv), .012), 'steel 304L', at=[move((xo+i*.35*sx, yc+j*.35*sy, 0)) for i in (-1, 1) for j in (-1, 1)]); cl = R-t-math.hypot(abs(xo)+sx/2, sy/2); check('exchangers inside the vessel, corner to wall m', f'{cl:.2f}', cl > .04)
    rt = .10 if big else .075; n = 3 if m['c']['x'] else 2; TP = [(R*.62, yc+R*(-.42+.84*i/(n-1))) for i in range(n)]; rh = [cyl((x, y, hv-1), (x, y, hv+1), rt+.0005) for x, y in TP]
    j = .11 if big else .075; q = [(-.62*R, yc-.62*R), (-.62*R, yc+.62*R), (0.*R, yc-.80*R), (0.*R, yc+.80*R)]; w = [(.27*R, yc-.62*R), (.27*R, yc+.62*R)]; ro = (.110, .045) if big else (.0572, .0212)
    add('Top plate', cut(cyl((*cx, hv), (*cx, hv+tp), R+.06), *rh, *[cyl((x, y, hv-1), (x, y, hv+1), j-.0045) for x, y in q], *[cyl((x, y, hv-1), (x, y, hv+1), r+.0005) for (x, y), r in zip(w, ro)]), 'steel 304L'); add('Turbine with gas bearings', cyl((0, 0, hv-.45), (0, 0, hv+.24), rt), 'turbine, mean', at=[move((x, y, 0)) for x, y in TP])
    C = []; nm = ('Cold helium to coil 1', 'Helium from coil 1', 'Cold helium to coil 2', 'Helium from coil 2'); T = (m['c']['T1'], HC.COLD[m['gas']][0], m['c']['T2'], HC.COLD[m['gas']][0])
    add('Cold pipe, vacuum jacket', tube((0, 0, hv+tp), (0, 0, H), j, .003), 'steel 304L', at=[move((x, y, 0)) for x, y in q]); add('Cold pipe', tube((0, 0, hv-.25), (0, 0, H), .030 if big else .022, .002), 'steel 304L', at=[move((x, y, 0)) for x, y in q]); C += [(f'{a}, {v:.0f} K', (x, y, H), 2*j) for a, v, (x, y) in zip(nm, T, q)]
    for (x, y), r, a in zip(w, ro, ('Helium return, 200 kPa', 'Helium, 1,600 kPa')): add(a, tube((x, y, hv-.15), (x, y, H), r, .003), 'steel 304L'); C.append((a, (x, y, H), 2*r))
    if big: add('Adsorber at 80 K', cyl((.40*R, yc, .55), (.40*R, yc, 1.55), .16), 'charcoal'); add('Adsorber, hanger', cyl((.40*R, yc, 1.55), (.40*R, yc, hv), .02), 'steel 304L')
    yp = W/2-.30 if big else W/2-.13
    if big: add('Panel', box((-1.10, yp-.0, .10), (-.30, W/2, 1.9)), 'electronics'); add('Vacuum pumps', box((.35, yp-.05, .10), (1.05, W/2, .75)), 'plate cooler with water'); add('Tray under panel and pumps', box((-1.15, yp-.06, .06), (1.10, W/2, .10)), 'steel S355'); add('Tray, foot', box((-.04, yp-.02, 0), (.04, W/2-.02, .06)), 'steel S355', at=[move((x, 0, 0)) for x in (-.9, 0, .9)])
    else: add('Panel', box((-.75, yp, .10), (-.15, W/2, 1.3)), 'electronics'); add('Vacuum pump', box((.15, yp-.02, .10), (.70, W/2, .50)), 'plate cooler with water'); add('Tray under panel and pump', box((-.78, yp-.03, .06), (.75, W/2, .10)), 'steel S355'); add('Tray, foot', box((-.04, yp, 0), (.04, W/2-.02, .06)), 'steel S355', at=[move((x, 0, 0)) for x in (-.6, .6)])
    lift = hv-(zt-hc)+.3; return P_, FP, C, dict(lift=lift, V=V, top=hv+tp, R=R+.06, yc=yc)
def items():
    """[(tag, kind, machine, centre, angle of x, outline)]"""
    o = []; U = D['unit']; S = lambda k, tag, m, x, y, z, a, u: o.append((tag, k, m, (x, y, z), a))
    for sx, s in ((1, 'S'), (-1, 'P')):
        for i, u in enumerate(U['HHC']): S('HHC', f'HHC-29-{s}{i+1}', M['H2'+s], sx*u[0], u[1], u[2], sx*90, u)
        for i, u in enumerate(U['HCB']): S('HCB', f'HCB-23-{s}{i+1}', M['H2'+s], sx*u[0], u[1], u[2], 0 if i else 180, u)
    for i, k in enumerate('UL'): u = U['OHC'][i]; S('OHC', f'OHC-29-{k}', M['O2'+k], u[0], u[1], u[2], -90, u); u = U['OCB_'+k]; S('OCB'+k, f'OCB-{"21" if k == "U" else "32"}-{k}', M['O2'+k], u[0], u[1], u[2], 0, u)
    return o
OUT = dict(HHC=(5.8, 2.6, 3.0), OHC=(2.4, 2.2, 2.2), HCB=(2.4, 2.6, 3.2), OCBU=(1.6, 1.3, 2.4), OCBL=(1.6, 1.3, 2.4))
def make(k, m):
    if k[1:] == 'HC': return (*compressor(BIG if k == 'HHC' else SMALL, k == 'HHC'), {})
    return coldbox(m, *OUT[k], k == 'HCB')
if __name__ == '__main__':
    from shapely.geometry import box as sbox; from shapely.affinity import rotate, translate
    KEEP, jobs = {}, {}; FEET, CONN, ENV, MASS, HIT = [], [], [], [], []
    for tag, k, m, c, a in items():
        if k not in KEEP:
            L, FP, C, X = make(k, m); t, cg = total(L); o = overlaps(L); [print('     ', *x) for x in o]; check(f'{k}: no two parts in the same place', len(o), not o); e = extent(L); l, w, h = OUT[k]; check(f'{k}: inside {l} x {w} x {h} m of set M', ' '.join(f'{v:.2f}' for v in e), max(abs(e[0]), abs(e[3])) <= l/2+.001 and max(abs(e[1]), abs(e[4])) <= w/2+.001 and e[5] <= h+.001 and e[2] > -.001); KEEP[k] = (L, FP, C, X, t, cg)
        L, FP, C, X, t, cg = KEEP[k]; l, w, h = OUT[k]; T = move(c).Multiplied(rot((0, 0, 0), (0, 0, 1), math.radians(a))); ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); g = lambda p: (c[0]+ca*p[0]-sa*p[1], c[1]+sa*p[0]+ca*p[1], c[2]+p[2])
        fp = translate(rotate(sbox(-l/2, -w/2, l/2, w/2), a, origin=(0, 0)), *c[:2]); RT = routes(fp.buffer(.5), c[2]-.05, c[2]+h+.6); sh = moved(compound([p.all() for p in L]), T); A = [(bb(sh), sh)]; near, n = 9., {}
        for y, r in RT:
            d = close(A, r, .60)
            if d < .599: n[y] = min(d, n.get(y, 9))
        HIT += [[tag, *y, f'{d:.3f}'] for y, d in sorted(n.items(), key=lambda v: v[1])]; W4 = share(FP, t, cg); print(f"   {tag}: {t:.2f} t, {t*G9/l/w:.1f} kPa on its outline, feet {min(W4):.0f} to {max(W4):.0f} kN; nearest routes", [(*y, round(d, 2)) for y, d in sorted(n.items(), key=lambda v: v[1])][:5]); check(f'{tag}: feet carry, none lifts', f'{min(W4):.1f} kN', min(W4) > 0)
        if X:                                                                              # the way of the inside upwards
            p = g((0, X['yc'], X['top'])); up = cyl(p, (p[0], p[1], p[2]+X['lift']+.2), X['R']); q = [(bb(up), up)]; far = translate(rotate(sbox(-2, -2, 2, 2), a, origin=(0, 0)), *c[:2]); no = sorted({y for y, r in routes(far, p[2]-.1, p[2]+X['lift']+.3) if close(q, r, .02) < .001}); print(f"   {tag}: exchangers {X['V']:.2f} m3; routes in the way when the inside is lifted {X['lift']:.1f} m:", no or 'none')
        MASS.append([tag, f'{t:.2f}', *(f'{v:.2f}' for v in g(cg))]); ENV.append([tag, *(f'{v:.3f}' for v in g((0, 0, 0))), a, l, w, h, '1.07 in front of the panel (own value)', f"{X['lift']:.1f} above {c[2]+X['top']:.2f}, inside is lifted out; in the way: {', '.join(' '.join(y) for y in no) or 'no route'}" if X else '1.0 above, for motor and filters', f"{m['kw1'] if not X else ''}"[:5]])
        for i, ((x, y), v) in enumerate(zip(FP, W4)): FEET.append([tag, i+1, *(f'{z:.3f}' for z in g((x, y, 0))), f'{v:.1f}', f'{v*.5/G9:.2f}'])
        for nm, p, d in C: CONN.append([tag, nm, *(f'{z:.3f}' for z in g(p)), 0, 0, 1, f'{d*1000:.0f}' if d else ''])
        jobs.setdefault(k, (m, []))[1].append((tag, T))
    table('helium_mass', ['tag', 't', 'cog x', 'cog y', 'cog z'], MASS); table('helium_feet', ['tag', 'foot', 'x', 'y', 'z', 'kN, 1 g', 'kN sideways at 0.5 m/s2'], FEET); table('helium_connections', ['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'outside diameter mm'], CONN); table('helium_envelope', ['tag', 'x', 'y', 'z floor', 'x axis, deg', 'length', 'width', 'height', 'free in front m', 'free above m', 'motor kW'], ENV); table('helium_routes', ['machine', 'set', 'run', 'system', 'gap m, under 0.6'], HIT)
    if not os.environ.get('NOSTEP') and not BAD:
        import multiprocessing as mp; ctx = mp.get_context('fork'); NM = dict(HHC='helium_compressor_HHC', OHC='helium_compressor_OHC', HCB='cold_box_HCB', OCBU='cold_box_OCB-U', OCBL='cold_box_OCB-L')
        def out(k, m, pl): print(write(NM[k], make(k, m)[0], pl), flush=True)
        run = [ctx.Process(target=out, args=(k, *v)) for k, v in jobs.items()]; [p.start() for p in run]; [p.join() for p in run]; [BAD.append('a STEP file') for p in run if p.exitcode]
    print('failed:', BAD or 'none'); sys.exit(bool(BAD))
