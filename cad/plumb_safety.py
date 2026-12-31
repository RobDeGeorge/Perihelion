"""Devices that had no pipe: airlocks and docking collars (P-246), pads of the hangar (P-247), medical gases to the beds (P-248), heads of the rear engines (P-249). Drawn after the list of the auditor, schedules/devices.csv, 31 December. Sheets: plumb_safety_draw.py.   run: python plumb_safety.py  prints the numbers"""
import functools, json, math, os
import plumb_types
import plumb_cryo as CR, plumb_rear as RR, plumb_turn as TN
from plumb_cryo import check, plen
from types import SimpleNamespace as N
HERE = os.path.dirname(os.path.abspath(__file__)); AIR, O2_, CW, MA, MV = 'compressed air', 'oxygen', 'domestic cold water', 'medical air', 'medical vacuum'
LOCKS = ('23ES01', '23ES03', '23ES05', '23ES09', '23EP01', '23EP03', '23EP05', '23EP09'); MEDS = ('10TS01', '10TS06', '10TP01', '10TP06', '10TA01'); QUAR = ('23EN41', '23EN45')
LOCK = (5.42, 9.40, -2.94, 2.92, 3.0); BEDS = (-9.6, -6.4, -3.2); POD, TABLE = 2.9, (8.75, .15)          # source/eva.py: x, y, height of the lock; source/medbay.py: beds, pod, table
PX, PADS, PYL = 26., (199., 217., 235.), 11.2          # source/build_hangar.py: middle of the pads, pylon
ENDS = {}          # {(room, system): end of its branch}, filled by plumb.py before the routes are written, else from the last routes/P.json
def ends():
    if not ENDS: take([(q['sys'], q['tag'], q['pts']) for q in json.load(open(f'{HERE}/routes/P.json'))])
    return ENDS
def take(R):
    """R = [(system, tag, points)] of the whole set"""
    ENDS.clear(); L = lambda ok: [(tuple(map(float, a)), tuple(map(float, b))) for q, t, p in R if ok(q, t) for a, b in zip(p, p[1:])]
    for s, t, p in R:
        if t[:3] == 'IV-': ENDS[t[3:9], s] = tuple(map(float, p[-1]))
    for s in (MA, MV): ENDS['main', s] = L(lambda q, t: q == s and t in ('MA-10', 'MV-10'))
    for t_ in ('CW', 'VD', 'CA'): ENDS[t_] = L(lambda q, t: t == f'{t_}-23')
    runs.cache_clear(); calc.cache_clear()
def near(L, p):
    """point on the pieces L that lies nearest to p"""
    o = []
    for a, b in L:
        d = [b[i]-a[i] for i in range(3)]; l = sum(q*q for q in d); t = 0. if l < 1e-9 else max(0., min(1., sum((p[i]-a[i])*d[i] for i in range(3))/l)); c = tuple(a[i]+t*d[i] for i in range(3)); o.append((math.dist(c, p), c))
    return min(o)[1]
@functools.lru_cache(None)
def rooms():
    import geom as G, sheet
    if not getattr(G, 'DECKS', None): sheet.load()
    return {r.id: r for d in G.DECKS.values() for r in d.rooms}
def frame(i):
    """(to ship, to room) of a placed room; x along the corridor, +y away from it"""
    r = rooms()[i]; a = r.at; c, s = math.cos(a['yaw']), math.sin(a['yaw']); X, Y, Z = a['at'][0], -a['at'][2], a['at'][1]
    return (lambda x, y, h: (X+x*c-y*s, Y+x*s+y*c, Z+h)), (lambda p: ((p[0]-X)*c+(p[1]-Y)*s, -(p[0]-X)*s+(p[1]-Y)*c, p[2]-Z))
def way(T, a, *P): return [a]+[T(*p) for p in P]
def on(tag, y):
    """place of a thruster line at y under the fore ship"""
    from plumb_turn_way import WAY
    for a, b in zip(WAY[tag], WAY[tag][1:]):
        if min(a[1], b[1]) <= y <= max(a[1], b[1]) and abs(a[1]-b[1]) > .5: t = (y-a[1])/(b[1]-a[1]); return tuple(a[i]+t*(b[i]-a[i]) for i in range(3))
