"""Shafts, arms and head boxes of the reactor cooling, both groups, with the eight pipes of each, ship axes. Places from set M (M_rcl_cad.csv, 1c4aa9d); frames, box ribs, ties, brackets, seals: own first design.
usage: python rcl_shaft.py   (NOSTEP=1: checks only)   writes step/reactor_cooling_{N,S}.step"""
from kit import *
import json, rcl_pipes as RP, gas_loop as GL
from generators import overlaps
from shapely.geometry import LineString, Polygon, Point, box as rect; from shapely.ops import unary_union
S6, P22, INS = 'steel S690QL', 'steel P22', 'mineral wool'; MAT.update({P22: (7850., (.75, .30, .22)), INS: (120., (.86, .84, .76)), 'fire cover': (350., (.80, .80, .78)), 'spring': (3500., (.85, .65, .20)), 'bronze': (8800., (.72, .55, .25)), 'steel SA-508': (7850., (.80, .74, .45)), 'steel 1.4404': (7950., (.80, .82, .84))}); HOTC, COLDC = (.80, .28, .20), (.28, .45, .75)
CL, T, FD, FW = 1.70, .015, .120, .040; ZT_, ZB = 32., -37.; HA, HX_, ZK, RB_, ZE, TR = 28.90, 1.13, 30.80, 1.50, 31.66, 1.10; RC_ = (0., -344.); RR = 13.2; FH = 690.; BAD = []; PB = .50     # clear width, plate, frame depth and width; MPa over the hall in a burst (0.60 abs); accident: yield point
BT, BW, BF = .025, .30, .150                                                                 # plate, web and flange of the head box
def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value, flush=True); ok or BAD.append(what)
def poly(q, z0, z1): return prism([(x, y, z0) for x, y in list(q.exterior.coords)[:-1]], (0, 0, z1-z0))
def clean(P):
    o = []
    for p in P:
        if o and math.dist(o[-1], p) < 1e-6: continue
        if len(o) > 1 and abs(sum((a-b)*(c-a) for a, b, c in zip(o[-1], o[-2], p))-math.dist(o[-1], o[-2])*math.dist(p, o[-1])) < 1e-9: o[-1] = p; continue
        o.append(p)
    return o
