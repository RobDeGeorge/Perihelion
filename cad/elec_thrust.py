"""Sheet E-722: power and cable ways of the small thrusters for the slow flat turn. Decided by the Captain on 31 December. Places of the pods: 3D model. Pumps, valves and gauges: set P. The rest is of this set"""
import math; from types import SimpleNamespace as N_; from elec_balance_draw import *; from elec_draw import draw, line, label, t2; import geom as G; from mech_draw import wrap_text; from shapely import affinity; from geom import polys
PODS = [(f'THR-{i+1}', x, y, z) for i, (x, y, z) in enumerate(((29., 462., 13.), (29., 462., -13.), (-29., 462., 13.), (-29., 462., -13.), (85., -442., 37.), (85., -442., -38.), (-85., -442., 37.), (-85., -442., -38.)))]
F, COM, JETS = 11.6, -158., 5      # kN at each end for a turn of 0.6 degrees a second in 24 h (set P, P-243), y of the middle of the mass (set S), jets in a pod
KW = [('Sparks, 24 V, two bells at a time, 0.05 kW each', .1), ('Valves: two on the line, two at each of two bells', .2), ('Heaters of box and valves', .4), ('22 gauges, control box', .2)]      # kW a pod, assumed
WAY = {'TW-A1': N_(side='A', frm='LM-23H-A, 23ES13', pts=[(51., 381., 3.3), (27., 382., 3.3), (27., 394.7, 3.3), (27.5, 395., 3.3), (27.5, 395., 11.8), (27.5, 430., 11.8), (27.5, 460., 9.2), (27.5, 460., 7.6)], pods=(0, 1), via='deck 23, on the ladder CL-23-A; sensor bay starboard'),
       'TW-B1': N_(side='B', frm='LM-23J-B, 23EP13', pts=[(-51., 381., 3.), (-49., 381., 3.), (-49., 383., 3.), (-49., 383., -1.2), (-44., 388., -1.2), (-43., 395., -1.2), (-43., 395., 11.8), (-36.2, 430., 11.8), (-31., 455., 9.6), (-27.5, 460., 9.2), (-27.5, 460., 7.6)], pods=(2, 3), via='down to deck 24, new sleeve at y 394.7; sensor bay port'),
       'TW-A2': N_(side='A', frm='LM-06RD-A, 06RC23', pts=[(-6., -413., 66.), (20., -424.6, 66.), (20., -424.6, 51.), (43., -424.6, 51.), (43., -424.6, 27.), (77., -424.6, 27.)], pods=(4, 5), via='upper engine plant; hall of the rear engines, starboard'),
       'TW-B2': N_(side='B', frm='LM-06RD-B, 06RC23', pts=[(-12., -413., 64.5), (-20., -424.6, 64.5), (-20., -424.6, 51.), (-43., -424.6, 51.), (-43., -424.6, 27.), (-77., -424.6, 27.)], pods=(6, 7), via='upper engine plant; hall of the rear engines, port')}
long = lambda p: sum(math.dist(a, b) for a, b in zip(p, p[1:])); kw = sum(k for _, k in KW)
def tail(w, i):
    """m from the box at the end of a way to a pod, along the axes"""
    return sum(abs(a-b) for a, b in zip(w.pts[-1], PODS[i][1:]))
def drop(w): I = 2*kw*1000/(EM.SQ3*480*.9); return I, 100*EM.SQ3*I*long(w.pts)*1.1*.00161*.9/480      # A and %, 6 AWG copper, 1.61 ohm a km, 480 V, ten percent more length for bends
def free():
    """{way: (m to the nearest run of the other sets that it does not ride on, its tag)}; steel is not looked at"""
    import json, os; R = []
    for f in 'EFMPT':
        for q in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'routes', f+'.json'))):
            h = max(q.get('w') or 0, q.get('h') or 0, q.get('d') or 0)/2; R += [(q['tag'], h, a, b) for a, b in zip(q['pts'], q['pts'][1:]) if not q['tag'].startswith(('CL-23', 'DT-23', 'TW-', 'DV-'))]
    A, B, H = (np.array([r[i] for r in R], float) for i in (2, 3, 1)); u = B-A; L = (u*u).sum(1)+1e-9; o = {}
    for t, w in WAY.items():
        best = (99., '')
        for a, b in zip(w.pts, w.pts[1:]):
            for s in np.linspace(0, 1, max(2, int(math.dist(a, b)/.25))):
                p = np.array(a)+(np.array(b)-np.array(a))*s; k = np.clip(((p-A)*u).sum(1)/L, 0, 1); d = np.linalg.norm(A+u*k[:, None]-p, axis=1)-H-.03; i = int(d.argmin()); best = min(best, (float(d[i]), R[i][0]))
        o[t] = best
    return o
