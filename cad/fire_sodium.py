"""The four rooms of the turbine generators on deck 6 with their sodium pipes: no water, argon flooding, powder for metal fires, detection. Numbers, places, pipe routes and sheet F-228. The sodium itself is in mech_lines.py."""
import types
import plumb_types
from plumb_draw import *
from plumb_stores import words
from plumb_calc import SODIUM_ROOMS as ROOMS
N = types.SimpleNamespace; ZD = 68.; STORE = {-1: '06RP06', 1: '06RS06'}; ARG = '#1f7a8c'; NAC = '#c2410c'
O2 = dict(air=20.9, end=4.0)                                # % by volume: air, end of the flooding
R_AR, T_AR, BOT_L, BOT_P, EMPTY = 208.1, 293., 80., 300., 95.      # J/kgK, K, litres and bar of a bottle, kg of its steel
T_FLOOD, P_WALL, DELAY = 600., 250., 30.                    # s to flood a room; Pa a wall may see; s between horn and argon
OFF_, Z_P, Y_B = .6, ZD+3.55, -318.                         # m from the hull wall to the argon pipe, its height, y of the bottles
TRAY = (8.6, .30)                                           # m2 and depth of the drip tray, sheet M-246
OUT = {'06RP04': (-26.72, -368.37), '06RP07': (-24.42, -310.82), '06RS04': (25.94, -349.18), '06RS07': (23.64, -291.63)}; OIL = 617          # outlets OPV of set M, z 71.20; L of oil in the cooling loop of a set, the larger ones
side = lambda i: -1 if i[2:4] == 'RP' else 1
edge = lambda y: 22.75+(y+291.)/(-369.5+291.)*3.05          # x of the hull wall, inside
px = lambda k, y: k*(edge(y)-OFF_)
def nozzles(r): a, b = r.fp.bounds[1], r.fp.bounds[3]; n = 4; return [(px(side(r.id), y), y) for y in (a+(b-a)*(j+.5)/n for j in range(n))]
def argon(v): return v*math.log(O2['air']/O2['end'])        # m3 at 20 degC; gas and air leave together
def room(r):
    """for fire_calc.run_"""
    v = r.fp.area*(min(r.h, 3.4)+.30); return dict(vol=v, argon=argon(v), nozzles=nozzles(r))
@functools.lru_cache(None)
def calc():
    import mech_lines as ML
    R_ = by_id(); s = ML.sodium(); o = N(rooms={i: N(area=R_[i].fp.area, vol=R_[i].fp.area*(min(R_[i].h, 3.4)+.3)) for i in ROOMS}); v = max(q.vol for q in o.rooms.values()); o.vol = v; o.ar = argon(v); rho = 101325/R_AR/T_AR; o.kg = o.ar*rho*1.05
    o.bot = BOT_P*1e5*BOT_L/1000/(1.05*R_AR*T_AR); o.n = math.ceil(o.kg/o.bot); o.q = o.ar/T_FLOOD; o.mdot = o.kg/T_FLOOD; rp = 60e5/R_AR/T_AR; o.vp = o.mdot/rp/(math.pi*.0409**2/4)
    c = math.sqrt(1.4*287*293)*.5787*.8; o.out = math.ceil(2*o.q/c*200)/200; o.suck = P_WALL/101325*v/(o.out*c)          # outlet to space at the speed of sound; s until an open outlet pulls the room P_WALL under the corridor
    o.set = s.vol/4; o.t = o.set*s.rho/1000; o.tray = TRAY; o.trayv = math.prod(TRAY); o2 = v*.209*1.33; o.burn = o2*4*23/32; o.mj = o.burn*9.0          # sodium oxide Na2O, 414 kJ for 46 g
    st = R_['06RP06'].fp.area*3.7; one = o.bot/rho; o.store = 20.9*math.exp(-one/st); o.store_all = 20.9*math.exp(-one*o.n/st)
    cor = DK[ZD].hall.intersection(box(-60, -420, 60, -240)).area; o.cor = cor; o.mix = (v*O2['end']+cor*2.9*20.9)/(v+cor*2.9); o.layer = v/cor; o.weight = 2*o.n*(o.bot+EMPTY)/1000
    return o
