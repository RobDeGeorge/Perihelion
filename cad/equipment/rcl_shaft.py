"""Shafts, arms and head boxes of the reactor cooling, both groups, with the eight pipes of each, ship axes. Places from set M (M_rcl_cad.csv, 1c4aa9d); frames, box ribs, ties, brackets, seals: own first design.
usage: python rcl_shaft.py   (NOSTEP=1: checks only)   writes step/reactor_cooling_{N,S}.step"""
from kit import *
import json, rcl_pipes as RP, gas_loop as GL
from generators import overlaps
from shapely.geometry import LineString, Polygon, Point, box as rect; from shapely.ops import unary_union
S6, P22, INS = 'steel S690QL', 'steel P22', 'mineral wool'; MAT.update({P22: (7850., (.75, .30, .22)), INS: (120., (.86, .84, .76)), 'fire cover': (350., (.80, .80, .78)), 'steel 1.4404': (7950., (.80, .82, .84))}); HOTC, COLDC = (.80, .28, .20), (.28, .45, .75)
CL, T, FD, FW = 1.70, .015, .120, .040; ZT_, ZB = 32., -37.; RC_ = (0., -344.); RR = 13.2; FH = 690.; BAD = []; PB = .50     # clear width, plate, frame depth and width; MPa over the hall in a burst (0.60 abs); accident: yield point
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
        c = HOTC if q == 'hot' else COLDC; pp = GL.pipe(P, RP.OD/2-RP.WT, RP.OD/2, .29); add(f'Pipe RCL-{k}, {q}, 193.7 x 16', pp, P22, None, c); P2 = P[:-1]+[(*P[-1][:2], 35.20)]; ins = GL.pipe(P2, RP.OD/2+.0005, RP.RO, .29); x, y = D[q][k][0]; ins = cut(ins, box((x-.25, y-.25, RP.ZA-.16), (x+.25, y+.25, RP.ZA+.16))); add(f'Insulation RCL-{k}, {q}', ins, INS)
    op = [poly(ax.buffer(.5).intersection(ax.convex_hull.buffer(.6)).intersection(unary_union([LineString([D[q][k][0], D[q][k][2]]).buffer(RP.RO+.05, quad_segs=2) for k in D[q]]).convex_hull), z0, z1) for q, (ax, z0, z1, _) in arms.items()]
    wall = cut(poly(sq(h+T), ZB, ZT_), box((cx-h, cy-h, ZB-1), (cx+h, cy+h, ZT_+1))); wall = cut(wall, *op); add('Shaft, plate 15', wall, S6, None, (.72, .74, .76)); add('Shaft, plate doubled at the walkway', cut(poly(sq(h+2*T), -.5, .5), poly(sq(h+T), -1, 1)), S6)
    skip = lambda z: abs(z) <= .5 or any(z0-.04 < z < z1+.04 for _, z0, z1, _ in arms.values()); zz = [ZB+.25+.5*i for i in range(int((ZT_-ZB)/.5))]; zf = [z for z in zz if not skip(z)]; fr = cut(poly(sq(h+T+FD), -FW/2, FW/2), poly(sq(h+T), -1, 1)); add('Shaft, frame 120 x 40', fr, S6, [move((0, 0, z)) for z in zf]); at_arm = []
    for q, (ax, z0, z1, zs) in arms.items():                                                 # at an arm the frame stops at the opening and is closed by the arm
        blk = poly(ax.buffer(T+.001, join_style=2), -1, 1); f2 = cut(fr, blk); at_arm = [z for z in zz if z0-.04 < z < z1+.04]; add(f'Shaft, frame open at the {q} arm', f2, S6, [move((0, 0, z)) for z in at_arm])
        out = ax.buffer(T, join_style=2).difference(sq(h+T)).difference(Point(RC_).buffer(RR, 64)); out = max(out.geoms, key=lambda e: e.area) if out.geom_type != 'Polygon' else out; cav = poly(ax.buffer(.0), z0, z1); far = unary_union([ax, sq(h+T+.01), Point(RC_).buffer(RR+.01, 64)]); hull = unary_union([LineString([D[q][k][0], D[q][k][2]]).buffer(RP.RO+.05, quad_segs=2) for k in D[q]]).convex_hull
        add(f'Arm of the {q} pipes, plate 15', cut(poly(out, z0-T, z1+T), poly(hull, z0, z1)), S6, None, (.72, .74, .76)); mids = [(a+b)/2 for a, b in zip(zs, zs[1:])]; tie = ax.difference(unary_union([Point(ax.centroid.x+.9*e*math.cos(t), ax.centroid.y+.9*e*math.sin(t)).buffer(.11) for e in (-1, 0, 1) for t in [math.atan2(RC_[1]-cy, RC_[0]-cx)]])); tie = max(tie.geoms, key=lambda e: e.area) if tie.geom_type != 'Polygon' else tie
        body = poly(ax, -.0075, .0075); body = cut(body, *[cyl((ax.centroid.x+.9*e*math.cos(t), ax.centroid.y+.9*e*math.sin(t), -1), (ax.centroid.x+.9*e*math.cos(t), ax.centroid.y+.9*e*math.sin(t), 1), .11) for e in (-1, 0, 1) for t in [math.atan2(RC_[1]-cy, RC_[0]-cx)]]); add(f'Tie plates between the {q} pipes, with holes', body, S6, [move((0, 0, z)) for z in mids])
    add('Fire cover 60, in the reactor hall', cut(poly(sq(h+T+FD+.061), -32., ZT_-.40), poly(sq(h+T+FD+.001), -40, 40), *[poly(arms[q][0].buffer(T+.06, join_style=2), arms[q][1]-T-.06, arms[q][2]+T+.06) for q in arms]), 'fire cover')
    # fixed points: bracket from the nearest wall to a collar on the pipe
    for (q, k) in line:
        x, y = D[q][k][0]; dx, dy = x-cx, y-cy; e = (math.copysign(1, dx), 0) if abs(dx) >= abs(dy)-1e-9 else (0, math.copysign(1, dy)); wx, wy = (cx+e[0]*h, y) if e[0] else (x, cy+e[1]*h); w = .11; a = (min(x, wx)-(0 if e[0] else w), min(y, wy)-(0 if e[1] else w)); b = (max(x, wx)+(0 if e[0] else w), max(y, wy)+(0 if e[1] else w)); br = cut(boxed((*a, RP.ZA-.125), (*b, RP.ZA+.125), .020, (1, 1), 0 if e[0] else 1), cyl((x, y, RP.ZA-1), (x, y, RP.ZA+1), RP.OD/2)); add(f'Fixed point RCL-{k}, {q}', cut(fuse(br, tube((x, y, RP.ZA-.125), (x, y, RP.ZA+.125), RP.OD/2+.018, .018)), cyl((x, y, RP.ZA-1), (x, y, RP.ZA+1), RP.OD/2)), S6)
    # flap
    lf = fuse(box((cx-h+.01, cy-h+.01, ZB-.014), (cx-.002, cy+h-.01, ZB-.002)), *[box((cx-h+.02, y-.005, ZB-.094), (cx-.02, y+.005, ZB-.014)) for y in (cy-.6, cy-.2, cy+.2, cy+.6)]); add('Flap at the foot, leaf', lf, S6, [gp_Trsf(), rot((cx, cy, 0), (0, 0, 1), pi)], (.85, .25, .15)); add('Flap, seat', cut(poly(sq(h), ZB, ZB+.02), poly(sq(h-.04), ZB-1, ZB+1)), S6)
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
        q = a+(b-a)*(i+.5)/m; web = box((bx0, q-.01, zf_-BW), (bx1, q+.01, zf_)) if short_x else box((q-.01, by0, zf_-BW), (q+.01, by1, zf_)); fg = box((bx0, q-BF/2, zf_-BW-BT), (bx1, q+BF/2, zf_-BW)) if short_x else box((q-BF/2, by0, zf_-BW-BT), (q+BF/2, by1, zf_-BW)); fl += [cut(web, poly(sq(h+T), 20, 40)), cut(fg, poly(sq(h+T), 20, 40))]
    fl = [s for s in fl if vol(s) > 1e-6]; add('Head box, ribs under the floor', cut(compound(fl), *[poly(sq(h+T+FD+.001), z-FW/2-.001, z+FW/2+.001) for z in zf if z > 31.]), S6)
    c0 = (bx1+BT, mhx[1], mhz) if g == 'N' else (mhx[0], by1+BT, mhz); d = (1, 0, 0) if g == 'N' else (0, 1, 0); add('Manhole 700, cover', cyl(c0, tuple(p+.05*q for p, q in zip(c0, d)), .43), S6, None, (.85, .65, .20))
    rp = cut(box((cx-h+.001, cy-h+.001, bz0-BT), (cx+h-.001, cy+h-.001, bz0-BT+.003)), *[cyl((*D[q][k][0], 30), (*D[q][k][0], 34), RP.RO+.002) for q, k in line]); add('Relief plate, breaks at 0.25 MPa', rp, 'steel 1.4404')
    # tank floor sleeves with bellows under the floor
    sl = []; be = []
    for q, k in line: X, Y = line[q, k][-1][:2]; sl.append(tube((X, Y, 35.66), (X, Y, 36.), .162, .012)); be.append((X, Y))
    add('Sleeve in the tank floor, inside 300', compound(sl), 'steel 1.4404'); prof = [(.150+(.022 if i % 2 else 0), 35.655-.012*i) for i in range(30)]; w = [(r, z) for r, z in prof]; rg = revolve([(r, 0, z) for r, z in w]+[(r-.0016, 0, z) for r, z in w[::-1]], (0, 0, 0), (0, 0, 1)); add('Bellows between sleeve and pipe', rg, 'steel 1.4404', [move((X, Y, 0)) for X, Y in be]); add('Collar of the bellows on the pipe', cut(cyl((0, 0, 35.285), (0, 0, 35.300), .175), cyl((0, 0, 35), (0, 0, 36), RP.OD/2)), 'steel 1.4404', [move((X, Y, 0)) for X, Y in be])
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
        print(f'Group {g}'); L, line, arms, zf, area = group(g); m, c = schedule(f'reactor_cooling_{g}', L); strength(g, area); o = RP.best(g); v = [RP.upper(g, k, o[2], RP.ZA) for k in RP.G[g]['hot']]; a = [max(RP.lower(g, q, k, RP.ZA)[0] for k in RP.G[g][q]) for q in ('hot', 'cold')]
        check(f'growth, fixed at z {RP.ZA:.0f}', f'head box {max(max(x[:2]) for x in v):.0f}, hot arms {a[0]:.0f}, cold arms {a[1]:.0f} MPa of {RP.ALLOW:.0f}', max(a+[max(x[:2]) for x in v]) < RP.ALLOW); check('pipes in the sleeves of the tank floor', f'{max(max(x[2].values()) for x in v):.0f} mm sideways of 53, cooler rises {max(x[3] for x in v):.0f} mm', max(max(x[2].values()) for x in v) < 53)
        ps = [p for p in L if p.name.startswith('Insulation')]; q = min((gap(a.all(), b.all()), a.name, b.name) for i, a in enumerate(ps) for b in ps[i+1:]); check('insulated pipes clear of each other', f'{1e3*q[0]:.0f} mm, {q[1]} and {q[2]}', q[0] > .01); st = [p for p in L if p.name.startswith(('Head box, plate', 'Shaft, plate 15'))]; q = min((gap(a.all(), b.all()), a.name, b.name) for a in ps for b in st); check('insulated pipes clear of shaft and box', f'{1e3*q[0]:.0f} mm, {q[1]} at {q[2]}', q[0] > .02)
        r = cut(cyl((0, 0, -.05), (0, 0, .05), RP.OD/2+.10), cyl((0, 0, -1), (0, 0, 1), RP.OD/2+.001)); D = RP.G[g]; near = []
        for (q1, k1), P in line.items():
            others = [x for x in L if x.name.startswith(('Pipe', 'Shaft, plate 15', 'Head box, plate')) and f'{k1}, {q1}' not in x.name]; x, y = D[q1][k1][0]; z = 31.; t = moved(r, move((x, y, z))); near.append((min(gap(t, u.all()) for u in others), f'{k1} {q1} at z 31')); X, Y = P[-1][:2]; t = moved(r, move((X, Y, 35.10))) if P[-2][2] < 34.7 else None
        b = min(near); check('site weld over the fixed point, 100 mm round the bare pipe', f'{1e3*b[0]:.0f} mm left at {b[1]}', b[0] > .005)
        pp = {p.name: p.all() for p in L if p.name.startswith('Pipe')}; WL = {n: s_ for n, s_ in ((p.name, p.all()) for p in L) if n.startswith(('Shaft, plate 15', 'Head box, plate', 'Arm of', 'Tie plates'))}; q1 = min((gap(pp[a], pp[b]), a, b) for a in pp for b in pp if a < b); q2 = min((gap(s1, s2), a, b) for a, s1 in pp.items() for b, s2 in WL.items() if not b.startswith(('Arm', 'Tie'))); q3 = min((gap(s1, s2), a, b) for a, s1 in pp.items() for b, s2 in WL.items() if b.startswith(('Arm', 'Tie')))
        check('welds of the pipes in shaft and head box: 100 mm round every bare pipe', f'{1e3*q1[0]:.0f} mm to the next pipe, {1e3*q2[0]:.0f} mm to a wall', min(q1[0], q2[0]) > .10); print(f'      in the arms: {1e3*q3[0]:.0f} mm between {q3[1]} and {q3[2]}')
        fr_ = min(math.dist(D['s'], D[q][k][0]) for q in ('hot', 'cold') for k in D[q])-RP.RO; check('person in the middle of the shaft', f'{2e3*fr_:.0f} mm free between the insulated pipes', 2*fr_ > .60)
        ov = overlaps(L); [print('     ', *z[:2], f'{z[2]*1e6:,.0f} cm3') for z in ov[:14]]; check('no two parts in the same place', len(ov), not ov)
        if ST:
            body = [(p.name, s, ) for p in L if p.name.startswith(('Shaft, frame', 'Shaft, plate', 'Head box', 'Arm')) for s in [p.all()]]; from ship import bb; hit = {}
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
