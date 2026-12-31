"""What meets the reactor from outside: places, sizes, movements, loads. NOT a design of the reactor: the inside belongs to its maker. The outside is taken from the ship model (source/build_reactor_hall.py).
usage: ROUTES=folder with the newest routes  python reactor_interfaces.py   writes reactor_interfaces.csv, reactor_lead.csv, step/reactor_interfaces.step, pictures/reactor_interfaces.png"""
from kit import *
import json, lead_dump as D, rcl_pipes as RP
YC, F, BAD, G9 = -344., -32., [], 9.81; AL, DT = 12e-6, 120.; RL = .60; ROUT = 1.30; ZHOT, ZCOLD = 13.15, -17.45; LEAD = 'connection, lead'; SPACE = 'space of the maker'
MAT.update({SPACE: (1., (.62, .66, .62)), 'connection, hot': (1., (.80, .20, .12)), 'connection, cold': (1., (.15, .35, .70)), 'connection, drain': (1., (.45, .45, .50)), 'connection, gas': (1., (.90, .55, .10)), 'foot': (7850., (.30, .32, .36))})
def check(n, v, ok): print('  ', 'ok  ' if ok else 'FAIL', n, v, flush=True); ok or BAD.append(n)
up = lambda z: AL*DT*(z-F)*1e3
LOOPS = {n: (k, s, a, yo) for n, k, s, a, yo in (('LL-1 fore starboard', 1, 1, 8., 3.), ('LL-2 aft starboard', 1, -1, 35., 16.), ('LL-3 aft port', -1, -1, 35., 16.), ('LL-4 fore port', -1, 1, 8., 3.))}      # side, fore or aft, angle where it leaves, distance of its way through the wall from y -344
def way(n, z):
    k, s, a, yo = LOOPS[n]; a = math.radians(a); e = lambda r: (k*r*math.cos(a), YC+s*r*math.sin(a), z); return [e(10.3), (k*yo/math.tan(a), YC+s*yo, z), (k*39., YC+s*yo, z)]
def near(P, r0, lim, hide=()):
    """routes of all sets nearer than lim to a way with radius r0"""
    import numpy as np; o = {}; B = os.environ.get('ROUTES') or f'{HERE}/../routes'
    for s in ('S_halls', 'S', 'E', 'F', 'M', 'P', 'T'):
        for q in json.load(open(f'{B}/{s}.json')) if os.path.exists(f'{B}/{s}.json') else []:
            if max(q.get('w', 0), q.get('h', 0)) > 5: continue                              # walls and floors: the way crosses them on purpose
            r = (q.get('d') or max(q['w'], q['h']))/2
            for c, d in zip(q['pts'], q['pts'][1:]):
                if min(c[2], d[2])-r > P[0][2]+r0+lim or max(c[2], d[2])+r < P[0][2]-r0-lim or min(abs(c[0]), abs(d[0])) > 42: continue
                for a, b in zip(P, P[1:]):
                    p = np.array(a)+(np.array(b)-np.array(a))*np.linspace(0, 1, 61)[:, None]; c_, v = np.array(c), np.array(d)-np.array(c); t = np.clip(((p-c_)@v)/max(v@v, 1e-9), 0, 1); g = float(np.linalg.norm(p-c_-v*t[:, None], axis=1).min())-r-r0
                    if g < lim: k = f"{q['sys']} {q['tag']}"; o[k] = min(o.get(k, 9.), g)
    return o
