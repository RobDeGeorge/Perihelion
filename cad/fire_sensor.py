"""Fire water for the two sensor bays in the bow prongs (8 people work in each): dry pipes that fill after smoke, closed heads, one valve a bay. Flow, places, pipe routes and sheet F-241."""
import functools, types
import plumb_types
from plumb_draw import *
from plumb_stores import words
import halls as HL, fire_refuge as FRF, fire_calc as FC
SE = HL.SENSOR; Y0, Y1, KNEE, ZF = SE['y0'], SE['y1'], SE['knee'], SE['z0']; RED = '#c01818'
f_ = lambda y: (y-Y0)/(Y1-Y0); xi = lambda y: SE['xi'][0]+(SE['xi'][1]-SE['xi'][0])*f_(y); xo = lambda y: SE['xo'][0]+(SE['xo'][1]-SE['xo'][0])*f_(y); zc = lambda y: SE['z1'][0] if y <= KNEE else SE['z1'][0]+(SE['z1'][1]-SE['z1'][0])*(y-KNEE)/(Y1-KNEE); mid = lambda y: (xi(y)+xo(y))/2
START = {1: (24.834, 394.4, 2.944), -1: (-27.166, 394.4, 2.944)}; VX, VY, ZV = 21.4, 395.35, 1.4          # end of the deck main SP-23; place of the valve, over the platform of deck 23
STEP, EDGE, DROP = 3.6, 1.8, .6          # m between two branches; end wall to the first one; under the ceiling
DN = dict(main=80, branch=40); K = 80.
@functools.lru_cache(None)
def lines():
    """starboard: [(y, z, [x of the heads])]"""
    o = []; n = math.ceil((Y1-Y0-2*EDGE)/STEP); 
    for i in range(n+1): y = Y0+EDGE+(Y1-Y0-2*EDGE)*i/n; a, b = xi(y), xo(y); m = math.ceil((b-a)/3.3); o.append((round(y, 2), round(zc(y)-DROP, 2), [round(a+(b-a)*(j+.5)/m, 2) for j in range(m)]))
    return o
def runs():
    """[(system, tag, points, outside m)]"""
    o = []; L = lines(); D = FRF.DNS
    for k, S in ((1, 'S'), (-1, 'P')):
        s = START[k]; zt = L[0][1]; P = [s, (s[0], VY, s[2]), (k*VX, VY, s[2]), (k*VX, VY, ZV), (k*(VX-.5), VY, ZV), (k*(VX-.5), VY, zt), (k*mid(L[0][0]), VY, zt), *[(k*mid(y), y, zc(y)-DROP) for y in (L[0][0], KNEE, L[-1][0])]]; o.append(('sprinkler', f'SP-25-{S} main of the sensor bay', P, D[DN['main']][0]))
        o += [('sprinkler', f'SP-25-{S} branch {i+1}', [(k*mid(y), y, zc(y)-DROP), (k*x, y, zc(y)-DROP)], D[DN['branch']][0]) for i, (y, z, X) in enumerate(L) for x in (X[0], X[-1])]          # each branch is drawn as two arms that start at the tee in the main
    return o