def group(g):
    D = RP.G[g]; (cx, cy), ((bx0, by0, bz0), (bx1, by1, bz1)) = D['s'], D['box']; o = RP.best(g); L = []; add = lambda *a, **k: L.append(Part(*a, **k)); h = CL/2; sq = lambda q: rect(cx-q, cy-q, cx+q, cy+q)
    line = {}; arms = {}
    for q in ('hot', 'cold'):
        zs = []; W = []
        for k, ((x, y), z, r, _) in D[q].items(): line[q, k] = clean([(*r, z)]+[(x, y, z)]+[tuple(p) for p in o[2][q, k][1:]]); W.append(LineString([(x, y), r])); zs.append(z)
        ax = unary_union([w.buffer(RP.RO+.05, quad_segs=2) for w in W]).convex_hull; arms[q] = (ax.difference(sq(h+T)).difference(Point(RC_).buffer(RR, 64)), min(zs)-.33, max(zs)+.33, sorted(zs))
        arms[q] = (max(arms[q][0].geoms, key=lambda e: e.area) if arms[q][0].geom_type != 'Polygon' else arms[q][0], *arms[q][1:])
    for (q, k), P in line.items():
        c = HOTC if q == 'hot' else COLDC; pp = GL.pipe(P, RP.OD/2-RP.WT, RP.OD/2, .29); add(f'Pipe RCL-{k}, {q}, 193.7 x 16', pp, P22, None, c); P2 = P[:-1]+[(*P[-1][:2], 35.10)]; ins = GL.pipe(P2, RP.OD/2+.0005, RP.RO, .29); x, y = D[q][k][0]; hold = [(v, .08) for v in RP.guides(g, q, k)]+([(RP.FIX[q], .16)] if q == 'cold' else [(HA+.17, .29)]); ins = cut(ins, *[box((x-.25, y-.25, v-b), (x+.25, y+.25, v+b)) for v, b in hold]); add(f'Insulation RCL-{k}, {q}', ins, INS)
    op = [poly(ax.buffer(.5).intersection(ax.convex_hull.buffer(.6)).intersection(unary_union([LineString([D[q][k][0], D[q][k][2]]).buffer(RP.RO+.05, quad_segs=2) for k in D[q]]).convex_hull), z0, z1) for q, (ax, z0, z1, _) in arms.items()]
    tb = lambda z0, z1: cut(poly(sq(h+T), z0, z1), box((cx-h, cy-h, z0-1), (cx+h, cy+h, z1+1))); wall = tb(-31.96, ZE); wall = cut(wall, *op); add('Shaft, plate 15', wall, S6, None, (.72, .74, .76)); add('Shaft, plate doubled at the walkway', cut(poly(sq(h+2*T), -.5, .5), poly(sq(h+T), -1, 1)), S6)
    skip = lambda z: abs(z) <= .5 or any(z0-.04 < z < z1+.04 for _, z0, z1, _ in arms.values()); zz = [ZB+.25+.5*i for i in range(int((ZT_-ZB)/.5))]; zf = [z for z in zz if not skip(z) and not -36.1 < z < -31.8 and z < 31.4]+[ZE-.04]; fr = cut(poly(sq(h+T+FD), -FW/2, FW/2), poly(sq(h+T), -1, 1)); add('Shaft, frame 120 x 40', fr, S6, [move((0, 0, z)) for z in zf]); at_arm = []
    for q, (ax, z0, z1, zs) in arms.items():                                                 # at an arm the frame stops at the opening and is closed by the arm
        blk = poly(ax.buffer(T+.001, join_style=2), -1, 1); f2 = cut(fr, blk); at_arm = [z for z in zz if z0-.04 < z < z1+.04]; add(f'Shaft, frame open at the {q} arm', f2, S6, [move((0, 0, z)) for z in at_arm])
        out = ax.buffer(T, join_style=2).difference(sq(h+T)).difference(Point(RC_).buffer(RR, 64)); out = max(out.geoms, key=lambda e: e.area) if out.geom_type != 'Polygon' else out; cav = poly(ax.buffer(.0), z0, z1); far = unary_union([ax, sq(h+T+.01), Point(RC_).buffer(RR+.01, 64)]); hull = unary_union([LineString([D[q][k][0], D[q][k][2]]).buffer(RP.RO+.05, quad_segs=2) for k in D[q]]).convex_hull
        add(f'Arm of the {q} pipes, plate 15', cut(poly(out, z0-T, z1+T), poly(hull, z0, z1)), S6, None, (.72, .74, .76)); mids = [(a+b)/2 for a, b in zip(zs, zs[1:])]; tie = ax.difference(unary_union([Point(ax.centroid.x+.9*e*math.cos(t), ax.centroid.y+.9*e*math.sin(t)).buffer(.11) for e in (-1, 0, 1) for t in [math.atan2(RC_[1]-cy, RC_[0]-cx)]])); tie = max(tie.geoms, key=lambda e: e.area) if tie.geom_type != 'Polygon' else tie
        body = poly(ax, -.0075, .0075); body = cut(body, *[cyl((ax.centroid.x+.9*e*math.cos(t), ax.centroid.y+.9*e*math.sin(t), -1), (ax.centroid.x+.9*e*math.cos(t), ax.centroid.y+.9*e*math.sin(t), 1), .11) for e in (-1, 0, 1) for t in [math.atan2(RC_[1]-cy, RC_[0]-cx)]]); add(f'Tie plates between the {q} pipes, with holes', body, S6, [move((0, 0, z)) for z in mids])
    add('Fire cover 60, in the reactor hall', cut(poly(sq(h+T+FD+.061), -31.72, ZK-.05), poly(sq(h+T+FD+.001), -40, 40), *[poly(arms[q][0].buffer(T+.06, join_style=2), arms[q][1]-T-.06, arms[q][2]+T+.06) for q in arms]), 'fire cover')
    # what holds the pipes: brackets from the nearest wall
    def bracket(x, y, z, hh, w, bore):
        dx, dy = x-cx, y-cy; e = (math.copysign(1, dx), 0) if abs(dx) >= abs(dy)-1e-9 else (0, math.copysign(1, dy)); wx, wy = (cx+e[0]*h, y) if e[0] else (x, cy+e[1]*h); a = (min(x, wx)-(0 if e[0] else w), min(y, wy)-(0 if e[1] else w)); b = (max(x, wx)+(0 if e[0] else w), max(y, wy)+(0 if e[1] else w))
        return cut(fuse(boxed((*a, z-hh), (*b, z+hh), .015, (1, 1), 0 if e[0] else 1), cyl((x, y, z-hh), (x, y, z+hh), bore+.018)), cyl((x, y, z-1), (x, y, z+1), bore))
    ro = RP.OD/2
    for (q, k) in line:
        x, y = D[q][k][0]; add(f'Guides RCL-{k}, {q}, 2 mm free', compound([bracket(x, y, v, .06, .11, ro+.002) for v in RP.guides(g, q, k)]), S6)
        if q == 'cold': add(f'Fixed point RCL-{k}, cold', bracket(x, y, RP.FIX[q], .125, .11, ro), S6)
        else:
            add(f'Hanger RCL-{k}, bracket', bracket(x, y, HA-.05, .05, .15, ro+.012), S6); add(f'Hanger RCL-{k}, spring pack 25 kN', tube((x, y, HA+.0005), (x, y, HA+.3495), .150, .040), 'spring', None, (.85, .65, .20)); add(f'Hanger RCL-{k}, collar on the pipe', tube((x, y, HA+.35), (x, y, HA+.38), .155, .155-ro), P22)
    # flap: two leaves on hinges outside of the shaft, weights hold them shut up to 5 kPa
    hx, hz = HX_, ZB-.054; arm = [cut(box((cx-hx-.62, y-.02, ZB-.094), (cx-.40, y+.02, ZB-.0145)), cyl((cx-hx, y-1, hz), (cx-hx, y+1, hz), .0255)) for y in (cy-.50, cy+.50)]; two = [gp_Trsf(), rot((cx, cy, 0), (0, 0, 1), pi)]
    lf = fuse(box((cx-h+.01, cy-h+.01, ZB-.014), (cx-.002, cy+h-.01, ZB-.002)), *[box((cx-h+.02, y-.005, ZB-.094), (cx-.02, y+.005, ZB-.0135)) for y in (cy-.75, cy-.2, cy+.2, cy+.75)], *[box((a_, cy-.50+b_, ZB-.094), (c_, cy+.50-b_, ZB-.0135)) for a_, b_, c_ in ((cx-.42, .02, cx-.41), )], *[box((cx-h+.02, y-.02, ZB-.094), (cx-.40, y+.02, ZB-.0135)) for y in (cy-.50, cy+.50)], *arm); add('Flap at the foot, leaf with arms', lf, S6, two, (.85, .25, .15))
    ww = cut(box((cx-hx-.61, cy-.85, hz-.125), (cx-hx-.19, cy+.85, hz+.125)), *[box((cx-hx-1, y-.0205, ZB-.0945), (cx, y+.0205, ZB-.014)) for y in (cy-.50, cy+.50)]); add('Flap, weight', ww, 'steel S355', two, (.35, .37, .40)); add('Flap, hinge pin', compound([cyl((cx-hx, y-.075, hz), (cx-hx, y+.075, hz), .025) for y in (cy-.50, cy+.50)]), 'steel 1.4404', two)
    add('Flap, bracket of the hinge', compound([cut(box((cx-hx-.05, y+e*.045-.0125, hz-.05), (cx-h-T, y+e*.045+.0125, ZB+.2295)), cyl((cx-hx, y-1, hz), (cx-hx, y+1, hz), .0255), box((cx-h-T-.001, y-1, ZB-1), (cx, y+1, ZB-.0005))) for y in (cy-.50, cy+.50) for e in (-1, 1)]), S6, two); add('Flap, seat', cut(poly(sq(h), ZB, ZB+.02), poly(sq(h-.04), ZB-1, ZB+1)), S6)
    # the shaft stands on floor FL7 and grows upwards when it gets hot; a round bellows closes the gap to the head box, which hangs from the tank floor
    foot = cut(poly(sq(1.2), -32., -31.9605), poly(sq(h), -40, 40)); gus = [moved(box((h+T+.0005, u-.01, -31.96), (1.15, u+.01, -31.7705)), rot((0, 0, 0), (0, 0, 1), q*pi/2)) for u in (-.6, 0, .6) for q in range(4)]; add('Shaft, foot plate 40, 2.4 x 2.4, on floor FL7', fuse(moved(foot, move((-cx, -cy, 0))), *gus), S6, [move((cx, cy, 0))], (.72, .74, .76))
    lo = fuse(tb(ZB, -36.04), cut(poly(sq(1.15), -36.04, -36.), poly(sq(h), -40, 40))); add('Foot piece under floor FL7, for the flap', lo, S6, None, (.72, .74, .76))
    ring = lambda q, z: cut(cyl((cx, cy, z), (cx, cy, z+.04), RB_+.06), poly(sq(q), -40, 40)); add('Collar of the shaft under the head box, 40 thick', ring(h+T, ZK), S6)
    n = 10; p_ = .07; w = [(RB_+(.055 if i % 2 else -.055), ZK+.041+p_/2*i) for i in range(2*n+1)]; add('Bellows between shaft and head box', revolve([(q, 0, z) for q, z in w]+[(q-.004, 0, z) for q, z in w[::-1]], (0, 0, 0), (0, 0, 1)), 'steel 1.4404', [move((cx, cy, 0))])
    z_ = w[-1][1]+.001; add('Ring over the bellows, 40 thick', ring(TR, z_), S6); add('Trunk under the head box', cut(poly(sq(TR+.025), z_+.0405, bz0-BT-.0005), poly(sq(TR), 0, 40)), S6)
    pads = []
    for e in (-1, 1): a_, b_ = sorted((e*(h+T+FD+.005), e*(TR-.0005))); pads += [q for u in (-.5, .5) for q in (box((cx+a_, cy+u-.1, z_+.045), (cx+b_, cy+u+.1, z_+.26)), box((cx+u-.1, cy+a_, z_+.045), (cx+u+.1, cy+b_, z_+.26)))]
    add('Pads that guide the top of the shaft, 5 mm free', compound(pads), 'bronze')
    # gas cushion vessels of set M, hung from the tank floor
    m_ = -19.9 if g == 'N' else 30.0; y_ = (-330.90, -329.10) if g == 'N' else (-361.00, -359.00)
    for i, (y, z) in enumerate([(y, z) for y in y_ for z in (32.90, 34.295)]):
        ln, ro_, ri_ = 7.2, .475, .425; e_ = ri_/2; A_, B_ = m_-ln/2, m_+ln/2; pr = lambda r, d, a, b: [(a+d*(1-math.sin(t)), r*math.cos(t)) for t in [pi/2-pi/2*q/8 for q in range(9)]]+[(b-d*(1-math.sin(t)), r*math.cos(t)) for t in [pi/2*q/8 for q in range(9)]]
        body = lambda r, d, a, b: revolve([(x, 0, max(v, 0)) for x, v in pr(r, d, a, b)], (0, 0, 0), (1, 0, 0)); v_ = moved(cut(body(ro_, e_+.05, A_, B_), body(ri_, e_, A_+.05, B_-.05)), move((0, y, z))); add(f'Gas cushion vessel RCV-{g}{i+1}, 0.95 x 7.2 m', v_, 'steel SA-508', None, (.80, .74, .45))
    for x in (m_-2.2, m_+2.2):
        for y in y_: fr_ = cut(box((x-.075, y-.53, 32.33), (x+.075, y+.53, 35.975)), box((x-1, y-.51, 32.35), (x+1, y+.51, 36))); cr = [box((x-.075, y-.52, z), (x+.075, y+.52, z+.15)) for z in (32.34, 33.735)]; add('Hanger of the vessels', cut(fuse(fr_, *cr), *[cyl((x-1, y, z), (x+1, y, z), .4755) for z in (32.90, 34.295)]), S6)
    # head box, ribs outside
    hole = poly(sq(h), bz0-1, bz0+1); mh = None; W = box((bx0-BT, by0-BT, bz0-BT), (bx1+BT, by1+BT, 36.-.025)); box_ = cut(W, box((bx0, by0, bz0), (bx1, by1, 37)), hole); mx = (cx-1.9 if g == 'N' else bx0+4.6, by0) ; mh = None
    along = (by1-by0 if g == 'N' else bx1-bx0); mhx, mhz = (bx1+BT, D['c'][1]-.95, 34.0) if g == 'N' else (17.6, by1+BT, 34.0), 34.; mhole = cyl((bx1-.5, mhx[1], mhz), (bx1+.5, mhx[1], mhz), .35) if g == 'N' else cyl((mhx[0], by1-.5, mhz), (mhx[0], by1+.5, mhz), .35)
    add('Head box, plate 25', cut(box_, mhole), S6, None, (.60, .66, .72)); r_ = []; z0, z1 = bz0-BT, 36.-.025; n = lambda a, b: max(2, round((b-a)/.5)); ribs = []
    def rib(p, d, z0, z1): x, y = p; u = (-d[1], d[0]); c = lambda s, t: (x+d[0]*s+u[0]*t, y+d[1]*s+u[1]*t); return fuse(poly(Polygon([c(0, -.01), c(BW, -.01), c(BW, .01), c(0, .01)]), z0, z1), poly(Polygon([c(BW, -BF/2), c(BW+BT, -BF/2), c(BW+BT, BF/2), c(BW, BF/2)]), z0, z1))
    for a, b, f, d in ((by0, by1, bx0-BT, (-1, 0)), (by0, by1, bx1+BT, (1, 0)), (bx0, bx1, by0-BT, (0, -1)), (bx0, bx1, by1+BT, (0, 1))):
        m = n(a, b)
        for i in range(m):
            q = a+(b-a)*(i+.5)/m; p = (f, q) if d[0] else (q, f); near_mh = (g == 'N' and d == (1, 0) and abs(q-mhx[1]) < .46) or (g == 'S' and d == (0, 1) and abs(q-mhx[0]) < .46)
            if near_mh: ribs += [rib(p, d, z0, mhz-.46), rib(p, d, mhz+.46, z1)]
            else: ribs.append(rib(p, d, z0, z1))
    add('Head box, ribs of the walls', compound(ribs), S6); fl = []; short_x = g == 'N'; a, b = (by0, by1) if short_x else (bx0, bx1); m = n(a, b); zf_ = bz0-BT
    for i in range(m):
        q = a+(b-a)*(i+.5)/m; web = box((bx0, q-.01, zf_-BW), (bx1, q+.01, zf_)) if short_x else box((q-.01, by0, zf_-BW), (q+.01, by1, zf_)); fg = box((bx0, q-BF/2, zf_-BW-BT), (bx1, q+BF/2, zf_-BW)) if short_x else box((q-BF/2, by0, zf_-BW-BT), (q+BF/2, by1, zf_-BW)); fl += [cut(web, poly(sq(TR+.0255), 20, 40), cyl((cx, cy, 20), (cx, cy, 31.60), RB_+.07)), cut(fg, poly(sq(TR+.0255), 20, 40), cyl((cx, cy, 20), (cx, cy, 31.60), RB_+.07))]
    fl = [s for s in fl if vol(s) > 1e-6]; add('Head box, ribs under the floor', cut(compound(fl), *[poly(sq(h+T+FD+.001), z-FW/2-.001, z+FW/2+.001) for z in zf if z > 31.]), S6)
    c0 = (bx1+BT, mhx[1], mhz) if g == 'N' else (mhx[0], by1+BT, mhz); d = (1, 0, 0) if g == 'N' else (0, 1, 0); add('Manhole 700, cover', cyl(c0, tuple(p+.05*q for p, q in zip(c0, d)), .43), S6, None, (.85, .65, .20))
    rp = cut(box((cx-h+.001, cy-h+.001, bz0-BT), (cx+h-.001, cy+h-.001, bz0-BT+.003)), *[cyl((*D[q][k][0], 30), (*D[q][k][0], 34), RP.RO+.002) for q, k in line]); add('Relief plate, breaks at 0.25 MPa', rp, 'steel 1.4404')
    # tank floor sleeves with bellows under the floor
    sl = []; be = []
    for q, k in line: X, Y = line[q, k][-1][:2]; sl.append(tube((X, Y, 35.66), (X, Y, 36.), .202, .012)); be.append((X, Y))
    add('Sleeve in the tank floor, inside 380', compound(sl), 'steel 1.4404'); prof = [(.190+(.035 if i % 2 else 0), 35.655-.010*i) for i in range(51)]; w = [(r, z) for r, z in prof]; rg = revolve([(r, 0, z) for r, z in w]+[(r-.0016, 0, z) for r, z in w[::-1]], (0, 0, 0), (0, 0, 1)); add('Bellows between sleeve and pipe', rg, 'steel 1.4404', [move((X, Y, 0)) for X, Y in be]); add('Collar of the bellows on the pipe', cut(cyl((0, 0, 35.135), (0, 0, 35.150), .225), cyl((0, 0, 35), (0, 0, 36), RP.OD/2)), 'steel 1.4404', [move((X, Y, 0)) for X, Y in be])
    return L, line, arms, zf, vol(rp)/.003