def runs():
    out = []
    for k in (-1, 1):
        for i, y in ((f'06R{"P" if k < 0 else "S"}07', -292.), (f'06R{"P" if k < 0 else "S"}04', -368.)): q = Y_B+(.3 if y > Y_B else -.3); out.append((f'AR-{i}', [(px(k, q), q, ZD+1.6), (px(k, q), q, Z_P), (px(k, y), y, Z_P)], .048))
    return out
def loads(): return [(f'GR-{i}', f'Release panel argon and sodium alarm, room {i}', i, 6, .3, 120, 1, 'life safety', 'B' if side(i) < 0 else 'A', 'no') for i in ROOMS]
def points_c():
    V = []
    for i in ROOMS: V += [(f'GR-{i}', a, k, u, n) for a, k, u, n in (('sodium smoke 1', 'AI', '%', 'sampling unit at the ceiling'), ('sodium smoke 2', 'AI', '%', 'sampling unit over the tray'), ('wire on the tray', 'DI', '', 'sodium closes the circuit'), ('nitrogen in the jacket', 'AI', 'kPa', 'from set M: falls when a jacket leaks'), ('sodium alarm', 'DO', '', 'hard wire: set trips, sodium pump stops, air dampers of the room shut'), ('door shut', 'DI', '', 'argon only with the door shut'), ('hold button', 'DI', '', 'inside, beside the door'), ('argon released', 'DI', '', ''), ('oxygen 1, 0.3 m over the floor', 'AI', '%', ''), ('oxygen 2, 1.5 m', 'AI', '%', ''), ('oxygen in the corridor at the door', 'AI', '%', '0.3 m over the floor'), ('room over corridor', 'AI', 'Pa', 'opens the outlet at 150 Pa, shuts it at 50 Pa'), ('outlet to space open', 'DI', '', ''), ('safe to enter', 'DO', '', 'lamp at the door: oxygen over 19.5 %, no smoke'))]
    for k, s in STORE.items(): V += [(f'GR-{s[:4]}07', f'{a}, store {s}', m, u, n) for a, m, u, n in (('pressure of the main bottles', 'AI', 'bar', ''), ('pressure of the reserve', 'AI', 'bar', ''), ('oxygen', 'AI', '%', 'horn and lamp under 19.5 %'))]
    return V+[('GA-06-3', f'oxygen at the foot of {n}', 'AI', '%', 'argon of the sodium rooms sinks; horn and lamp under 19.5 %') for n in ('stairs L, deck 23', 'stairs M, deck 23', 'stairs N, deck 23', 'stairs P, deck 23', 'the lift pit, deck 23')]
def open_points():
    o = calc(); return [('Generator rooms: argon on deck 6', f'Argon floods {o.vol:.0f} m³ in {T_FLOOD/60:.0f} min and leaves through an outlet to space. A test with burning sodium, the tightness of doors and ducts and the {P_WALL:.0f} Pa of the walls are open. A valve to space that sticks open pulls the room {P_WALL:.0f} Pa under the corridor in {o.suck:.1f} s: hence two valves in series, and walls checked for it', 'Specialist, Structure, Mechanical'),
        ('Generator rooms: how long sodium stays hot', f'{o.t:.1f} t of sodium at 270 °C and more can light again when air comes in. The argon must stay until it is under 115 °C. The time is not calculated', 'Specialist, reactor designer'),
        ('Generator rooms: floors of deck 5', 'Sprinklers and drains of deck 5 stay. The floor over the four rooms must hold 50 mm of water, tested, with no hole through it', 'Architect, Structure'),
        ('Generator rooms: argon bottles', f'2 x {o.n} bottles of {BOT_L:.0f} L in each of the stores 06RP06 and 06RS06, {o.weight:.0f} t a store', 'Architect, Structure')]