def apart(a, b):
    f = lambda p: np.array([np.array(x)+(np.array(y)-np.array(x))*s for x, y in zip(p, p[1:]) for s in np.linspace(0, 1, 60)]); return float(np.linalg.norm(f(WAY[a].pts)[:, None]-f(WAY[b].pts)[None], axis=2).min())
bow, stern = PODS[0][2]-COM, COM-PODS[4][2]
LOST = [('One pod', 'its twin over or under it fires two jets instead of one', 'full turn, 24 h', f'{F*38/(F*(bow+stern))*100:.0f} % of the torque tips the ship; the other pods hold it'),
        ('One way to the bow: two pods of one side', 'stern pods do the turns that need this side', f'{(bow+stern)/stern:.1f} times the push, or {24*(bow+stern)/stern:.0f} h', 'the ship also gets a slow drift, the stop takes it back'),
        ('One way to the stern: two pods', 'bow pods do it', f'{(bow+stern)/bow:.1f} times the push, or {24*(bow+stern)/bow:.0f} h', 'the same'),
        ('Side A or side B dead', 'one side of the ship is dead at bow and stern: the other side turns one way with the bow pods, the other way with the stern pods', 'as above', 'a switch with a key ties both boxes of an end to the live side'),
        ('Both lines through the spine', 'each end follows its own gyros and the last order', 'full turn', 'the ends see the rate of turn, not each other'),
        ('Bridge', 'panel TPX-2 in the reactor control room 05RS01', 'full turn', 'two keys there too'), ('One gyro pack or controller', 'the other one: three gyros at the bow, three at the stern', 'full turn', '2 of 3')]
def checks():
    f = free(); return [('Thrusters: ways are free of the runs of E, F, M, P, T, m', min(v[0] for v in f.values()) > .05, ', '.join(f'{t} {v[0]:.2f} ({v[1]})' for t, v in f.items())), ('Thrusters: the two ways of an end stand apart, m', apart('TW-A1', 'TW-B1') > 20, f"bow {apart('TW-A1', 'TW-B1'):.1f}, stern {apart('TW-A2', 'TW-B2'):.1f}: both start in room 06RC23"), ('Thrusters: drop in the cable', max(drop(w)[1] for w in WAY.values()) < 5, f'{max(drop(w)[1] for w in WAY.values()):.1f} %')]