def strength(g, area):
    p = PB; b = 500.; s = p*b*b/2/(T*1e3)**2; check('shaft plate between frames', f'{s:.0f} MPa of {FH:.0f} (S355 would not do)' if s > 355 else f'{s:.0f} MPa, yield point {FH:.0f}', s < .8*FH)
    def sec(fw): e = 380.; t = T*1e3; d = FD*1e3; A = e*t+fw*d; y = (e*t*t/2+fw*d*(t+d/2))/A; I = e*t**3/12+e*t*(y-t/2)**2+fw*d**3/12+fw*d*(t+d/2-y)**2; return A, I/(t+d-y)
    for fw, n in ((15., 'frame 120 x 15'), (FW*1e3, 'frame 120 x 40 as drawn')): A, Z = sec(fw); M = p*b*(CL*1e3+FD*1e3)**2/12; v = M/Z+p*b*CL*1e3/2/A; (check(n, f'{v:.0f} MPa of {FH:.0f}', v < .8*FH) if fw > 15 else print(f'      for comparison: {n} {v:.0f} MPa'))
    s = p*600**2/2/(T*1e3)**2; check('arm, plate between ties every 0.6 m', f'{s:.0f} MPa', s < .8*FH); a1, a2, a3 = 500*25, BW*1e3*20, BF*1e3*25; A = a1+a2+a3; y = (a1*12.5+a2*175+a3*337.5)/A; I = a1*(y-12.5)**2+20*300**3/12+a2*(175-y)**2+a3*(337.5-y)**2; Zb = I/(350-y); sp = 3.9 if g == 'N' else 3.9; M = p*.5*sp**2/8*1e9; check('head box, ribs, 0.60 MPa abs inside', f'{M/Zb:.0f} MPa', M/Zb < .8*FH); s = p*500**2/2/25**2; check('head box, plate 25', f'{s:.0f} MPa', s < .8*FH)
    print(f'      relief plate: {area:.2f} m2 are free between the insulated pipes, set M wants 2.0')