def strip(s, k, y0, R_):
    """both rooms of one side with the store between them, bow to the right"""
    import mech_lines as ML, arch_gen as AG_
    ax = s.view(28, y0, 425, 84, -372.5, 11.2 if k < 0 else -28., 200, z=ZD); clip = box(-60, -372.5, 60, -287.5); draw(ax, T2(DK[ZD].hall.intersection(box(11.5 if k > 0 else -28, -372.5, 28 if k > 0 else -11.5, -287.5))), HALLC, 'none', 0, 1)
    for r in DK[ZD].rooms:
        if r.fp.centroid.x*k < 10 or not r.fp.intersects(clip): continue
        g = r.fp.intersection(clip); na = r.id in ROOMS; draw(ax, T2(g), '#d8eef2' if na else '#e4f3e6' if r.id == STORE[k] else '#eef1f3', INK, .5 if na else .25, 2); q = t2(g.centroid.coords[0])
        if na: ym = sum(ML.GEN[r.id][3])/2; label(ax, q[0]+(3.6 if ym < r.fp.centroid.y else -3.6), q[1], f'{r.id}\n{ML.GEN[r.id][0]}', 2.4, INK, weight='bold')
        elif r.id == STORE[k]: label(ax, q[0], q[1]-k*-1.9, f'{r.id}, argon bottles', 1.9, INK)
        elif g.area > 40: label(ax, *q, f'{r.id}, {r.type.lower()}', 1.9, SOFT)
    for i in [i for i in ROOMS if side(i) == k]:
        _, sx, x, ys = ML.GEN[i]; r = R_[i]; draw(ax, T2(AG_.machine(i)), '#cfd5da', INK, .3, 3); ym = sum(ys)/2; W = 3.; L = TRAY[0]/W; e = edge(ym); draw(ax, T2(box(min(k*e, k*(e-L)), ym-W/2, max(k*e, k*(e-L)), ym+W/2)), 'none', NAC, .6, 6, ls=(0, (3, 1.5)))
        for y in ys: line(ax, [t2((sx*x, y)), t2((sx*(edge(y)+1.6), y))], NAC, 1.6, 5)
        p, n, t_ = map(np.array, entry(r)); b = r.fp.bounds; aft = ym < p[1]; M = lambda q, mk_, c_, ms: ax.plot(*t2(q), marker=mk_, ms=ms, c=c_, mec=INK, mew=.4, zorder=9, ls='none')
        M(p+n*.5+t_*1.2, 'X', '#8a1f1f', 5.5); M(p-n*.45+t_*1.4, '^', '#7b5a00', 6.); M(p-n*.45-t_*1.4, 'P', ARG, 6.5); far_y = b[3]-1.4 if aft else b[1]+1.4; M((k*(edge(far_y)-4.6), far_y), '^', '#7b5a00', 6.)
        line(ax, [t2((OUT[i][0]-k*1.6, OUT[i][1])), t2((OUT[i][0]+k*.4, OUT[i][1]))], '#d08a00', 2.2, 8); M((k*(edge(far_y)-2.8), far_y), 'o', '#0b5a8a', 5.)
        for v in nozzles(r): ax.plot(*t2(v), marker='D', ms=5, c=ARG, mec='w', mew=.4, zorder=8, ls='none')
        label(ax, *t2((p[0]-n[0]*1.35, p[1])), f'GR-{i}', 1.9, ARG, weight='bold')
    for t_, P_, d in runs():
        if P_[0][0]*k > 0: line(ax, [t2(v[:2]) for v in P_[1:]], ARG, .8, 7)
    x = px(k, Y_B); draw(ax, T2(box(min(x-k*.15, x-k*2.0), Y_B-2.6, max(x-k*.15, x-k*2.0), Y_B+2.6)), '#bfe0e6', ARG, .5, 6); label(ax, *t2((x-k*1.1, Y_B)), 'main and reserve', 1.8, INK, z=9)