def collar():
    """x of the docking door and of the hatch"""
    import geom as G; rooms(); q = [d for k in G.DECKS.values() for d in k.doors if 'DOCKING PORT' in str(d.get('label', ''))]; return max(float(d['p'][0]) for d in q), 120.4
ZD = 2.66          # height of small pipes in the corridors: under the cable trays, over the ceiling
HL = {('23ES03', 'OX'): 3.58, ('23EP03', 'CW'): 3.58, ('23EP05', 'CA'): 3.68, ('23EP05', 'CW'): 3.64, ('23EP09', 'CA'): 3.68, ('23EP09', 'CW'): 3.64}          # (room, tag): height of a small pipe over the ceiling of the room, chosen by a search for the clearest way
hl = lambda i, t: HL.get((i, t), 3.60)
SIDE = {('P', 'CA'): -0.4, ('10TS01', 'MA'): 0.11, ('10TP01', 'MA'): -0.15, ('10TP01', 'MV'): 0.08, ('10TA01', 'MA'): 0.25, ('10TA01', 'MV'): 0.4}          # m that a line steps aside before it goes down past the mains below its own
PADL = (('O2', 'liquid oxygen', 'TO-38', TN.JK[50], 'TO', 188., 8.5, -53.36, -6.6, -4.9, 189.4, 'OV', 'oxygen vent', -56.8), ('H2', 'liquid hydrogen', 'TH-38', TN.JK[65], 'TH', 191.5, 8.9, -52.2, -5.6, -4.3, 193.5, 'HV', 'hydrogen vent', -56.6))          # gas, system, tag, d, thruster line, y of the way in, x and height along the wall, y of the drop and of the coupling from the middle of the pad, y of the vent, tag, system, height over the lane
@functools.lru_cache(None)
def runs():
    """[(system, tag, d, points)]"""
    o = []; a = lambda *q: o.append(q); E = ends(); m = lambda k, P: [(k*x, y, z) for x, y, z in P]
    for i in LOCKS:
        T, L = frame(i); yl = -2.62
        a('lock air', f'AL-{i} fills the airlock', .089, [T(4.6, -3.3, 2.32), T(4.6, -2.72, 2.32), T(4.6, -2.72, 2.72), T(5.95, -2.72, 2.72)])
        e = E[i, AIR]; l = L(e); a(AIR, f'CA-{i} second way into the airlock', .021, way(T, e, (l[0], l[1], hl(i, 'CA')), (l[0], yl, hl(i, 'CA')), (6.6, yl, hl(i, 'CA')), (6.6, yl, 2.7)))
        e = E[i, O2_]; l = L(e); a(O2_, f'OX-{i} to the filling pump of the suits', .021, way(T, e, (l[0], l[1], hl(i, 'OX')), (l[0], -2.50, hl(i, 'OX')), (-2.3, -2.50, hl(i, 'OX')), (-2.3, -2.86, hl(i, 'OX')), (-2.3, -2.86, 1.25)))
        a('oxygen, suits', f'OX-{i} 6.2 MPa to five suits', .0127, [T(-2.3, -2.86, .95), T(-2.3, -2.86, .30), T(-8.55, -2.86, .30)])
        e = E[i, CW]; l = L(e); a(CW, f'CW-{i} cooling water of the suits', .021, way(T, e, (l[0], l[1], hl(i, 'CW')), (l[0], -2.38, hl(i, 'CW')), (-2.75, -2.38, hl(i, 'CW')), (-2.75, -2.86, hl(i, 'CW')), (-2.75, -2.86, .42), (-8.55, -2.86, .42)))
    x0, x1 = collar(); ex = x1-.35
    for k, S in ((1, 'S'), (-1, 'P')):
        for sy, t, d, y, z, zd in ((CW, 'CW', .033, 242.0, 2.5, ZD), (AIR, 'CA', .027, 242.2, 2.7, ZD), ('vacuum drain', 'VD', .054, 238.0, 2.5, ZD)):
            p = near(E[t], (k*93.1, 240., 2.9)); a(sy, f'{t}-23-{S} to the docking collar', d, [p, (p[0]+SIDE.get((S, t), 0.), p[1], p[2]), (p[0]+SIDE.get((S, t), 0.), p[1], zd), (p[0]+SIDE.get((S, t), 0.), y, zd), (k*(x0-.4), y, zd), (k*(x0-.4), y, z), (k*ex, y, z), (k*ex, y, 1.2)])
        a('lock air', f'AL-23-{S} fills the neck of the dock', .089, [(k*(x1-1.6), 241.2, .5), (k*(x1+.2), 241.2, .5)])
        for g, sy, t, d, w, y0, xw, zw, dy, dn, vy, vt, vs, hz in PADL:
            vx = xw+.35; a(sy, f'{t}-{S} from the thruster line to the hangar', d, m(k, [on(w, y0), (50., y0, -35.0), (44., y0, -37.0), (43., y0, -40.4), (xw, y0, -40.4), (xw, y0, zw), (xw, PADS[2]+dy, zw)]))
            a(vs, f'{vt}-38-{S} gas back from the pads', .0603, m(k, [(vx, PADS[2]+dy+.35, zw), (vx, vy, zw), (vx, vy, -40.0), (43.4, vy, -40.0), (43.4, vy, -38.75)]))
            for i, y in enumerate(PADS):
                n = i+1 if k > 0 else i+4; yy, yp = y+dy, y+dn; hv = hz+.35
                a(sy, f'{t}-{n} to pad {n}', d, m(k, [(xw, yy, zw), (xw, yy, hz), (PYL, yy, hz), (PYL, yp, hz), (PYL, yp, -57.9)]))
                a(vs, f'{vt}-38-{n} gas back from pad {n}', .0603, m(k, [(PYL+.3, yp, -57.9), (PYL+.3, yp, hv), (PYL+.3, yy+.35, hv), (vx, yy+.35, hv), (vx, yy+.35, zw)]))
        zc = -52.85; a(AIR, f'CA-38-{S} to the pads', .042, [(-7.029, 200.7, -57.039), (-7.029, 200.7, -56.7), (k*8.4, 200.7, -56.7), (k*8.4, 200.7, zc), (k*8.4, PADS[2]-6.1, zc)]); a(AIR, f'CA-38-{S} to the pads, aft', .033, [(k*8.4, 200.7, zc), (k*8.4, PADS[0]-6.1, zc)])
        for i, y in enumerate(PADS):
            n = i+1 if k > 0 else i+4; a(AIR, f'CA-38-{n} to pad {n}', .033, m(k, [(8.4, y-6.1, zc), (8.4, y-6.1, -57.0), (PYL-.35, y-6.1, -57.0), (PYL-.35, y-4.6, -57.0), (PYL-.35, y-4.6, -57.9)]))
            a('spill drain', f'SP-38-{n} tray of pad {n}, overboard', .1143, m(k, [(12.7, y-4.6, -60.02), (12.7, y-4.6, -65.1)]))
    for i in MEDS:
        T, L = frame(i); h = 3.58
        for j, (sy, t, d) in enumerate(((O2_, 'OX', .015), (MA, 'MA', .015), (MV, 'MV', .028))):
            yl = -2.45+.09*j; w = .12*j; xe = 1.05+w
            if sy == O2_: e = E[i, sy]; xe, _, z = L(e); P = way(T, e, (xe, yl, z), (xe, yl, h))
            else: e = near(E['main', sy], T(xe, -3.6, 3.)); l = L(e); P = way(T, e, (l[0], l[1]+SIDE.get((i, t), 0.), l[2]), (l[0], l[1]+SIDE.get((i, t), 0.), ZD), (xe, l[1]+SIDE.get((i, t), 0.), ZD), (xe, -3.22, ZD), (xe, -3.22, h), (xe, yl, h))
            ym = 2.35+.09*j; a(sy, f'{t}-{i} into the room', d, P); a(sy, f'{t}-{i} header over the beds', d, [T(xe, yl, h), T(xe, ym, h), T(BEDS[0]+.8+w, ym, h)]); a(sy, f'{t}-{i} header to pod and table', d, [T(xe, ym, h), T(TABLE[0]+w, ym, h), T(TABLE[0]+w, 1.0, h), T(TABLE[0]+w, 1.0, 2.25)])
            for n, x in enumerate((*BEDS, POD+.3)): a(sy, f'{t}-{i} {"bed " + str(n+1) if n < 3 else "pod"}', d, [T(x+.8+w, ym, h), T(x+.8+w, 2.84, h), T(x+.8+w, 2.84, 1.45)])
    for i, T, xb, X, yo in bottles():
        for j, (sy, t) in enumerate(((O2_, 'OX'), (MA, 'MA'))):
            x_, ym = xb+.5*j, yo-.3+.1*j; a(sy, f'{t}-{i} from the bottles', .015, [T(x_, -yo, 1.95), T(x_, -yo, 3.55), T(x_, ym, 3.55), T(X[0]+.12*j, ym, 3.55)])
            if X[-1] > x_: a(sy, f'{t}-{i} header, other side', .015, [T(x_, ym, 3.55), T(X[-1]+.12*j, ym, 3.55)])
            for n, x in enumerate(X): a(sy, f'{t}-{i} bed {n+1}', .015, [T(x+.12*j, ym, 3.55), T(x+.12*j, yo, 3.55), T(x+.12*j, yo, 1.45)])
    for k, S in ((1, 'S'), (-1, 'P')):
        h, w = RR.JK['H2', 500], RR.JK['O2', 400]
        a('liquid hydrogen', f'LH-31-{S} to the head of the engine', h, m(k, [(40.5, -390.5, -26.), (40.5, -390.5, -9.), (40.5, -398.6, -9.), (40.5, -398.6, -4.9)])); a('liquid hydrogen', f'LH-49-{S}H from the head through the bulkhead', h, m(k, [(44.4, -398.6, -1.7), (44.4, -398.6, -9.), (49., -398.6, -16.), (49., -457.5, -16.), (43.2, -457.5, -16.)]))
        a('liquid oxygen', f'LO-31-{S} to the head of the engine', w, m(k, [(19.5, -391., -26.), (19.5, -391., -12.), (31.5, -391., -12.), (31.5, -398.6, -12.), (31.5, -398.6, -4.9)])); a('liquid oxygen', f'LO-49-{S}H from the head through the bulkhead', w, m(k, [(27.6, -398.6, -1.7), (27.6, -398.6, -9.), (23., -398.6, -16.), (23., -460., -16.), (21., -460., -16.)]))
    return o