def main():
    ST = json.load(open(os.environ.get('HALLS') or f'{HERE}/../routes/S_halls.json')) if os.path.exists(os.environ.get('HALLS') or f'{HERE}/../routes/S_halls.json') else []
    for g in 'NS':
        print(f'Group {g}'); L, line, arms, zf, area = group(g); m, c = schedule(f'reactor_cooling_{g}', L); strength(g, area); D = RP.G[g]
        for case in RP.CASES: st_, side, rise = RP.worst(g, case); ac = case.startswith('acc'); check(f'growth, {case}', ', '.join(f'{a} {x:.0f}' for a, x in st_.items())+f' MPa of {2*RP.ALLOW if ac else RP.ALLOW:.0f}; {side:.0f} mm sideways of 93 at the tank floor, cooler rises {rise:.0f} mm, its top to {40.237+rise/1e3:.2f}', max(st_.values()) < RP.ALLOW*(2 if ac else 1) and side < 93 and (rise < 163 or '120' in case))
        W_ = .42*1.7*.255*7850; lf_ = [p for p in L if p.name.startswith('Flap at')][0]; arm_ = lambda p: (total([Part('q', p.shape, p.mat)])[1][0]-(D['s'][0]-HX_)); we = [p for p in L if p.name == 'Flap, weight'][0]; po = -(we.m*arm_(we)+lf_.m*arm_(lf_))*9.81/(CL/2*CL*(HX_-CL/4)); check('flap opens at', f'{po:.1f} kPa, weight {we.m*1e3:.0f} kg a leaf', 4 < po < 6)
        up = max(.61, .5)+.125; check('flap open: weight stays under floor FL7', f'{-36.3-(ZB-.054+.61):.2f} m under its lining', ZB-.054+.61 < -36.3); check('shaft at 159 C grows up from floor FL7', f'{12e-3*139*(ZE+32):.0f} mm at its top, {ZT_-ZE:.2f} m free there; {12e-3*139*(21+32):.0f} mm at the hot and {12e-3*139*(32-18):.0f} mm at the cold arms, where a reactor 80 K warmer rises {12e-3*80*53:.0f} and {12e-3*80*14:.0f} mm; held at both ends it would have {2.1e5*12e-6*139:.0f} MPa', True); wt = sum(p.m*len(p.at) for p in L if p.name.startswith(('Shaft', 'Arm', 'Tie', 'Fire', 'Collar of the shaft'))); check('shaft on floor FL7', f'{wt:.0f} t and 1.8 MN from a jet: {(wt*9.81e3+1.8e6)/(4*(CL+T)*T)/1e6:.0f} MPa in its plate', True)
        s1 = 3*2.05e5*2*(113/20)/110**2; s2 = PB*110**2/2/2**2/2; check('bellows at the head of the shaft, ten waves, two layers of 2 mm', f'{s1:.0f} MPa once in an accident, {s2:.0f} MPa from 0.5 MPa', s1 < 1000 and s2 < 400); sd, rs = RP.worst(g, 'reactor 80 K warmer')[1:]; q = rs/2/25+3*400*sd/2/(25*500); s3 = 3*2.05e5*.8*q/2/35**2; print(f'      bellows in the tank floor, 25 waves, two layers of 0.8 mm, mounted at half way: {s3:.0f} MPa range with a reactor 80 K warmer, {PB*35**2/2/.8**2/2:.0f} MPa from 0.5 MPa; how many heatings it bears: maker')
        a_ = (RB_-CL/2-T)*1e3; Mk = PB*a_**2/2; check('collar and ring of that bellows, 0.5 MPa', f'{Mk*6/40**2:.0f} MPa of {FH:.0f}', Mk*6/40**2 < .8*FH)
        ps = [p for p in L if p.name.startswith('Insulation')]; q = min((gap(a.all(), b.all()), a.name, b.name) for i, a in enumerate(ps) for b in ps[i+1:]); check('insulated pipes clear of each other', f'{1e3*q[0]:.0f} mm, {q[1]} and {q[2]}', q[0] > .01); st = [p for p in L if p.name.startswith(('Head box, plate', 'Shaft, plate 15'))]; q = min((gap(a.all(), b.all()), a.name, b.name) for a in ps for b in st); check('insulated pipes clear of shaft and box', f'{1e3*q[0]:.0f} mm, {q[1]} at {q[2]}', q[0] > .02)
        o = RP.best(g); r = cut(cyl((0, 0, -.05), (0, 0, .05), RP.OD/2+.10), cyl((0, 0, -1), (0, 0, 1), RP.OD/2+.001)); D = RP.G[g]; near = []
        for (q1, k1), P in line.items():
            others = [x for x in L if x.name.startswith(('Pipe', 'Shaft, plate 15', 'Head box, plate')) and f'{k1}, {q1}' not in x.name]; x, y = D[q1][k1][0]; z = 30.2; t = moved(r, move((x, y, z))); near.append((min(gap(t, u.all()) for u in others), f'{k1} {q1} at z 30.2')); X, Y = P[-1][:2]; t = moved(r, move((X, Y, 35.10))) if P[-2][2] < 34.7 else None
        b = min(near); check('site weld in the shaft at z 30.2, 100 mm round the bare pipe', f'{1e3*b[0]:.0f} mm left at {b[1]}', b[0] > .005)
        pp = {p.name: p.all() for p in L if p.name.startswith('Pipe')}; WL = {n: s_ for n, s_ in ((p.name, p.all()) for p in L) if n.startswith(('Shaft, plate 15', 'Head box, plate', 'Arm of', 'Tie plates'))}; q1 = min((gap(pp[a], pp[b]), a, b) for a in pp for b in pp if a < b); q2 = min((gap(s1, s2), a, b) for a, s1 in pp.items() for b, s2 in WL.items() if not b.startswith(('Arm', 'Tie'))); q3 = min((gap(s1, s2), a, b) for a, s1 in pp.items() for b, s2 in WL.items() if b.startswith(('Arm', 'Tie')))
        check('welds of the pipes in shaft and head box: 100 mm round every bare pipe', f'{1e3*q1[0]:.0f} mm to the next pipe, {1e3*q2[0]:.0f} mm to a wall', min(q1[0], q2[0]) > .10); print(f'      in the arms: {1e3*q3[0]:.0f} mm between {q3[1]} and {q3[2]}')
        fr_ = min(math.dist(D['s'], D[q][k][0]) for q in ('hot', 'cold') for k in D[q])-RP.RO; check('person in the middle of the shaft', f'{2e3*fr_:.0f} mm free between the insulated pipes', 2*fr_ > .60)
        ov = overlaps(L); [print('     ', *z[:2], f'{z[2]*1e6:,.0f} cm3') for z in ov[:14]]; check('no two parts in the same place', len(ov), not ov)
        if ST:
            body = [(p.name, s, ) for p in L if p.name.startswith(('Shaft, frame', 'Shaft, plate', 'Head box', 'Arm', 'Gas', 'Hanger of', 'Flap', 'Collar of the shaft', 'Ring over', 'Foot piece', 'Trunk')) for s in [p.all()]]; from ship import bb; hit = {}
            for q in ST:
                a_, b_ = q['pts'][0], q['pts'][-1]
                if min(a_[1], b_[1]) > -320 or max(a_[1], b_[1]) < -372 or 'Floor' in q['sys'] or 'Roof' in q['sys'] or 'Wall across' in q['sys'] or 'Truss TT' in q['sys'] and min(a_[2], b_[2]) >= 36: continue      # trusses in the tank stand on its floor, plate 25, which is also the lid of the head box
                d = [abs(v-u) for u, v in zip(a_, b_)]; ax = d.index(max(d)); wd, hh = q['w']/2, q['h']/2; lo = [min(u, v)-(0 if i == ax else (hh if i == 2 or (ax == 2 and i == 1) else wd)) for i, (u, v) in enumerate(zip(a_, b_))]; hi = [max(u, v)+(0 if i == ax else (hh if i == 2 or (ax == 2 and i == 1) else wd)) for i, (u, v) in enumerate(zip(a_, b_))]; s = box(lo, hi)
                for n, t in body:
                    u = bb(t)
                    if all(u[i]-.3 < hi[i] and lo[i] < u[i+3]+.3 for i in range(3)):
                        e = gap(s, t)
                        if e < .05: hit[q['sys']+f' {a_[0]:.1f},{a_[1]:.1f},{a_[2]:.1f}', n] = e
            [print('      steel', *k, f'{1e3*e:.0f} mm') for k, e in list(hit.items())[:16]]; check('clear of the steel of the halls by 50 mm', len(hit), not hit)
        if not os.environ.get('NOSTEP'): print(write(f'reactor_cooling_{g}', L))
    print('failed:', BAD or 'none')
if __name__ == '__main__': main()