def sheet(pdf):
    o = calc(); R_ = by_id(); s = Sheet('F-228', 'Generator rooms with sodium: no water, argon', 200, 'Deck 6 aft, rooms 06RP04, 06RP07, 06RS04, 06RS07', where=[(ZD, R_[i].fp) for i in ROOMS])
    s.t(28, 552, 'A  Port side, deck 6, bow to the right, 1:200', 9, w='bold'); strip(s, -1, 464, R_); s.t(28, 456, 'B  Starboard side, 1:200', 9, w='bold'); strip(s, 1, 368, R_); f = lambda v, n=0: f'{v:,.{n}f}'
    y = s.table(28, 352, [('One room', 70, 'l'), ('', 126, 'l')], [('Room with the ceiling void', f"{max(q.area for q in o.rooms.values()):.0f} m², {o.vol:.0f} m³"), ('Sodium in one set', f'{o.set:.2f} m³, {o.t:.1f} t; all of it can run to the lowest point'), ('Drip tray, steel (set M)', f"{TRAY[0]} m², {TRAY[1]:.2f} m deep, holds {o.trayv:.2f} m³: M-246"), ('What the air of the room can burn', f'{f(o.burn)} kg of sodium, {o.mj/1000:.1f} GJ. So the air dampers shut first'), ('Oxygen at the end', f"{O2['end']:.0f} % on the average"), ('Argon', f'{f(o.ar)} m³, {f(o.kg)} kg with 5 % more'), ('Bottles', f'{o.n} of {BOT_L:.0f} L at {BOT_P:.0f} bar, {o.bot:.0f} kg each, and {o.n} in reserve'), ('Time and flow', f'{T_FLOOD/60:.0f} min, {o.q:.2f} m³/s, 4 nozzles along the hull wall'), ('Pipe', f'DN 40, 60 bar behind the reducer, {o.vp:.0f} m/s'), ('Outlet OPV to space (set M)', f'2 valves in series, {o.out:.3f} m², opens at 150 Pa, shuts at 50 Pa'), ('Oil of the cooling loop (set M)', f'up to {OIL} L; its pump stops and its valves shut at step 1')], 7.4, row=6, head='Sodium and argon')
    s.table(28, y-20, [('Oxygen, if something goes wrong', 98, 'l'), ('%', 14, 'r'), ('What follows', 84, 'l')], [('Room after the argon', f"{O2['end']:.1f}", 'deadly in a few breaths'), (f'All its gas mixed into the corridor, {f(o.cor)} m²', f'{o.mix:.1f}', 'alarm'), ('The same gas as a layer on the corridor floor', f"{O2['end']:.1f}", f'{o.layer:.2f} m deep; runs into stairs and lift pits'), ('One bottle leaks out in the store', f'{o.store:.1f}', 'alarm in the store'), ('The main bottles leak out in the store', f'{o.store_all:.1f}', 'deadly: safety discs blow outside the hull')], 7.4, row=6, head='People: argon is not seen and not smelled')
    y = s.table(240, 352, [('Step', 28, 'l'), ('What starts it', 82, 'l'), ('What happens', 100, 'l')], [('1  Alarm', 'One sign: smoke 1, smoke 2, wire or jacket', 'Horn and lamp in the room, message to the bridge'), ('', '', 'Set trips, sodium pump stops, breakers open'), ('', '', 'Air dampers of the room shut, its fans stop'), ('2  Warning', 'Two signs, or key at the door', f'Horn, red light and voice, {DELAY:.0f} s to leave'), ('', 'Hold button inside', 'Time stops as long as it is pressed'), ('3  Argon', f'{DELAY:.0f} s over and door shut', 'Main bottles open, outlet by pressure'), ('', 'Door not shut', 'No argon by itself. Alarm; key in the corridor'), ('4  Hold', 'Oxygen over 5 %', 'Reserve bottles feed on'), ('5  Enter', 'Sodium under 115 °C, by order', 'Suit against lye and breathing set')], 7.4, row=6, head='What happens in which order')
    words(s, 240, y-12, ['Water never', 'Sodium and water give hydrogen, heat and lye. The rooms have no sprinkler, mist, hose, drain or condensate pipe. No CO2 either: burning sodium takes it apart. The pipes that were there are out of routes/F.json and routes/P.json.', 'Water round the room', 'The doors have a sill of 100 mm. Sprinklers of corridor and neighbours stay, but nobody cools these walls with a hose. The floor of deck 5 above is watertight: 50 mm of water, tested. No pipe of deck 5 goes through it.'], 72, 40, 30)
    words(s, 352, y-12, ['Where argon can sink to', 'No pipe or duct goes through the floor of the rooms. In the corridor it runs to stairs M and N beside the rooms, to L and P and to the lift pits, all down to deck 23. Stair doors are shut and the stair fans run at step 2. Oxygen is measured 0.3 m over the floor at each door, at the foot of each stair and in the lift pit.', 'By hand', 'Powder for metal fires, class D: one of 12 kg at the door, one inside. 100 kg of dry powder and a long shovel in each store. Lay it on gently, never blow into the pool. The argon nozzles blow along the ceiling for the same reason.'], 72, 40, 30)
    s.t(466, 352, 'Sign at every door, both sides', 9, w='bold'); s.p.add_patch(plt.Rectangle((466, 254), 206, 92, fc='#ffd23f', ec=INK, lw=2)); [s.t(569, yy, m, z_, ha='center', w='bold', c=c_) for yy, m, z_, c_ in ((324, 'SODIUM', 28, INK), (306, 'NO WATER   NO CO2   NO FOAM', 14, '#a01010'), (289, 'Argon: no air to breathe', 14, INK), (276, 'Horn sounds: leave at once, shut the door', 11, INK), (264, 'Enter only when the green lamp is on', 11, INK))]
    y = s.notes(['#State', 'A concept with amounts, places and pipe routes (routes/F.json). Not a tested system.', '#Detection', 'Two sampling units for sodium smoke, a wire on the tray, and the pressure of the nitrogen in the jacket (set M). The smoke detectors of the room stay as they are.', '#Power', f'{len(ROOMS)} panels GR of 0.3 kW, life safety. Without power the outlet and the dampers are shut and the argon can be opened by hand.', '#To be checked against the code', 'NFPA 484 for burning metals, NFPA 2001 for the argon', '#Open points', 'Test with burning sodium; tightness of the doors; walls for 250 Pa both ways; how long the sodium stays hot'], size=8.2)
    from fire_plan import marks
    import plumb; y = plumb.keys(s, [('#d8eef2', INK, None, 'Room with sodium, argon'), ('#e4f3e6', INK, None, 'Store with the argon bottles'), ('line', NAC, '-', 'Sodium pipe in its jacket'), ('line', NAC, (0, (3, 1.5)), 'Drip tray'), ('line', ARG, '-', 'AR  Argon pipe DN 40'), ('line', '#d08a00', '-', 'OPV  Outlet to space')], y-3); marks(s, [('D', ARG, 'Argon nozzle'), ('P', ARG, 'GR  Panel, key and sign at the door'), ('X', '#8a1f1f', 'Hold button inside'), ('^', '#7b5a00', 'Powder class D, 12 kg'), ('o', '#0b5a8a', 'Oxygen detectors')], y); finish(s, pdf)
def checks():
    o = calc(); check(o.trayv >= o.set, 'Generator rooms: the drip tray holds the sodium of a whole set, m3', f'{o.trayv:.2f}, {o.set:.2f}'); check(o.out <= .020, 'Generator rooms: outlet of set M, m2, 0.020 agreed', o.out)
    for t, P_, d in runs(): check(by_id()[t[3:]].fp.contains(Point(P_[-1][:2])), f'{t}: argon pipe ends in its room', t[3:])
def jobs(): return [('F-228', sheet, ())]