def bottles():
    """rooms with their own bottles: [(room, to ship, x of the bottles, x of the beds, half depth)]"""
    o = [('06RS08', frame('06RS08')[0], -4.6, (-8.8, -5.6), 2.84)]
    for i in QUAR: r = rooms()[i]; o.append((i, (lambda c: lambda x, y, h: (c+x, 274.55+y, h))(r.c.x), 2.6, (-4.4, -1.6, 1.6, 4.4), 5.72))
    return o
SD = (('S', 'starboard'), ('P', 'port')); GS = (('oxygen', 50), ('hydrogen', 65))
VALVES = [(f'XV-{i}-1', f'Fills airlock {i}', 'air', 80, 'motor, 24 V, wheels', 'stays') for i in LOCKS]+[(f'HV-{i}-2', f'Airlock {i}, shut only for repair', 'air', 80, 'hand, locked', 'open') for i in LOCKS]
VALVES += [(f'XV-23-{71+j}', f'Fills the neck of the dock, {n}', 'air', 80, 'motor, 24 V', 'stays') for j, (_, n) in enumerate(SD)]+[(f'XV-38-{1+2*j+i}', f'Pads {n}, {g}, at the thruster line', f'liquid {g}', d, 'spring', 'shuts') for j, (_, n) in enumerate(SD) for i, (g, d) in enumerate(GS)]
VALVES += [(f'XV-38-{11+2*(p-1)+i}', f'Pad {p}, {g}', f'liquid {g}', d, 'spring', 'shuts') for p in range(1, 7) for i, (g, d) in enumerate(GS)]
VALVES += [(f'XV-49-{31+4*j+i}', f'Head of the rear engine, {n}, {g} {w}', f'liquid {g}', d, 'motor, battery', 'shuts') for j, (_, n) in enumerate(SD) for i, (g, w, d) in enumerate((('hydrogen', 'in', 500), ('hydrogen', 'out', 500), ('oxygen', 'in', 400), ('oxygen', 'out', 400)))]
VALVES += [(f'VZ-{i}', f'Zone valves of the medical gases, {i}', 'oxygen, air, vacuum', 15, 'hand, behind glass', 'as left') for i in MEDS]
def equip(): return [(f'OB-{i}', 'Filling pump for suits, oxygen, 6.2 MPa, 0.55 kW, metal diaphragm', i, '0.5 x 0.3 x 0.4') for i in LOCKS]+[(f'OM-{i}', 'Bottles 2 + 2 oxygen, 2 + 2 medical air, 50 L, changes over by itself', i, '1.2 x 0.4 x 1.9') for i in ('06RS08', *QUAR)]
def loads(): return [(t, 'Filling pump for suits', i, 23, .55, 480, 3, 'life safety', 'A' if i[3] == 'S' else 'B', 'yes') for t, _, i, _ in equip() if t[:2] == 'OB']
@functools.lru_cache(None)
def calc():
    o = N(); x0, x1, y0, y1, h = LOCK; o.V = (x1-x0)*(y1-y0)*h*.95; o.kg = o.V*1.2; p0, R, T = 101325., 287., 293.
    def fill(V, p, d, K, pe=.97*p0):
        A = math.pi/4*d*d; t, dt, top = 0., .1, 0.
        while p < pe: C = 1/math.sqrt(1+K); r = max(p/p0, .5283); q = C*A*p0/math.sqrt(R*T)*math.sqrt(2*1.4/.4*(r**(2/1.4)-r**(2.4/1.4)))*R*T/V; top = max(top, q); p += q*dt; t += dt
        return t, top/1000
    o.t, o.rate = fill(o.V, 5e3, .0779, 5.); check(o.t < 600 and o.rate < 3.4, 'Airlock: filled from the ship, s under 600, and rise, kPa/s under 3.4', f'{o.t:.0f}, {o.rate:.1f}'); o.lost = o.kg*5/101.3; o.ca = .02; o.t2 = o.kg/o.ca/60
    o.neck = math.pi*3.4**2*.8; o.tn, o.rn = fill(o.neck, 100., .0779, 3.); o.suit = N(o2=.8, n=5, h=2.); o.suit.kw = 5*.8/(2*3600)*(8.314/32*293*math.log(6200/500))/.3; check(o.suit.kw < .55, 'Filling pump of the suits, kW under 0.55', f'{o.suit.kw:.2f}')
    # pads
    R_ = {t: (d, p) for _, t, d, p in runs()}; o.boat = 10.; P = o.pad = N(boat=o.boat, m=TN.FLOW, t=o.boat*1000/sum(TN.FLOW.values())/60, L={}, dp={})
    for g, t in (('O2', 'TO-38'), ('H2', 'TH-38')): P.L[g] = plen(R_[f'{t}-S from the thruster line to the hangar'][1])+plen(R_[f'{t}-3 to pad 3'][1]); P.dp[g] = CR.loss(g, TN.FLOW[g], TN.ID[TN.DNL[g]], P.L[g], 20.)[0]
    b = TN.calc().L; P.left = {g: (TN.PDEL-b[g, 'bow'].dp)/1000-P.dp[g] for g in P.dp}; check(min(P.left.values()) > 300, 'Pads: pressure left at the hose, kPa, over 300', ', '.join(f'{v:.0f}' for v in P.left.values()))
    A = {g: math.pi/4*TN.ID[TN.DNL[g]]**2 for g in P.L}; P.spill = {g: TN.FLOW[g]*2+A[g]*8*CR.SAT[g][101][2] for g in A}; P.gas = P.spill['H2']/.0838; P.bay = 33.*62*17; check(P.gas/P.bay < .01, 'Pads: hydrogen of a torn hose in the air of the bay, % under 1', f'{P.gas/P.bay*100:.2f}')
    o.bot = 2*50*200*.95/(4*5)/60; o.head = {}          # h of one side of the bottles for four beds at 5 L/min
    for g, S_, n in (('H2', 'LH', 500), ('O2', 'LO', 400)): L = plen(R_[f'{S_}-31-S to the head of the engine'][1])+plen(R_[f'{S_}-49-SH from the head through the bulkhead'][1]); dp, v = CR.loss(g, RR.NEED[g][0]*6*RR.RUN, RR.IDN[n], L, 6.); o.head[g] = N(L=L, dp=dp, v=v)
    return o