def main():
    ro = D.RHO(1380.); pz = lambda z: ro*G9*max(0., D.LEVEL-z)/1e6; R = []; L = []; add = lambda *a, **k: L.append(Part(*a, **k)); row = lambda *a: R.append(a); pol = lambda r, w, z: (r*math.cos(w), YC+r*math.sin(w), z)
    body = revolve([(0, YC, -28), (10., YC, -28), (10., YC, F), (13.6, YC, F), (13.6, YC, F+2.6), (13.2, YC, F+3), (11.6, YC, F+3.2), (10.8, YC, F+6), (9.4, YC, F+8), (8.6, YC, F+8.4), (5.6, YC, F+8.4), (5.6, YC, 25), (9, YC, 25), (9.6, YC, 25.5), (12.6, YC, 28.6), (13.2, YC, 30.4), (13.2, YC, 31.99), (0, YC, 31.99)], (0, YC, 0), (0, 0, 1))
    rings = [cut(cyl((0, YC, z-h), (0, YC, z+h), r), cyl((0, YC, z-2), (0, YC, z+2), 5.6)) for i in range(9) for z, r, h in [(-20+5.1*i, 10.3 if i % 4 == 0 else 9.7, .95 if i % 4 == 0 else .7)]]
    WF = [math.pi*k/4+math.pi/8 for k in range(8)]; post = box((10.75, YC-.8, F+2.0), (11.85, YC+.8, 29.5)); body = fuse(body, *rings, *[moved(post, rot((0, YC, 0), (0, 0, 1), w)) for w in WF]); foot = box((10.1, YC-1.2, F-.08), (12.5, YC+1.2, F))
    body = cut(body, *[moved(box((6., YC-1.45, F-.1), (15., YC+1.45, -28.6)), rot((0, YC, 0), (0, 0, 1), math.pi/4*k)) for k in (1, 5)]); SW, SH, SZ = .45, .20, -31.72; sl = [rot((0, YC, 0), (0, 0, 1), math.pi*k/4) for k in (3, 7)]; body = cut(body, *[moved(box((9.99, YC-SW/2-.012, SZ-SH/2-.012), (14.5, YC+SW/2+.012, SZ+SH/2+.012)), t) for t in sl])
    add('Sleeve through the base, 450 x 200, 12 mm, sealed round the pipes', cut(box((9.99, YC-SW/2-.011, SZ-SH/2-.011), (13.63, YC+SW/2+.011, SZ+SH/2+.011)), box((9., YC-SW/2, SZ-SH/2), (15., YC+SW/2, SZ+SH/2))), 'foot', sl)
    sk = revolve([(13.6, YC, F+.01), (13.6, YC, F+2.6), (13.2, YC, F+3), (11.6, YC, F+3.2), (10.8, YC, F+6), (10.76, YC, F+6), (11.57, YC, F+3.17), (13.19, YC, F+2.97), (13.57, YC, F+2.59), (13.57, YC, F+.01)], (0, YC, 0), (0, 0, 1)); co = common(sk, box((9., YC-1.44, F), (15., YC+1.44, -28.61))); ri = [box((13.45, YC+q-.01, F+.01), (13.571, YC+q+.01, F+2.5)) for q in (-1.2, -.6, 0, .6, 1.2)]+[box((13.45, YC-1.43, F+z), (13.571, YC+1.43, F+z+.02)) for z in (.1, 1.2, 2.3)]
    cov = fuse(co, *ri); add('Cover of the way in to the drain valves, 30 mm with ribs, looks like the base', cov, 'foot', [rot((0, YC, 0), (0, 0, 1), math.pi/4*k) for k in (1, 5)]); m_ = vol(cov)*7.85; print(f'   cover {m_:.1f} t'); check('cover can be lifted by the hall crane or a cart', f'{m_:.1f} t', m_ < 6)
    for i, k in enumerate((3, 7)): row(f'Sleeve {i+1} through the base', *pol(11.7, math.pi/4*k, SZ), 'outwards', '450 wide, 200 high, clear', 'for the pipes of set M', '', '', 'none: pipes stand on their own feet, 25 mm free round them', up(SZ), AL*DT*13.6e3, 'closed round the pipes with a soft seal, so that the base keeps its argon and leaked lead inside')
    add('Outside of the reactor, as in the ship model; inside: for the maker', body, SPACE); add('Foot, 2.4 x 2.4 m, 16 bolts M64, on floor FL7', foot, 'foot', [rot((0, YC, 0), (0, 0, 1), w) for w in WF])
    for i, w in enumerate(WF): row(f'Foot {i+1}', *pol(11.3, w, F), 'down', '2.4 x 2.4 m, 16 x M64 10.9, key 300 x 1,000', '', '', '', '60 MN down at most with both drives pushing; 23.6 MN up on the fore feet, with factor, if the field plates fail', 0., AL*DT*11.3e3, 'S-156. The keys must let the foot slide outwards from the middle')
    out = lambda a, d, r, l: cyl(a, tuple(p+q*l for p, q in zip(a, d)), r)
    hit = {}
    for n in LOOPS:
        for nm, z, mt, T in (('hot, out of the reactor', ZHOT, 'connection, hot', 1560), ('cold, into the reactor', ZCOLD, 'connection, cold', 1200)):
            P = way(n, z); d = [(b-a)/math.dist(P[0], P[1]) for a, b in zip(P[0], P[1])]; add(f'{n}, {nm}', out(P[0], d, ROUT, 1.5), mt); row(f'{n}, {nm}', *P[0], ' '.join(f'{q:.2f}' for q in d), 'bore 1,200, 2,600 outside', 'molten lead, 16.5 t/s', T, f'{pz(z):.1f} at rest', 'none from the pipe: it hangs from the hall; push of its growth to be agreed', up(z), AL*DT*10.3e3, f'Decided by the Captain if the holes can be framed. Then to ({P[1][0]:.1f}, {P[1][1]:.1f}) and through the double wall at y {P[1][1]:.1f}')
            for k, g in near(P, ROUT, .10).items(): hit[k] = min(hit.get(k, 9.), g)
            w = math.degrees(math.atan2(P[0][1]-YC, abs(P[0][0]))); fr = min(abs(w-q) for q in (-67.5, -22.5, 22.5, 67.5)); s_ = math.radians(fr)*11.3-.8-ROUT; check(f'{n}, {nm[:4].strip(",")}, between the posts', f'{s_:.2f} m free', s_ > .3)
    for z in (ZHOT, ZCOLD): g = min(abs(z+20-5.1*i)-(.95 if i % 4 == 0 else .7) for i in range(9))-ROUT; check(f'lead pipes at z {z}, between two magnet rings', f'{g:.2f} m free', g > .15); f_ = min(abs(z+12.35-10.2*i)-1.2 for i in range(4))-ROUT; check(f'lead pipes at z {z}, beside the turning rings', f'{f_:.2f} m free', f_ > .05)
    print('   in the way of the proposed lead pipes:', {k: round(v, 2) for k, v in hit.items()} or 'nothing')
    for n, (x, y, a) in D.SITES.items(): add(f'{n}, drain', cyl((x, y, -28.), (x, y, -26.8), .44), 'connection, drain'); row(f'{n}, drain', x, y, -28., 'down', 'bore 400 lined, steel 880 x 40, welded', 'molten lead', '700 at rest, 1,560 in a drain', f'{pz(-28.5):.1f} at rest, 1.0 more after a burst water tube', '0.37 MN of valves and 0.15 of lead hang on it; 0.4 MN upwards while it drains', AL*400*4e3, AL*400*5e3, 'movement for 400 K at the bottom; step/lead_dump.step')
    # argon that follows the lead: held at P_AR by valves that work by pressure alone, bottles of 80 l at 30 MPa
    P_AR, T_AR, Q0, SHUT, ZN, RN = 6e4, 250., 9.3, 10., 23.75, .162; rg = P_AR/208./T_AR; V = 25e6/ro; m = V*rg; mout = 4*math.pi/4*.4**2*P_AR*.726/math.sqrt(208*1200.)*SHUT; b_kg = .08*478-1.5; n = 2*math.ceil((m+mout)*1.1/b_kg/2); fl = Q0*rg; v3 = Q0/math.pi/RN**2; dp = 4*rg*v3**2/2; rh = 1e6/208/T_AR; v1 = fl/rh/(math.pi/4*.107**2)
    print(f'   argon after the lead: {V:,.0f} m3 at {P_AR/1e3:.0f} kPa, {m:,.0f} kg, {mout:.0f} kg more until the drains are shut ({SHUT:.0f} s); {n} bottles in two racks; {fl:.1f} kg/s at first, {v3:.0f} m/s in one DN 300, {v1:.0f} m/s in DN 100 at 1 MPa'); check('one of the two argon connections carries all of it', f'{v3:.0f} m/s, loses {dp/1e3:.0f} kPa', dp < 3e4 and v3 < 150); check('argon supply DN 100 at 1 MPa', f'{v1:.0f} m/s', v1 < 100)
    pcr = lambda t, l: .92*1.2e11*(t/5.6)**2.5/(l/5.6); t_ = 5.6*(3e5*5.1/5.6/(.92*1.2e11))**.4; check('vessel empty and open to space: wall that stands 100 kPa from outside, three times, held by the rings every 5.1 m', f'{t_*1e3:.0f} mm; 100 mm would stand {pcr(.1, 5.1)/1e6:.1f} MPa', t_ < .06)
    check('argon connections over the lead and clear of the top ring', f'{ZN-RN-D.LEVEL:.2f} m over the lead, {ZN-.3-21.75:.2f} m over the ring', ZN-RN-D.LEVEL > 1)
    for i, k in ((1, 1), (2, -1)):
        add(f'Argon {i}, follows the lead in a drain', cyl((k*5.6, YC, ZN), (k*6.8, YC, ZN), RN), 'connection, gas'); g = near([(k*5.6, YC, ZN), (k*7., YC, ZN), (k*7.2, YC, ZN)], .3, .10); check(f'argon connection {i}, room', g or 'free', not g)
        row(f'Argon {i}, follows the lead in a drain', k*6.8, YC, ZN, f'{k:.2f} 0.00 0.00', 'DN 300, 323.9 x 10', f'argon, {fl:.1f} kg/s', '250 to 1,200', f'{P_AR/1e6:.2f} absolute in the vessel, 1.0 in the supply DN 100', 'none: bellows on the side of the hall', up(ZN), AL*DT*6.8e3, f'Valve beside it opens by itself under {P_AR/1e3:.0f} kPa absolute. Store of its own: {n} bottles of 80 l, 30 MPa, in two racks. One connection is enough. Empty, the vessel is open to space: it must stand 100 kPa from outside')
    for g in 'NS':
        for kind in ('hot', 'cold'):
            for k, q in RP.G[g][kind].items():
                (x, y) = q[2]; z = q[1]; r = math.hypot(x, y-YC); d = (x/r, (y-YC)/r, 0); add(f'RCL-{k}, {kind}', out((x, y, z), tuple(-c for c in d), RP.OD/2, 1.), 'connection, hot' if kind == 'hot' else 'connection, cold'); row(f'RCL-{k}, {kind}', x, y, z, f'{d[0]:.2f} {d[1]:.2f} 0.00', '193.7 x 16, P22', 'water, 15 MPa', 573 if kind == 'hot' else 460, f'lead round the cooler: {pz(z):.1f}', 'pipes made for 120 K; 232 MPa of 414 in them', up(z), AL*DT*13.2e3, 'double tubes, helium between them with alarm')
    for q in csv.reader(open(f'{HERE}/generators_connections.csv')):
        if 'heat source' in q[1]: x, y, z = map(float, q[2:5]); d = tuple(float(c) for c in q[5:8]); h = 'from' in q[1]; add(f'{q[0]}, gas {"hot" if h else "back"}', out((x, y, z), d, float(q[8])/2e3, 1.), 'connection, gas'); row(f'{q[0]}, gas {"at 1,500 K to the turbine" if h else "back to the heat exchanger"}', x, y, z, ' '.join(f'{c:.2f}' for c in d), f'DN {q[8]}', 'helium and xenon, 109 kg/s', 1500 if h else 1157, 3.9, 'none: bellows on the side of the generator', up(z), AL*DT*13.6e3, 'the exchanger lead to gas is the maker\'s, inside the base')
    for k in (1, 5): row(f'Way in to the drain valves {1 if k == 1 else 2}', *pol(13.6, math.pi/4*k, F), 'outwards', 'opening 2.9 m wide, 3.4 m high in the base', '', '', '', 'a valve block of 37 t has to come out here', 0., 0., 'Decided by the Captain: closed by a cover that looks like the base')
    row('Pockets for eight melting plugs, two to each drain pipe', 0., YC, ZHOT, '', 'tubes DN 10', 'argon 0.5 MPa in the tube, lead outside', 1560, f'{pz(ZHOT):.1f} outside', '', up(ZHOT), 0., 'nickel, melts at 1,728 K and opens the drain without electricity; places: the maker, in the hottest lead')
    with open(f'{HERE}/reactor_interfaces.csv', 'w', newline='') as f:
        w = csv.writer(f); w.writerow(['connection', 'x', 'y', 'z', 'direction', 'size', 'medium', 'K', 'pressure, MPa', 'load', 'reactor moves up, mm', 'reactor moves outwards, mm', 'note'])
        for q in R: w.writerow([q[0], *(f'{c:.3f}' for c in q[1:4]), *q[4:10], f'{q[10]:.0f}', f'{q[11]:.0f}', q[12]])
    A = [('Reactor, vessel', 7700., '-28 to 22', 'on floor FL7'), ('Four heat exchangers, 230 m3 each', 920*ro/1e3, '-24 to 24', '2,240 t in each quarter of the halls'), ('Pipes of the four loops, 1.2 m, 560 m', 633*ro/1e3, f'{ZCOLD} to {ZHOT}', '11 t a metre, without lining and steel'), ('Pumps and tanks with a free surface, 100 m3', 100*ro/1e3, 'surface at 22', '')]; s = sum(q[1] for q in A); A.append(('In reserve, to 25,000 t', 25000-s, '', 'or in the tanks'))
    with open(f'{HERE}/reactor_lead.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['where', 't of lead', 'height, z', 'note']); [w.writerow([a, f'{b:,.0f}', c, d]) for a, b, c, d in A]; w.writerow(['TOTAL', '25,000', '', 'volumes from sheet M-260, first count'])
    [print(f'   {a:46s} {b:8,.0f} t  {c}') for a, b, c, d in A]; check('lead adds up to 25,000 t', f'{s:,.0f} t counted', 0 < 25000-s < 2500); low = (ZCOLD-RL+24)*230/48*4; print(f'   lead in exchangers that stand on the floor of the halls (z -24) under the cold pipes stays there: about {low*ro/1e3:,.0f} t; it may freeze (Captain). A small drain opened by hand, and heating that melts it from the top down')
    print(f'   {len(R)} connections; pressure of the lead at rest: drain {pz(-28.5):.1f}, cold pipes {pz(ZCOLD):.1f}, hot pipes {pz(ZHOT):.1f} MPa'); print('failed:', BAD or 'none')
    if not os.environ.get('NOSTEP') and not BAD:
        print(write('reactor_interfaces', L)); import engine_picture as EP; M_ = EP.cached(L, .02, .2); EP.shot('reactor_interfaces', lambda r: EP.put(r, M_, EP.at(0, 0, 0)), (62, -420, 14), (0, YC, -1), 44)
    sys.exit(len(BAD))
if __name__ == '__main__': main()