@functools.lru_cache(None)
def calc():
    L = lines(); A = (xo(Y0)-xi(Y0)+xo(Y1)-xi(Y1))/2*(Y1-Y0); n = sum(len(X) for *_, X in L); cov = max(STEP, (Y1-Y0-2*EDGE)/(len(L)-1))*max((xo(y)-xi(y))/len(X) for y, _, X in L); H = FC.HZ['OH1']; des = 139*1.3; far = [len(X) for *_, X in L][::-1]; heads = math.ceil(des/cov); q = max(H.density*cov, K); Q = q*heads; hose = FC.HOSE['OH1'][0]
    p1 = (q/K)**2; m = max(far[:math.ceil(heads/3)]); Lb = m*3.3/2; pb = FRF.loss(q*m/2, FRF.DNS[DN['branch']][1], Lb); R = runs()[0][2]; Lm = FRF.plen(R); pm = FRF.loss(Q, FRF.DNS[DN['main']][1], Lm); up = (L[-1][1]-START[1][2])*.0979; need = p1+pb+pm+up+.5; have = FRF.have('SP-23', START[1][2], Q+hose)
    v = sum(math.pi/4*FRF.DNS[DN['main' if 'main' in t else 'branch']][1]**2*FRF.plen(P) for _, t, P, _ in runs() if t[:7] == 'SP-25-S')*1000; o = types.SimpleNamespace(A=A, n=n, cov=cov, des=des, heads=heads, q=q, Q=Q+hose, spr=Q, hose=hose, p1=p1, pb=pb, pm=pm, up=up, need=need, have=have, Lm=Lm, vol=(Q+hose)*.06, fill=v/Q*60, v=v, depth=(Q+hose)*.06/(A*.9), V=A*(zc(Y0)-ZF)*.95)
    check(cov <= H.cover, 'Sensor bays: floor under one head, m2, at most', f'{cov:.1f} of {H.cover}'); check(need+.5 <= have, 'Sensor bays: bar needed at the end of the deck main, 0.5 bar spare', f'{need:.1f} of {have:.1f}'); check(o.fill <= 60, 'Sensor bays: seconds until the empty pipes are full, at most 60', f'{o.fill:.0f}'); return o