def points():
    P = []; a = lambda *r: P.append(r)
    for i in LOCKS: [a(f'airlock {i}', *q) for q in (('pressure in the lock', 'AI', 'kPa', 'both hatches locked while it differs from the other side by over 1'), ('oxygen in the lock', 'AI', '%', 'under 19.5 or over 23.5: alarm'), ('filling pump', 'DO', '', 'stops at 6.2 MPa'), ('suit oxygen', 'AI', 'MPa', '6.2'))]
    for _, n in SD: [a(f'dock {n}', *q) for q in (('pressure in the neck', 'AI', 'kPa', 'hatch opens only within 1 of the ship'), ('leak of the seal', 'AI', 'Pa', 'watched 10 min before the hatch opens'))]
    for p in range(1, 7): [a(f'pad {p}', *q) for q in (('hydrogen in the air', 'AI', '%', '0.4 alarm, 1.0 shuts all pads: two of three'), ('oxygen in the air', 'AI', '%', 'over 23.5 or under 19.5: shuts'), ('cold in the tray', 'AI', 'degC', 'under -40: shuts'), ('hose pulled', 'DI', '', 'shuts'), ('earth cable on', 'DI', '', 'no fuel without it'), ('emergency stop', 'DI', '', 'by wire: valves of the pad and of the side, thruster pumps'), ('pressure at the hose', 'AI', 'MPa', ''))]
    for i in (*MEDS, '06RS08', *QUAR): [a(f'medical gases {i}', *q) for q in (('oxygen', 'AI', 'kPa', '345, 20 % off: alarm at the bed and at the medbay desk'), ('medical air', 'AI', 'kPa', 'the same'), ('vacuum', 'AI', 'kPa', 'over -40: alarm') if i in MEDS else ('side of the bottles empty', 'DI', '', ''))]
    for v in VALVES:
        if v[0][:2] == 'XV' and 'hand' not in v[4]: a(v[0], 'order', 'DO', '', f'{v[5]} without power'); a(v[0], 'open and shut', 'DI', '', '')
    return P