def e722(no, pdf):
    s = Sheet(no, 'Small thrusters: power and cable ways', '1:2000', 'Eight pods for the slow flat turn when the field plates are lost', where=[(8, box(-45, 394.7, 45, 470)), (30, box(-78, -425, 78, -405))]); head(s, 18, 562, 'A  From above, bow to the right, 1:2000'); a = s.view(18, 446, 500, 110, -500, -110, 2000, z=0.); T2_ = lambda g: affinity.affine_transform(g, [0, 1, -1, 0, 0, 0])
    [draw(a, T2_(q), '#eef1f3', '#b8c2ca', .4, 1) for z in (-30., 0.) for q in polys(G.hull(z))]
    for t, w in WAY.items(): line(a, [(y, -x) for x, y, z in w.pts], COL[w.side], 1.6, 8)
    for i in (0, 2, 4, 6): x, y = PODS[i][1:3]; draw(a, box(y-4.5, -x-2.4, y+4.5, -x+2.4), '#c0392b', '#c0392b', .4, 9); label(a, y+(0 if y > 0 else 16), -x+(9 if x < 0 else -9), f'{PODS[i][0]} over {PODS[i+1][0]}', 2.1, INK)
    label(a, 335, -38, 'TW-A1', 2.3, CA); label(a, 335, 38, 'TW-B1', 2.3, CB_); label(a, -385, -52, 'TW-A2', 2.3, CA); label(a, -385, 52, 'TW-B2', 2.3, CB_)
    for x, y, m in ((0, 220, 'bridge\nTPX-1'), (23, -413, 'reactor control\nTPX-2')): draw(a, box(y-3, -x-3, y+3, -x+3), INK, INK, .4, 9); label(a, y+(0 if y > 0 else 40), -x+11, m, 2.1, INK)
    y = s.table(18, 430, [('Pod', 26, 'l'), ('x', 18, 'r'), ('y', 20, 'r'), ('z', 18, 'r'), ('Side', 16, 'c'), ('Box', 24, 'l'), ('m from box', 32, 'r')], [[t, f0(x), f0(v), f0(z), *next((w.side, 'TPB-'+q[3:], f'{tail(w, i):.0f}') for q, w in WAY.items() if i in w.pods)] for i, (t, x, v, z) in enumerate(PODS)], 6.8, head='B  Pods of five jets, 3D model')
    s.table(200, 430, [('One pod, kW *', 128, 'l'), ('kW', 24, 'r')], [[n, f'{k:.1f}'] for n, k in KW]+[['Together', f'{kw:.1f}'], ['Eight pods, heaters only, every day', f'{8*KW[2][1]:.1f}'], ['Pumps, both sides, at the board', f'{__import__("elec_balance").JET:.0f}'], ['  JPO-32-S1, P1 oxygen, 7.5 kW motor', 'S2, P2 spare'], ['  JPH-32-S1, P1 hydrogen, 18.5 kW motor', 'S2, P2 spare']], 6.8, head='C  Load')
    y = s.table(18, y-20, [('Way', 24, 'l'), ('Side', 14, 'c'), ('From', 66, 'l'), ('Through', 172, 'l'), ('m', 16, 'r'), ('A at 480 V', 32, 'r'), ('Drop %', 26, 'r'), ('Nearest run of another set', 90, 'l')], [[t, w.side, w.frm, w.via, f'{long(w.pts):.0f}', f'{drop(w)[0]:.0f}', f'{drop(w)[1]:.1f}', '{1}: {0:.2f} m'.format(*fr)] for (t, w), fr in zip(WAY.items(), free().values())], 6.8, head='D  Four ways, each a steel tube of 53 mm with 6 AWG and one fibre rope')
    y = s.table(18, y-20, [('Lost', 104, 'l'), ('What does the work then', 224, 'l'), ('Turn', 92, 'l'), ('Note', 180, 'l')], LOST, 6.8, head='E  What may fail. The ship still turns, stops and holds its axis')
    wrap_text(s, 18, y-18, ['#Start on a dead ship', f'Batteries FSB of E-721 first chill the pumps, then run them: {__import__("elec_balance").JET/2:.0f} kW a side for {__import__("elec_plates_draw").FS.hj:.1f} h. After about 4 min the fuel cells take over. Order: C-739. Each pod has a control box with its own battery of 1 kWh, set P: 0.9 kW for about 1 h while the board is dead.', '#Two ways', f'At the bow side A runs on deck 23 to starboard and side B on deck 24 to port, {apart("TW-A1", "TW-B1"):.0f} m apart, in two sensor bays. No other set may lay a line of propellant through both bays: wish to set P. Through the spine the order goes by fibre: A above the ceiling of the main corridor, B under its floor in a duct of 2 h. That is one corridor. So each end can work alone.', '#Stern', 'Both boards stand in room 06RC23. A fire there takes both: then the bow turns the ship alone.'], 640, 8., low=20)
    s.notes(['#Decided', 'Captain, 31 December: power and control by this set, two ways to the bow, any one pod may fail, by hand from the bridge and a second place.', '#Numbers', f'Push {F:.1f} kN at each end, 24 h, P-243. Middle of the mass y {COM:.0f}. Arms {bow:.0f} m to the bow, {stern:.0f} m to the stern.', '#Jets', 'If only one jet of a pod points outward, the longer times count. If three do, the ship turns in 24 h with one end alone: maker, 3D CAD set.', '#Load', f'The {8*KW[2][1]:.1f} kW of heaters, and 8 kW for the relief valves of the shield tank, are taken off the allowance of the reactor auxiliaries.', '#Sign *', 'Numbers of valves, sparks, gauges and pumps: set P, P-244, P-245. Their kW are assumed.', '#Not checked', 'Steel in the ways, sleeves through y 394.7, the hull at the pods, the floors of deck 6. 3D CAD set and set S.', '#See', 'C-739, E-721, P-243 to P-245.'], 566, size=8.); s.save(pdf)
