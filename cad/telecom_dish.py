"""T-705, T-706: what sky each of the three dishes can use, which one takes over, power and cables to their feet. T-198: devices of the rooms of 31 December.
The limits come from cad/equipment/dishes_limits.csv of the 3D CAD set, kept here as schedules/T_dish_limits.csv"""
import csv, functools, math, os; from types import SimpleNamespace as N
HERE = os.path.dirname(os.path.abspath(__file__)); AZ, EL = tuple(range(0, 360, 15)), tuple(range(-10, 91, 5))
# size m, weight t, foot (x, y, z), vertex of the bowl, swings a second with the real roof (S-152), moment at the foot MNm (README of the 3D CAD set), bend of mast and foot at 0.5 m/s2 deg and the swings it was found for, band GHz
D = {1: N(d=14., t=35, foot=(-27.5, 176., 72.), top=86., f=4.1, M=.41, bend=.0025, f0=5.5, ghz=26., room='06TK04', side='port', kw=1.4), 2: N(d=18., t=49, foot=(38.5, 176., 56.), top=71., f=3.8, M=.70, bend=.0024, f0=5.2, ghz=32., room='10TS01', side='starboard', kw=2.9), 3: N(d=18., t=86, foot=(0., -208., -43.), top=-68., f=2.4, M=.70, bend=.0037, f0=2.4, ghz=32., room='', side='under the keel', kw=2.9)}
SLEW, ETA, AZ_KW = .5, .6, {1: 2.2, 2: 3., 3: 3.}                  # deg/s, efficiency of gear and motor, kW of each of the two motors that turn a dish: assumed
SIZES = (1.5, 2.2, 3., 4., 5.5, 7.5, 11.)
for q in D.values(): q.lift = q.M*1000*math.radians(SLEW)/ETA; q.el = next(s for s in SIZES if 2*s >= q.lift); 
for i, q in D.items(): q.az = AZ_KW[i]; q.drive = 2*(q.el+q.az); q.beam = 70*.2998/q.ghz/q.d; q.bend2 = q.bend*(q.f0/q.f)**2
@functools.lru_cache(None)
def limits():
    """{dish: {(bearing, angle): (may point, may send)}}"""
    o = {1: {}, 2: {}, 3: {}}
    for r in list(csv.reader(open(f'{HERE}/schedules/T_dish_limits.csv')))[1:]: o[int(r[0])][int(r[1]), int(r[2])] = (r[3] == '1', r[4] == '1')
    return o
def sends(n, az, h):
    """may dish n send at height h over the deck, -90 to 90; dish 3 counts its angle from the keel down"""
    a = -h if n == 3 else h; return limits()[n].get((az % 360, a), (0, False))[1]
SKY = tuple(range(-90, 91, 5))
@functools.lru_cache(None)
def sky():
    """{(bearing, height): dishes that may send there, first choice first}: 2, then 1, then 3"""
    return {(a, h): tuple(n for n in (2, 1, 3) if sends(n, a, h)) for a in AZ for h in SKY}
def share(f, lo=-90, hi=90):
    w = lambda h: math.cos(math.radians(h)) if abs(h) < 90 else math.sin(math.radians(2.5))/2; q = [(w(h), f(v)) for (a, h), v in sky().items() if lo <= h <= hi]; return 100*sum(a for a, b in q if b)/sum(a for a, b in q)
def spans(L):
    """bearings in words: runs of 15 deg"""
    L = sorted(L); o = []
    for a in L: o and a == o[-1][1]+15 and o[-1].__setitem__(1, a) or o.append([a, a])
    if len(o) > 1 and o[0][0] == 0 and o[-1][1] == 345: o[0][0] = o.pop()[0]
    return ', '.join(f'{a}' if a == b else f'{a} to {b}' for a, b in o)
def blind(): return [(h, spans([a for a in AZ if not sky()[a, h]])) for h in SKY if any(not sky()[a, h] for a in AZ)]
def way(core, foot): return sum(abs(a-b) for a, b in zip(core, foot))+18.
def loads():
    """rows for loads_T.csv: the two motors of each axis hang on two sides"""
    o = []
    for i, q in D.items():
        for s in 'AB': o.append([f'DR-DISH{i}/{s}', f'Drives of dish {i}, one motor of each axis, circuit {s}', q.room, {1: 6, 2: 10, 3: 32}[i], round(q.drive/2, 2), 480, 3, 'critical', s, 'yes', *(('', '', '') if q.room else q.foot)])
    return o
def fibre():
    """[(dish, core or distribution, m)]"""
    A, B, C1, C2 = (19., 225., 68.), (11., 275., 0.), (20., -317., 72.), (-20., -317., 72.); return [(1, 'Core A', way(A, D[1].foot)), (1, 'Core B', way(B, D[1].foot)), (2, 'Core A', way(A, D[2].foot)), (2, 'Core B', way(B, D[2].foot)), (3, 'Distribution A, aft', way(C1, D[3].foot)), (3, 'Distribution B, aft', way(C2, D[3].foot))]
def files(write_csv):
    write_csv('T_dish_sky', ['bearing deg, 0 ahead, 90 starboard', 'height over the deck deg', 'first dish', 'second dish', 'third dish'], [[a, h, *(list(v)+['', '', ''])[:3]] for (a, h), v in sorted(sky().items(), key=lambda q: (q[0][1], q[0][0]))]); write_csv('T_dish_fibre', ['dish', 'from', 'length m, along the axes of the ship and 18 m'], [[a, b, round(c)] for a, b, c in fibre()])
def checks(ok):
    ok(all(len(v) == 24*21 for v in limits().values()), 'dish limits: every step of 15 and 5 degrees'); ok(all(p or not s for v in limits().values() for p, s in v.values()), 'no dish sends where its bowl may not point'); ok(share(bool, 0, 90) > 94, f'sky over the deck: {share(bool, 0, 90):.1f} %'); ok(all(q.bend2 < q.beam/8 for q in D.values()), 'masts bend less than an eighth of the beam')
def open_points(): return [('Dish drives', f'Motors are first values from the moment at the foot: {D[1].drive:.0f}, {D[2].drive:.0f} and {D[3].drive:.0f} kW with both axes moving. The 3D CAD set has not chosen motors', '3D CAD set'), ('Dishes 1 and 2, swings a second', 'The README of the 3D CAD set still says 5.5 and 5.2. With the real roof 4.1 and 3.8 (S-152). The sheets use the lower ones', '3D CAD set'), ('Cables to dish 3', 'The mast stands under the jump hall. The field of the ring lets current run in every loop round the mast: fibre only, and the power cable in one steel tube', 'Set E, 3D CAD set')]
if __name__ == '__main__':
    print({n: (share(lambda v: n in v, 0), share(lambda v: n in v, -90, 0)) for n in D}, share(bool), share(lambda v: len(v) > 1), share(bool, 0), share(lambda v: bool(set(v) & {1, 2}), 0)); print(blind()); print({i: (round(q.lift, 1), q.el, q.drive, round(q.beam, 4), round(q.bend2, 4)) for i, q in D.items()}, fibre())