def open_points():
    o = calc(); return [('Air of the airlocks', f'P-246: {o.V:.0f} m³ each. Not drawn yet: the pump that empties the lock back into the ship, and the vent to space for the last 5 kPa.', 'Mechanical'), ('Fuel of the boats', 'P-247: hydrogen and oxygen are assumed, 10 t a boat. Nobody has named it.', 'Lead, Owner'), ('Coupling for boats', 'P-246: hose couplings of the dock and boats are not named.', 'Lead'), ('Head of the rear engines', 'P-249: what the head does with the liquid is not known, so the lines have a straight way too, P-229.', '3D CAD')]
def write():
    import csv; r3 = lambda p: [round(float(c), 2) for c in p]; R = [('what', 'name', 'x', 'y', 'z', 'size', 'for')]
    for i in LOCKS: T, _ = frame(i); R += [('hole', f'{i} wall to the corridor', *r3(T(4.6, -3.0, 2.32)), '0.14 m', 'A, tight sleeve'), ('hole', f'{i} wall of the lock', *r3(T(5.36, -2.72, 2.72)), '0.14 m', 'A, tight sleeve'), ('hole', f'{i} wall of the lock', *r3(T(5.36, -2.62, hl(i, 'CA'))), '0.05 m', 'A, tight sleeve'), ('valve', f'XV-{i}-1', *r3(T(5.0, -2.72, 2.72)), '24 V', 'E')]
    for k, S in ((1, 'S'), (-1, 'P')):
        R += [('hole', f'bay {S}, wall over the opening, {n}', k*43., y, -39., f'{d} m', 'S') for n, y, d in (('oxygen', 188., .25), ('hydrogen', 191.5, .30), ('oxygen vent', 189.4, .12), ('hydrogen vent', 193.5, .12))]+[('hole', f'bay {S}, ceiling, {n}', k*x, y, -42., f'{d} m', 'S') for n, x, y, d in (('oxygen', 8.5, 188., .25), ('hydrogen', 8.9, 191.5, .30), ('oxygen vent', 8.85, 189.4, .12), ('hydrogen vent', 9.25, 193.5, .12))]+[('hole', f'bay {S}, floor and belly, tray at y {y-4.6:.1f}', k*12.7, y-4.6, -60., '0.18 m', 'S') for y in PADS]
        R += [('hole', f'engine hall {S}, aft wall, {n}', k*x, -425., -16., f'{d} m', 'S') for n, x, d in (('hydrogen', 49., 1.05), ('oxygen', 23., .75))]
    with open(f'{HERE}/schedules/P_safety.csv', 'w', newline='', encoding='utf-8-sig') as f: csv.writer(f).writerows(R)
if __name__ == '__main__':
    o = calc(); print(vars(o)); print(len(runs()), 'pipes', collar())