def last(): return [('SNS', 'AS', k*mid(y), y, zc(y)-.3, 'sampling pipe under the roof; second step opens the water valve') for k in (1, -1) for y in (405., 430., 457.)]+[('SNS', 'IR', k*x, y, 4., 'flame, corner of the bay') for k in (1, -1) for x, y in ((17., 395.2), (43.8, 395.2), (20.4, 469.4))]
VALVES = [('PA-25-1', 'starboard', 1), ('PA-25-2', 'port', -1)]
def points_c(): return [(t, a, b, c, d) for t, *_ in VALVES for a, b, c, d in (('open', 'DO', '', 'second step of a sampling unit, two flame detectors, or the handle'), ('position', 'DI', '', ''), ('air in the empty pipes', 'AI', 'bar', 'falls: a head or a pipe is open'))]
def loads(): return [(t, f'Water valve of the sensor bay, {n}', '23', 23, .1, 120, 1, 'life safety', 'AB'[k < 0], 'no') for t, n, k in VALVES]
def row(): o = calc(); return ('Sensor bays, two', 'SNS', 'electronics', o.A*2, 'dry pipes, water after smoke', o.Q, 60, o.vol, 'deck 23 main, tower tanks', 'F-241, concept')
def open_points(): o = calc(); return [('Sensor bays: water on the floor', f'{o.depth*1000:.0f} mm after 60 min if all heads of the design area run. There is no drain in the bays. A pump on wheels brings it to a wet room of deck 24.', 'Lead: fixed drain or not')]
def sheet_241(pdf):
    from fire_plan import KIND, marks; from plumb import keys
    o = calc(); L = lines(); k = 200; g = Polygon([(xi(Y0), Y0), (xo(Y0), Y0), (xo(Y1), Y1), (xi(Y1), Y1)]); s = Sheet('F-241', 'Sensor bays: fire water', k, 'Two bays in the bow prongs, floor -8 m, 8 people in each', where=[(0, unary_union([g, Polygon([(-x, y) for x, y in g.exterior.coords])]))])
    s.t(26, 552, 'A  Starboard bay from above, bow to the right, 1:200. Port is the mirror image', 10, w='bold'); ax = s.view(26, 386, 410, 160, Y0-3, -46.3, k, z=ZF); draw(ax, T2(g), '#fbf9f5', INK, .6, 1)
    for y, z, X in L: line(ax, [t2((X[0], y)), t2((X[-1], y))], RED, .5, 4); [ax.plot(*t2((x, y)), marker='o', ms=2.2, c=RED, mec='none', zorder=5) for x in X]
    P = runs()[0][2]; line(ax, [t2(p[:2]) for p in P], RED, 1.6, 6); ax.plot(*t2((VX-.25, VY)), marker='D', ms=6, c=RED, mec=INK, mew=.4, zorder=9)
    for _, kd, x, y, z, m in last():
        if x > 0: ax.plot(*t2((x, y)), marker=KIND[kd][0], ms=6, c=KIND[kd][1], mec=INK, mew=.4, zorder=9)
    leader(ax, t2((VX-.25, VY)), (404.5, -15.4), 'PA-25-1, water valve', 2.2, RED); label(ax, *t2((28.2, Y0-1.4)), 'door', 2.1, INK)
    s.t(26, 372, 'B  Section along the bay, 1:200', 10, w='bold'); a = s.view(26, 240, 410, 124, Y0-3, ZF-2.5, k, kind='elevation'); draw(a, Polygon([(Y0, ZF), (Y1, ZF), (Y1, zc(Y1)), (KNEE, zc(KNEE)), (Y0, zc(Y0))]), '#fbf9f5', INK, .6, 1); line(a, [(p[1], p[2]) for p in P], RED, 1.5, 5); [a.plot(y, z, marker='o', ms=3, c=RED, zorder=6) for y, z, _ in L]
    line(a, [(Y0, 0), (Y0+7, 0)], INK, .8, 3); label(a, Y0+4.5, -1., 'platform, deck 23', 2., INK); label(a, 432, -4, f'floor {ZF:+.0f} m, deck 25', 2.3, SOFT); dim(a, (440, ZF), (440, zc(440)), 0, txt=f'{zc(440)-ZF:.1f}')
    s.table(452, 546, [('One bay', 78, 'l'), ('', 150, 'l')], [('Floor', f'{o.A:,.0f} m²'), ('Heads', f'{o.n}, one for {o.cov:.1f} m² at most, K {K:.0f}, 68 °C, closed'), ('Design area', f'{o.des:.0f} m² = 139 m² and 30 % for empty pipes, {o.heads} heads'), ('Water', f'{o.spr:,.0f} L/min and {o.hose:,.0f} for hoses = {o.Q:,.0f} L/min'), ('In 60 min', f'{o.vol:.0f} m³ from the tanks of the tower'), ('Needed at the deck main', f'{o.need:.1f} bar: head {o.p1:.1f}, branch {o.pb:.1f}, main {o.pm:.1f}, height {o.up:.1f}, valve 0.5'), ('There is', f'{o.have:.1f} bar behind the reducing valve of deck 23'), ('Empty pipes', f'{o.v:,.0f} L, full in {o.fill:.0f} s'), ('Water on the floor', f'{o.depth*1000:.0f} mm after 60 min')], 7.6, row=6.6, head='Design figures')
    words(s, 26, 222, ['Why dry pipes', 'Racks, lenses and receivers stand here. A broken head must not wet them. The pipes hold air. The second step of a sampling unit, or two flame detectors, open the valve, and only heads over 68 °C let water out.', 'High roof', f'The heads hang {zc(Y0)-DROP-ZF:.0f} m over the floor. A small fire does not open them. Sampling pipes and flame detectors find it, and people put it out by hand.'], 92)
    words(s, 236, 222, ['Water', 'From the end of the main of deck 23, DN 150. The same main feeds the sprays of the refuges R104 to R109.', 'Drain', 'The bays have none. The water stays on the floor at -8 m. A pump on wheels takes it to a wet room of deck 24. A fixed drain is an open point.', 'Grinding machine, port bay', 'It gets its water from a can of 20 L and has its own tray for the sludge. Glass dust must not go into the ship\'s drains.'], 92)
    y = s.notes(['#State', 'A concept with pipe routes in routes/F.json. Until now the bays had only extinguishers.', '#Rule', 'NFPA 13, ordinary hazard group 1. The roof is higher than usual for these heads: a fire engineer has to confirm the type of head.', '#Not checked', 'Racks and the mirror frames under the heads. Lights, air and smoke fans of the bays: sets E and M have not drawn them yet.', '#See also', 'F-214 refuges, F-207 halls, A-sheets of the sensor bays'], size=8.2)
    y = keys(s, [('line', RED, '-', f'Sprinkler main DN {DN["main"]}, branches DN {DN["branch"]}')], y-3); marks(s, [('D', RED, 'Water valve'), ('o', RED, 'Head')]+[(*KIND[q][:2], KIND[q][2]) for q in ('AS', 'IR')], y); s.bar(26, 228, k); finish(s, pdf)
def jobs(): return [('F-241', sheet_241, ())]
