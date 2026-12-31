"""Round 4: sodium pipes from the four generator cells in the reactor hall to the radiator, argon outlets, both oil loops of a cell. pipes() is the one source for sheets M-245 to M-248, schedule, checks and 3D routes. Also the hydrogen vents of the fuel cells, M-250.
Places of the cells: 3D CAD set, generator_cell_place.csv (branch claude/lucid-bardeen-x7mk3j, edf864f). Decisions: COORDINATION.md, Round 4."""
import csv, functools, json, math, os, re, numpy as np; from sheet import *; import geom as G, mech_plant as MP, mech_model as MM, mech_rooms as MR, mech_cold as CO, mech_ext as XT, mech_fuel as FU, mech_big as BG; from mech_draw import *; from mech_plan import fmt; from mech_plant import N, motor, PUMP_EFF
from shapely.geometry import MultiPoint
# ---------------------------------------------------------------- the cells
CELLS = {'A1': 0, 'B1': 180, 'A2': 90, 'B2': 270}                      # degrees round the core; the order is the one of IL-NA-1 to 4
CORE, F_Z, C_IN, C_TOP = (0., -344.), -32., 3.80, -27.84             # middle of the core, floor, clear height, top of the roof
CELL = (18.15, 24.30, -351.30, -336.70)                              # outside of A1: x0, x1, y0, y1; the others are the same turned
P_HOT, P_COLD, P_AR, P_OIL, P_CO, P_CAB = -341.05, -339.45, -342.55, -346.20, -349.00, -347.90   # y of the openings in the wall x 24.30 of A1
Z_OP, Z_AR = -28.85, -29.05; DOORS = (-338.05, -350.20)
def at(c, x, y, z=None):
    """a place of cell A1 in the cell c"""
    a = math.radians(CELLS[c]); u, v = x-CORE[0], y-CORE[1]; k, s = round(math.cos(a)), round(math.sin(a)); q = (CORE[0]+k*u-s*v, CORE[1]+s*u+k*v); return q if z is None else (*q, z)
def quad(c, x0, x1, y0, y1): p, q = at(c, x0, y0), at(c, x1, y1); return box(min(p[0], q[0]), min(p[1], q[1]), max(p[0], q[0]), max(p[1], q[1]))
side = lambda c: 1 if c[0] == 'A' else -1
E_SIDE = lambda c, k='A': c[0] if k == 'A' else 'AB'[c[0] == 'A']       # A1, A2 on side A, B1, B2 on side B, standby on the other one
# ---------------------------------------------------------------- sodium: route
JACKET, AR_D, Z_HALL, Y_UP, Z_SH = .60, .426, (-24.95, -25.75, -26.75), (-385.2, -386.0, -386.85), 63.05     # outside of the jacket; argon pipe with its coat; height in the hall and double wall; y in the riser, each for hot, cold, argon; top of the shaft
X_UP = {'A1': 35., 'A2': 36., 'B1': -36., 'B2': -35.}                    # the pipes of one set stand over each other in the double wall and behind each other in the riser
ACROSS = (-309.6, -308.8, -310.4)                                     # y of A2 on its way to the side, before the bow end of the big turbines (-312.8); B2 the same turned, but its argon goes behind the sodium: the cable of set E rises at y -377.6
# in front of A1, B1 and B2 all pipes run along the outside of the cell, within 1.5 m of its wall, over the doors, and leave at the end of door 2: the lifting frame and the parts it sets down need the floor in front. Places in the axes of A1
STACK = N(cells=('A1', 'B1', 'B2'), x=25.45, z=(-25.85, -26.50, -27.10), y=(-350.55, -349.40, -349.40), xo=24.60, zo=(-27.90, -27.60, -28.38, -28.15), yo=(-351.00, -350.75, -351.50, -351.25), off={'A1': 0., 'B1': 0., 'B2': -.75}, argon=(25.05, -28.43), cable=(25.50, -28.80), top=-25.5, deep=1.5)      # sodium and argon outlet: x, heights and y where they turn away (hot, cold, argon); oil: x, heights, y where it rises; how much further out the sodium and argon of B2 turn; places kept free for the argon of set F and the 13.8 kV cable of set E: x, z
OUTSIDE = ((30.156, 63.66), (23.306, 84.56)); Z_OUT, Y_AR, X_HS = 63.60, -388.40, 2.4      # x, z of the middle of all pipes at the foot and the top of the slope of the hull, 0.56 m over it (3D CAD set, equipment/sodium_channel_connections.csv), in the covered channel, M-259; height over the shoulder; argon outlets, behind the channel; end inside the pump housing
Y_SL = {(1, 1): -381.15, (0, 1): -381.90, (0, 0): -382.90, (1, 0): -383.65}; X_SH = {(0, 0): 33.5, (1, 0): 32.6, (1, 1): 36.66}      # (hot 0 or cold 1, outer set 1): y on the slope, between the windows of decks 4, 5 and 6; x where the pipe goes to the bow over the shoulder
B1_Y = (-349.40, -350.55)      # y where hot and cold sodium of B1 turn to the side wall
def way(c, i):
    """points of hot (0), cold (1) sodium or argon outlet (2) of a cell"""
    y0, z0, s = (P_HOT, P_COLD, P_AR)[i], (Z_OP, Z_OP, Z_AR)[i], side(c); X, z, yu = X_UP[c], Z_HALL[i], Y_UP[i]; a = at(c, 22.9 if i < 2 else 24.1, y0, z0)
    if c == 'B1' and i < 2:      # sodium of B1 leaves at the aft end of the cell, away from the doors of the refuges R30 and R142; the cold pipe goes under the hot one
        x_, y_, q = -STACK.x, a[1], B1_Y[i]; L = [a, (x_, y_, z0), (x_, y_, STACK.z[1]), (x_, q, STACK.z[1]), (x_, q, z)] if i == 0 else [a, (x_, y_, z0), (x_, q, z0), (x_, q, z)]; b = L[-1]
    elif c == 'B1':              # its argon outlet too: inside of the sodium pipes, over their stubs, then behind them
        L = [a, (-24.72, a[1], z0), (-24.72, a[1], -27.85), (-24.72, -351.55, -27.85), (-24.72, -351.55, STACK.z[2])]; b = L[-1]
    elif c in STACK.cells:
        q = STACK.y[i]+STACK.off[c]; zs = STACK.z[(1, 0, 2)[i]]; L = [a, at(c, STACK.x, y0, z0), at(c, STACK.x, y0, zs), at(c, STACK.x, q, zs)]; b = L[-1]      # the cold pipe is the upper one: it comes first from the bow and passes over the riser of the hot one
        if i == 0: L.append((*b[:2], z))
    else: b = at(c, 24.9, y0, z0); L = [a, b, (*b[:2], z)]
    if c in ('A2', 'B2'): y = ACROSS[i]; y = y if c == 'A2' else -380. if i == 2 else 2*CORE[1]-y; L.append((b[0], y, z)); L.append((X, y, z))
    else: L.append((X, b[1], z))      # cold sodium and argon climb the last 0.10 and 0.35 m on the way to the side wall, so they drain back to the cell
    L += [(X, yu, z)]
    if i == 2: return L+[(X, yu, Z_SH-1.45), (X, Y_AR, Z_SH-1.45), (X, Y_AR, Z_SH+1.6)]
    k = (i, int(abs(X) > 35.5)); yo = Y_SL[k]; T = {(0, 1): [(X, yo)], (0, 0): [(s*X_SH[0, 0], yu), (s*X_SH[0, 0], yo)], (1, 0): [(s*X_SH[1, 0], yu), (s*X_SH[1, 0], yo)], (1, 1): [(s*X_SH[1, 1], yu), (s*X_SH[1, 1], yo)]}.get(k); return L+[(X, yu, Z_OUT)]+[(*q, Z_OUT) for q in T]+[(s*x, yo, q) for x, q in OUTSIDE]+[(s*X_HS, yo, OUTSIDE[1][1]+.10)]
leng = lambda P: sum(math.dist(a, b) for a, b in zip(P, P[1:]))
# ---------------------------------------------------------------- sodium: sizes
NA = N(kw=12430., q=52.4, T=(672., 452.), cp=1.27, rho=850., nu=3.3e-7, cooler=290., core=1.9, p_max=16., melt=98.)      # one set at full power, 5,500 kW at 29 %; L/s; K hot and cold; kJ/kgK, kg/m3, m2/s; kPa lost in the cooler of the set and m3 in it, 3D CAD set; bar at the cell with the height of the riser, loop at rest; degC
RG = N(tubes=40, bore=.020, L=53.2, man=18.2, man_d=.106, hdr=139., hdr_d=.2065, panels=15, tube_kpa=16., branch=.070, top=147.6, house=90., cell=-28.85)      # one loop in the radiator, 3D CAD set, cad/equipment/radiator.py: tubes in a panel, their bore and length m, manifolds of a panel m, bore; each header pipe m, bore; panels; kPa in the tubes; bore of a branch with its valve; heights: top of the tubes, pump and cushion, cell
P_TOP, P_DES = 1.5, (28., 16.)      # bar abs. of argon at the top of the radiator; bar over the outside that the loop is made for: cell and lower riser, from the roof up (3D CAD set)
rho_na = lambda T: 219+275.32*(1-T/2503.7)+511.58*math.sqrt(1-T/2503.7)      # kg/m3 at T in K, published formula for liquid sodium
KW_SET, EFF_SET, RUN, HOLD, K_INS, T_AIR_, EXP = 5500., .29, 3, 120., .05, 30., 17.5e-6      # kW, efficiency, sets that run; degC of a standing loop; W/mK; degC round the pipes; 1/K stainless
@functools.lru_cache(None)
def sodium():
    s = N(NA); s.kw_all = s.kw*RUN; s.p = next(p for p in MM.PIPES if p[0] == 'DN200'); s.v, r = MM.pipe_dp(s.q, s.p[1], s.nu); s.r = r*s.rho/1000; s.L = {c: (leng(way(c, 0))+leng(way(c, 1)))/2 for c in CELLS}; s.Lmax = max(s.L.values()); s.loss = {c: 2*l*1.5*s.r/1e5 for c, l in s.L.items()}; s.vol = {c: 2*l*math.pi*(s.p[1]/2000)**2 for c, l in s.L.items()}
    f = lambda t: 2*math.pi*K_INS*(t-T_AIR_)/math.log(JACKET*1000/s.p[2]); s.w_hot, s.w_cold, s.w_hold = f(s.T[0]-273.15), f(s.T[1]-273.15), f(HOLD); s.hold = {c: 2*l*s.w_hold/1000 for c, l in s.L.items()}; s.trace = {c: math.ceil(h*1.2) for c, h in s.hold.items()}; s.grow = EXP*(s.T[0]-293)*(Z_SH-Z_HALL[0])*1000
    # whole loop with radiator and cooler; growth from the holding temperature to full power; pressure with the pump in the cold pipe on the roof
    c2 = lambda d: math.pi*d*d/4; q = RG; s.v_tube = q.tubes*q.L*c2(q.bore)*q.panels; s.v_man = q.man*c2(q.man_d)*q.panels; s.v_hdr = 2*q.hdr*c2(q.hdr_d); s.v_rad = s.v_tube+s.v_man+s.v_hdr; s.v_panel = (s.v_tube+s.v_man)/q.panels; s.tot = {c: v+s.v_rad+s.core for c, v in s.vol.items()}; s.vmax = max(s.tot.values()); s.leg = max(s.vol.values())/2
    R_ = lambda t: rho_na(t); s.grow_v = s.vmax*(R_(HOLD+273)/((R_(s.T[0])+R_(s.T[1])+2*R_(sum(s.T)/2))/4)-1); s.grow_hot = s.vmax*(R_(HOLD+273)/R_(s.T[0])-1); s.cushion = math.ceil(2*s.grow_hot)/2+s.grow_hot
    far = 100/144; vb = s.q/1000/q.panels/c2(q.branch); s.hdr_kpa = 2*100*far**2*s.r/3/1000*1.0; s.branch_kpa = 8*s.rho*vb*vb/2/1000; s.nav_kpa = 4*1.5*s.rho*s.v**2/2/1000; s.own = q.tube_kpa+s.hdr_kpa+s.branch_kpa+s.nav_kpa; s.other = 10*math.ceil(s.own*1.3/10)
    s.g = CO.gen_radiator(); s.head = 10*math.ceil((s.cooler+s.other+100*max(s.loss.values()))*1.1/10); s.pkw = s.q/1000*s.head/.65/.93
    s.p_suck = P_TOP+R_(sum(s.T)/2)*9.81*1.1*(q.top-q.house)/1e5; s.p_cell = s.p_suck+s.head/100+R_(s.T[1])*9.81*1.1*(q.house-q.cell)/1e5-1.013; s.p_out = s.p_cell-s.cooler/100; s.p_max = math.ceil(s.p_cell); return s      # bar abs. at the pump inlet so that the top of the radiator keeps P_TOP, 1.5 bar abs. at 1.1 g; bar over the outside at the cold flange of the cell, pump running
def flex(c, i):
    """[(m, mm growth, MPa)] of the straight pieces of a sodium pipe from the cell to the shaft: each piece pushes the pieces square to it at its two ends, shared by their stiffness; hand check, no pipe program"""
    s = sodium(); P = [p for p in way(c, i) if p[2] < 0]; D_ = s.p[2]/1000; o = []; S_ = [(np.subtract(b, a), math.dist(a, b)) for a, b in zip(P, P[1:])]; S_ = [(v/l, l) for v, l in S_ if l > .05]
    def leg(k, st):
        l = 0; k0 = k; k += st
        while 0 <= k < len(S_) and abs(S_[k][0]@S_[k0][0]) < .5: l += S_[k][1]; k += st
        return l
    for k, (u, l) in enumerate(S_):
        if abs(u[2]) < .9 and l > 3: a, b = leg(k, -1), leg(k, 1); b = b if k < len(S_)-1 else 10.; g = EXP*(s.T[i]-293)*l; o.append((l, g*1000, max(3*165e9*D_*g*x**3/(a**3+b**3)/x**2/1e6 for x in (a, b) if x > .1)))
    return o
# ---------------------------------------------------------------- the two oil loops of a cell, with their exchangers in the cold bay of the heat exchanger hall
GEN_KW, LUBE_KW, AIR_KW, HALL_KW = 148.5, 94., 60., 52.                # kW a set: generator cooler, lubricating oil, air of the cell, air of the hall over the hot ducts
OIL1 = N(kw=GEN_KW+LUBE_KW, cp=2.0, rho=865., nu=1.4e-5, t=(45., 55.), pipe='DN125', head=190., w=(38., 45.))      # mineral oil, assumed: kJ/kgK, kg/m3, m2/s, degC to and from the set, kPa of the loop without pipes, degC of the condenser water
OIL2 = N(kw=AIR_KW+HALL_KW, cp=1.9, rho=870., nu=6e-6, t=(12., 22.), pipe='DN80', head=170., w=(6., 12.))         # thin heat transfer oil, assumed; chilled water
Z_OIL, Z_LOW, XR, YW, CO_BRANCH = (-20.5, -20.85, -21.2, -21.5), 1.5, {'A1': 31.25, 'A2': 30.85, 'B1': -31.25, 'B2': -30.85}, {'A1': -366.0, 'B1': -366.0, 'A2': -366.6, 'B2': -366.6}, 'DN65'
SKID = {'A1': 40.4, 'B1': -40.4, 'A2': 44.8, 'B2': -44.8}; SK = N(y1=-364.6, s1=(3.6, 1.3, 2.2), y2=-367.3, s2=(3.0, 1.1, 2.0), z=-24.)      # x of both cooling sets of a cell; y, length, width, height
HAU = {'A1': (33.2, -349.), 'A2': (33.2, -339.), 'B1': (-33.2, -339.), 'B2': (-33.2, -349.)}; HAU_S = (1.1, 1.9, 1.4); Z_HAU = -18.6      # units for the air of the hall: x, y, size, underside
OD = lambda n: next(p[2] for p in MM.PIPES if p[0] == n)/1000
@functools.lru_cache(None)
def loops():
    """{1: oil of generator and bearings, 2: cold oil of the fan coils}: flow, speed, head, pump, water"""
    o = {}
    for k, l in ((1, OIL1), (2, OIL2)):
        s = N(l); s.q = s.kw/(s.cp*(s.t[1]-s.t[0]))/s.rho*1000; s.p = next(p for p in MM.PIPES if p[0] == s.pipe); s.v, r = MM.pipe_dp(s.q, s.p[1], s.nu); s.L = {c: leng(oil(c, 2*k-2)) for c in CELLS}; s.dp = 5*math.ceil((s.head+2*max(s.L.values())*1.5*r*s.rho/1e6)/5); s.pkw = s.q*s.dp/1000/PUMP_EFF; s.motor = motor(s.pkw); s.lit = {c: 2*l_*math.pi*s.p[1]**2/4000+(200. if k == 1 else 120.) for c, l_ in s.L.items()}; s.wq = s.kw/(4.18*(s.w[1]-s.w[0])); s.wp = MM.size_pipe(s.wq); o[k] = s
    a = o[1]; a.wdp = 120.; a.wkw = a.wq*a.wdp/1000/PUMP_EFF; return o
def z_oil(c, i): return Z_OIL[i]-(0 if c in ('A2', 'B2') else Z_LOW)      # the near sets run under the far ones
def oil(c, i):
    """0, 1: oil of the set to and back; 2, 3: cold oil to and back"""
    s = side(c); y = (P_OIL if i < 2 else P_CO)+(.13 if i % 2 else -.13); far = c in ('A2', 'B2'); z = z_oil(c, i); r = 24.50 if far and i > 1 else 24.85; X, Y = XR[c], YW[c]; x2 = SKID[c]+s*(1.1, .7, -.7, -1.1)[i]; a = at(c, 24.1, y, -28.8); b = at(c, r, y, -28.8); L = [a, b, (*b[:2], z)]
    if c in STACK.cells: k = STACK; q = k.yo[i]; b = at(c, k.xo, q, z); L = [a, at(c, k.xo, y, -28.8), at(c, k.xo, y, k.zo[i]), at(c, k.xo, q, k.zo[i]), b]
    if far: q = -310.4 if c == 'A2' else 2*CORE[1]+310.4; L += [(b[0], q, z), (X, q, z)]
    else: L += [(X, b[1], z)]
    sy, h = (SK.y1, SK.s1[2]) if i < 2 else (SK.y2, SK.s2[2]); L += [(X, Y, z), (x2, Y, z)]; return L+([(x2, sy, z), (x2, sy, SK.z+h)] if far else [(x2, sy+(-.65 if i < 2 else .55), z)])
def hau_pipe(c, i):
    s = side(c); x, y = HAU[c]; z = z_oil(c, 2+i); y1 = y+(.35 if i else -.35); return [(XR[c], y1, z), (s*(abs(x)-HAU_S[0]/2-.15), y1, z), (s*(abs(x)-HAU_S[0]/2-.15), y1, Z_HAU+.5), (s*(abs(x)-HAU_S[0]/2), y1, Z_HAU+.5)]
# ---------------------------------------------------------------- hydrogen vent
Z_V, V_O, V_I, U_X, U_OUT, V_END, Z_MOD = 3.30, 5.60, 1.01, 11.35, 6.39, 7.75, 2.20      # over the floor, along the outer row, along the inner row, crossing, way out, end outside, port of a module
PORT = {'24EP07': [(-10.66+1.3*i, 5.6) for i in range(16)]+[(2.54+1.3*i, 1.01) for i in range(6)]+[(11.16, 1.02), (11.15, 2.32)], '24ES07': [(-11.5+1.3*i, 5.6) for i in range(16)]+[(3.38+1.3*i, 1.01) for i in range(6)]+[(11.16, 1.86), (11.15, 3.16)]}      # vent of each module, from the solids of the machinery
LHV, P_BACK, T_V, R_H2, PURGE, MACH = 33.33, 110e3, 343., 4124., .01, .10       # kWh/kg; Pa abs. held by the spring valve; K; J/kgK; share of the hydrogen that is let out in use, assumed; share of the speed of sound
def spot(rm):
    """room coordinates of both rooms as mirror images: u along the wall towards aft, v from the door into the room -> function (u, v, height) -> ship"""
    D = MP.design(); r = D.byid[rm]; _, p, n, a, _ = MR.frame(r); a = a if a[1] < 0 else -a; return lambda u, v, h=0.: (*map(float, p+a*u+n*v), r.deck.z+h)
@functools.lru_cache(None)
def vent():
    f = MP.design().fuel; kw = max(float(r['kW rated']) for r in FU.read_('E_fuel_cells.csv')); v = N(kw=kw, full=kw/FU.FC_EFF/LHV); v.rho = P_BACK/R_H2/T_V; v.q = v.full/3600/v.rho; v.c = math.sqrt(1.41*R_H2*T_V); v.L = 2*(U_X+11.5)+V_END; import mech_feeds as FE; v.p, v.v, v.dp = FE.gas(v.q, v.rho, v.L, MACH*v.c, 10e3); v.use = v.full*PURGE; v.d = MM.PIPE_OD[v.p]; return v
def pipes():
    """[(tag, system, points, diameter)]"""
    o = []; v = vent()
    for c in CELLS:
        o += [(f'NAL-{c}', ('sodium hot', 'sodium cold')[i], way(c, i), JACKET) for i in (0, 1)]+[(f'ARO-{c}', 'argon outlet', way(c, 2), AR_D)]
        o += [((f'GCO-{c}', f'CCO-{c}')[i//2], ('oil flow', 'oil return', 'cold oil flow', 'cold oil return')[i], oil(c, i), OD((OIL1, OIL2)[i//2].pipe)+.06) for i in range(4)]+[(f'HAU-32-{c}', ('cold oil flow', 'cold oil return')[i], hau_pipe(c, i), OD(CO_BRANCH)+.06) for i in (0, 1)]
    for i, rm in enumerate(FU.FC_ROOMS):
        P, t = spot(rm), f'HYV-24-{i+1}'; add = lambda L, d: o.append((t, 'hydrogen vent', [P(*q) for q in L], d)); add([(-11.5, V_O, Z_V), (U_X, V_O, Z_V)], v.d); add([(2.4, V_I, Z_V), (U_X, V_I, Z_V), (U_X, V_O, Z_V)], v.d); add([(U_OUT, V_O, Z_V), (U_OUT, V_END, Z_V)], v.d)
        for u, w in PORT[rm]:
            add([(u, w, Z_MOD), (u, w, Z_V)], .027)
            if V_I+.1 < w < V_O-.1: add([(u, w, Z_V), (U_X, w, Z_V)], .027)
    return o
def runs(run): return [run(nm, tag, pts, dia=d) for tag, nm, pts, d in pipes()]
def seg(a, b, c, d):
    """smallest distance of two pieces"""
    p, q, r = np.subtract(b, a), np.subtract(d, c), np.subtract(a, c); A, E_, f = p@p, q@q, q@r; c1, b1 = p@r, p@q; den = A*E_-b1*b1; cl = lambda v: min(1., max(0., v)); s = cl((b1*f-c1*E_)/den) if A > 1e-12 and den > 1e-9 else 0.; t = (b1*s+f)/E_ if E_ > 1e-12 else 0.
    if not 0 <= t <= 1: t = cl(t); s = cl((t*b1-c1)/A) if A > 1e-12 else 0.
    return float(np.linalg.norm(np.array(a)+p*s-np.array(c)-q*t))
CATCH = {'A1': -377.3, 'A2': -380.6, 'B1': -377.3, 'B2': -380.6}; CATCH_S = (2.2, 2.7, 3.4); Z_CATCH = -35.9      # y of the middle of the covered catch tanks in the foot of the double wall, size, floor
SHAFT = (34.3, 36.7, -387.45, -384.75)                               # steel shaft of the riser, x and y, in the gap between the shield tank and the engine plants
WALL = N(x=35.5, t=.020, web=(.100, .015), pitch=.40, strut_z=(-24.50, -25.35, -26.30, -27.10), strut_y=(-385.60, -386.47), y={1: -346., -1: -376.}, z=(-28., -24.), mat='16Mo3', limit=156.)      # steel wall between the two loops of a side, x + and -: thickness, flats on one side and their distance, struts to the double wall and to the shaft where no pipe is in the way, from which y it runs aft to -384 and on in the shaft to z 63; MPa at 400 degC, handbook value
@functools.lru_cache(None)
def wall():
    """the wall under the jet of a pipe that breaks off: 2 p A, no help from the jacket"""
    s = sodium(); w = N(WALL); w.jet = 2*s.p_cell*1e5*math.pi/4*(s.p[1]/1000)**2/1e3; w.plate = w.jet*1e3*w.pitch/8/(.6*w.t**2/4)/1e6; h, tw_ = w.web; af, aw = .30*w.t, h*tw_; zb = (aw*h/2+af*(h+w.t/2))/(af+aw); I = aw*h*h/12+aw*(zb-h/2)**2+af*w.t**2/12+af*(h+w.t/2-zb)**2; zs = sorted((*w.strut_z, *w.z)); w.span = max(b-a for a, b in zip(zs, zs[1:])); w.rib = w.jet*1e3/2*w.span/8/(I/zb)/1e6
    w.area = sum((abs(-384-w.y[k]))*(w.z[1]-w.z[0]) for k in (1, -1))+2*(SHAFT[3]-SHAFT[2])*(Z_SH-w.z[0]); w.mass = w.area*w.t*7.85*1.25; w.gap = (.5-JACKET/2-w.t/2-w.web[0], .5-JACKET/2-w.t/2); return w
def solids():
    """[(tag, box, z0, z1)] of what stands on a floor or hangs on a wall"""
    o = []
    for c in CELLS:
        s = side(c); x = SKID[c]; o += [(f'OCS-23-{c}', box(x-SK.s1[0]/2, SK.y1-SK.s1[1]/2, x+SK.s1[0]/2, SK.y1+SK.s1[1]/2), SK.z, SK.z+SK.s1[2]), (f'CCS-23-{c}', box(x-SK.s2[0]/2, SK.y2-SK.s2[1]/2, x+SK.s2[0]/2, SK.y2+SK.s2[1]/2), SK.z, SK.z+SK.s2[2])]
        x, y = HAU[c]; o += [(f'HAU-32-{c}', box(x-HAU_S[0]/2, y-HAU_S[1]/2, x+HAU_S[0]/2, y+HAU_S[1]/2), Z_HAU, Z_HAU+HAU_S[2]), (f'NCT-{c}', box(s*35.5-CATCH_S[0]/2, CATCH[c]-CATCH_S[1]/2, s*35.5+CATCH_S[0]/2, CATCH[c]+CATCH_S[1]/2), Z_CATCH, Z_CATCH+CATCH_S[2])]
    return o
def model_hits():
    """pipes and boxes of round 4 against the ship model: reactor hall, heat exchanger halls, shield tank, upper engine plant. Where a pipe passes the double wall is left out"""
    bad = []; R = lambda x: 33.8 < abs(x) < 37.2
    for t, nm, P, d in pipes():
        if t[:3] == 'HYV': continue
        for a, b in zip(P, P[1:]):
            q = [(a, b)]
            if abs(a[0]-b[0]) > .5 and abs(a[2]-b[2]) < .5 and max(abs(a[0]), abs(b[0])) > 33.8 and a[2] < 0: s = 1 if a[0]+b[0] > 0 else -1; q = [(a, (s*33.7, *a[1:]))]+([((s*37.3, *a[1:]), b)] if abs(b[0]) > 37.3 else [])
            for p, r in q:
                w = quad(t[-2:], *CELL).buffer(.02)      # where a pipe comes through the wall of its cell the model has no hole
                if w.contains(Point(p[:2])): e = w.boundary.intersection(LineString([p[:2], r[:2]])); p = (e.x+(r[0]-e.x)*.05, e.y+(r[1]-e.y)*.05, p[2])
                for n in ('reactor', 'shield', 'plant_u', 'heat_s' if p[0] > 0 else 'heat_p'):
                    h = BG.hits(n, p, r, d, d)
                    if h: bad.append((t, nm, n, h, [round(v, 1) for v in (*p, *r)]))
    for t, g, z0, z1 in solids():
        x0, y0, x1, y1 = g.bounds; s = 1 if x0 > 0 else -1; n = 'reactor' if t[:3] == 'HAU' else 'heat_s' if s > 0 else 'heat_p'
        if t[:3] == 'NCT': continue
        h = BG.hits(n, (x0+.02, (y0+y1)/2, (z0+z1)/2+.06), (x1-.02, (y0+y1)/2, (z0+z1)/2+.06), y1-y0, z1-z0-.12)
        if h: bad.append((t, n, h))
    cw = BG.cw_at(); S = [(t, g) for t, g, z0, z1 in solids() if t[:3] in ('OCS', 'CCS')]
    for t, g in S:
        for x, y in cw['ch']+cw['pump']:
            if g.distance(rect(math.copysign(x, g.centroid.x), y, 1.3 if (x, y) in cw['ch'] else 1.4, 3.2 if (x, y) in cw['ch'] else 1.3)) < .8: bad.append((t, 'nacelle chiller or pump'))
    return bad
def self_hits():
    """own pipes of different tags against each other, gap under 30 mm; hot against cold of one set too"""
    W = [(t, nm, P, d) for t, nm, P, d in pipes() if t[:3] != 'HYV']; bad = []
    for i, (t, nm, P, d) in enumerate(W):
        for u, n2, Q, e in W[:i]:
            if {t[:3], u[:3]} == {'HAU', 'CCO'} and t[-2:] == u[-2:]: continue
            m = min(seg(a, b, p, q) for a, b in zip(P, P[1:]) for p, q in zip(Q, Q[1:]))-(d+e)/2
            if m < .03: bad.append((t, nm, u, n2, round(m, 2)))
    return bad
def hits():
    """overlaps over 5 mm with the runs of all sets, structure included. The hull frames count"""
    new = [(t, nm, np.array(a, float), np.array(b, float), d) for t, nm, P, d in pipes() for a, b in zip(P, P[1:])]; bad = []; mine = {t for t, *_ in new}
    lo, hi = np.array([np.minimum(a, b)-d/2 for *_, a, b, d in new]), np.array([np.maximum(a, b)+d/2 for *_, a, b, d in new])
    for S_ in 'MPFETS':
        f = f'{HERE}/routes/{S_}.json'
        for q in json.load(open(f)) if os.path.exists(f) else []:
            if S_ == 'M' and (q['tag'] in mine or q['tag'] == 'HXF-24-5' or q['tag'][:3] in ('NAL', 'GCO', 'OPV')): continue
            P = np.array(q['pts'], float); d = q.get('d'); w, h = (d, d) if d else (q.get('w') or .05, q.get('h') or .05)
            for a, b in zip(P, P[1:]):
                R_ = max(w, h)/2; k = ((lo < np.maximum(a, b)+R_) & (hi > np.minimum(a, b)-R_)).all(1)
                for i in np.nonzero(k)[0]:
                    t, nm, p, r, d_ = new[i]; g = seg(p, r, a, b)-d_/2-(min(w, h) if S_ != 'S' else w)/2
                    if S_ == 'S' and q['sys'][:10] == 'Hull frame' and t[:3] == 'NAL' and min(p[2], r[2]) > 63.4: continue      # outside: the hull plate is between them, own check below
                    if g < -.005: bad.append((round(g*1000), t, S_, q['sys'], q['tag'], [round(float(x), 2) for x in (*a, *b)]))
    return bad
def ext_hits():
    """the extract units of both fuel cell rooms, at the place they have now, against the vent pipes and the modules"""
    D = MP.design(); bad = []
    for x in D.h2:
        if x.use != 'fuel cell': continue
        g = XT.place(D, x); P = spot(x.room); own = [q for q in XT.runs(N(h2=[x], byid=D.byid), lambda n, t, p, w, h: (p, w, h))]
        for t, nm, L, d in pipes():
            if not t.startswith('HYV'): continue
            for a, b in zip(L, L[1:]):
                for p, w, h in own:
                    for c, e in zip(p, p[1:]):
                        r = seg(a, b, c, e)-d/2-min(w, h)/2
                        if r < 0 and (abs(c[2]-e[2]) > .01 or abs(a[2]-c[2]) < h/2+d/2 or abs(a[2]-b[2]) > .01): bad.append((x.tag, t, round(r*1000)))
        for u, v in PORT[x.room]:
            m = Point(P(u, v)[:2])
            if g.body.distance(m) < .45 or Point(g.P(g.uo, g.yu)).distance(m) < .45+g.wo/2: bad.append((x.tag, 'module at', round(u, 1), round(v, 1)))
    return bad
def sleeves():
    o = []; b = 700
    for c in CELLS:
        s = side(c); X, D_ = X_UP[c], 'dw'
        for i, nm in enumerate(('sodium hot', 'sodium cold', 'argon')):
            P = way(c, i); w = next((p, q) for p, q in zip(P, P[1:]) if abs(p[0]) < 34 < abs(q[0])); o.append((f'{("NAL", "NAL", "ARO")[i]}-{c}-{("hot", "cold", "w")[i]}', 'hall', 'wall of the reactor hall', f'{s*34:.2f}', f'{w[0][1]:.2f}', f'{w[0][2]:.2f}', f'{(b, b, 550)[i]}', f'{nm}, to the double wall'))
            o.append((f'{("NAL", "NAL", "ARO")[i]}-{c}-roof', 'shoulder', 'outside', f'{X:.2f}', f'{Y_UP[i]:.2f}', f'{Z_SH:.2f}', f'{(b, b, 550)[i]}', f'{nm}, out of the hull, bellows'))
        for i, nm in enumerate(('oil', 'oil back', 'cold oil', 'cold oil back')): o.append((f'{("GCO", "CCO")[i//2]}-{c}-{"fr"[i % 2]}', 'hall', 'both plates of the double wall', f'{s*35.5:.2f}', f'{YW[c]:.2f}', f'{z_oil(c, i):.2f}', f'{(250, 200)[i//2]}', f'{nm}, {(OIL1, OIL2)[i//2].pipe}'))
    for i, rm in enumerate(FU.FC_ROOMS): x, y, z = spot(rm)(U_OUT, 6.7, Z_V); o.append((f'HYV-24-{i+1}', 24, rm, f'{x:.2f}', f'{y:.2f}', f'{z:.2f}', '150', f'Hydrogen vent {vent().p}, arrester outside'))
    return o
def stack_ok():
    e = JACKET/2; return STACK.x+e-CELL[1] <= STACK.deep and max(STACK.z)+e <= STACK.top and all(math.dist((STACK.x, a), (STACK.x, b)) > e+(e if j < 2 else AR_D/2)+.03 for a, b, j in ((STACK.z[0], STACK.z[1], 1), (STACK.z[1], STACK.z[2], 2)))
KNOWN = ('DM-15 common drain',)                                    # set P moves it to x 6.6, COORDINATION.md; the check says if it is still there
def check(D):
    s, v, l = sodium(), vent(), loops(); h, e, m, w = hits(), ext_hits(), model_hits(), self_hits(); old = [q for q in h if q[4] in KNOWN]; h = [q for q in h if q[4] not in KNOWN]; pl = {x.room: XT.place(D, x) for x in D.h2 if x.use == 'fuel cell'}; a, b = (pl[r].body.centroid for r in FU.FC_ROOMS); hx = lambda z: float(np.interp(z, (63., 84.05), (30.0, 22.95))); cl = []
    for c in CELLS:
        for i in (0, 1):
            P = way(c, i)
            for p, q in zip(P, P[1:]):
                if min(p[2], q[2]) > 63.4: cl += [min((abs(x)-hx(z))*.95 if z < 84.05 else 9., z-84.05 if abs(x) < 22.95 else 9., z-63.05 if abs(x) > 30 else 9.)-JACKET/2 for k in np.linspace(0, 1, 9) for x, z in [((1-k)*p[0]+k*q[0], (1-k)*p[2]+k*q[2])] if abs(x) > X_HS+1.2]
    return [('Sodium, argon and oil pipes and hydrogen vents clear the runs of all sets, frames and beams', not h, f'{len(pipes())} pieces {h[:5] or ""}'+(f'; still in the riser gap: {old[0][4]} of set P' if old else '')), ('Pipes and units of round 4 clear the ship model: halls, stairs, big turbines', not m, f'{len(solids())} units {m[:5] or ""}'), ('Pipes of round 4 clear each other', not w, str(w[:4] or 'at least 30 mm')), ('Sodium pipes outside: clear of the hull', min(cl) >= .05, f'jacket to plate {min(cl):.2f} m, height of the 3D CAD set'),
            ('Sodium: 452 to 672 K carries the heat of a set', abs(s.q*s.rho*s.cp*(s.T[0]-s.T[1])/1000/s.kw-1) < .01, f'{s.q:.1f} L/s, {s.p[0]}, {s.v:.2f} m/s, at most {max(s.loss.values()):.2f} bar in the pipes'), ('A catch tank holds the hot and the cold pipe between the valves of a loop', CATCH_S[0]*CATCH_S[1]*CATCH_S[2]*.95 >= max(s.vol.values())+5*s.q/1000, f'{CATCH_S[0]*CATCH_S[1]*CATCH_S[2]:.1f} m3 for {max(s.vol.values()):.1f} m3 and 5 s of flow; the whole loop has {min(s.tot.values()):.0f} to {s.vmax:.0f} m3'),
            ('Pipes in front of cells A1, B1, B2 stay within 1.5 m of the wall and under z -25.5, over the doors', stack_ok(), f'{STACK.x+JACKET/2-CELL[1]:.2f} m, top {STACK.z[0]+JACKET/2:.2f}, lowest {min(Z_OP-JACKET/2, Z_AR-.26):.2f}'), ('Wall between the loops: fits, and stands the jet of a broken pipe', min(wall().gap) > .05 and max(wall().plate, wall().rib) <= WALL.limit, f'{wall().jet:.0f} kN, plate {wall().plate:.0f}, flats {wall().rib:.0f} of {WALL.limit:.0f} MPa; {min(wall().gap):.2f} m to the nearer jacket'), ('Sodium pipes in the hall take their own growth', max(q[2] for c in CELLS for i in (0, 1) for q in flex(c, i)) < 200, f'at most {max(q[1] for c in CELLS for i in (0, 1) for q in flex(c, i)):.0f} mm and {max(q[2] for c in CELLS for i in (0, 1) for q in flex(c, i)):.0f} MPa, allowed about 200'), ('Oil loops: at most 1.5 m/s', all(q.v <= 1.5 for q in l.values()), ', '.join(f'{q.pipe} {q.v:.2f} m/s' for q in l.values())),
            ('Extract units of the fuel cell rooms clear modules and vents', not e, str(e[:5] or '')), ('Extract units of the two fuel cell rooms are mirror images', math.dist((-a.x, a.y), (b.x, b.y)) < .02, f'{a.x:.2f}, {a.y:.2f} and {b.x:.2f}, {b.y:.2f}'), ('Hydrogen vent: full flow of a unit under a tenth of the speed of sound', v.v <= MACH*v.c, f'{v.full:.0f} kg/h, {v.p}, {v.v:.0f} m/s, {v.dp/1000:.1f} kPa')]
def open_points():
    s, v = sodium(), vent(); return [('One event can take two sets or all four', 'All four sodium ways pass the reactor hall, two loops share each double wall and riser. A steel plate parts them, no more. Fuel cells on deck 24 and batteries carry life safety alone', 'Owner: accepted by the lead'),
        ('Sodium that burns in the open hall', 'It cannot be put out. Double pipe, all welded, nitrogen alarm, gutters and valves that shut in 5 s make it unlikely. The hall is cleared at the first alarm', 'Fire protection, reactor designer'),
        ('Heat of a loop that stands still', f'Sodium melts at {s.melt:.0f} degC. {HOLD:.0f} degC takes {max(s.hold.values()):.0f} kW a loop, heaters NAH of {min(s.trace.values())} to {max(s.trace.values())} kW are on the list. Warming a cold loop for the first start takes days with them', 'Reactor designer'),
        ('Pumps of the sodium loops', f'The cooler of the set loses {s.cooler:.0f} kPa, so the pump needs {s.head/100:.1f} bar and {s.pkw:.0f} kW, not 3 bar and 26 kW: {3*s.pkw:.0f} kW for three. Radiator and valves {s.own:.0f} kPa by count, {s.other:.0f} taken', 'Electrical; maker of the radiator'),
        ('Lifting frame over the cells A1, B1 and B2', f'Its outer rail stands 6.0 m in front of the cell. Solved: all pipes of set M run along the wall of the cell and leave at its end, M-253. The argon pipe of set F and the 13.8 kV cable of set E have to follow into the places kept free', 'Fire protection, electrical'),
        ('Sodium pipes: growth in the double wall and the riser', f'The hot pipe grows by {max(q[1] for c in CELLS for q in flex(c, 0)):.0f} mm in the double wall and {s.grow:.0f} mm in the riser. The jacket leaves about 150 mm at a corner. Fixed points and bellows about every 20 m, {10*math.ceil(s.p_cell*1e5*math.pi/4*.235**2/1e4):.0f} kN on a fixed point. Maker and set S have to agree the places; no pipe program was run', 'Maker, structure'),
        ('Sodium pipes: a valve on the roof that does not shut', f'Pipe between the valves {max(s.vol.values()):.0f} m3, catch tank {CATCH_S[0]*CATCH_S[1]*CATCH_S[2]*.95:.0f} m3. If NAV-3 or NAV-4 stays open, up to {s.v_rad:.0f} m3 of the radiator run after it. We recommend a second valve in line, NAV-5 and NAV-6, eight more for the four loops', 'Owner, controls'),
        ('Pressure of the sodium loops', f'With the radiator {RG.top-RG.cell:.0f} m above the cells and the pump on the roof the cold flange of a cell sees {s.p_cell:.0f} bar, the hot one {s.p_out:.0f}. Made for {P_DES[0]:.0f} bar in the cell and the lower riser, {P_DES[1]:.0f} from the roof up. The gas in the cooler has 19 to 20 bar: sodium can leak into the gas and gas into the sodium. Relief and discs: M-257', '3D CAD set'),
        ('Draining a sodium loop', 'All pipes fall back to the cell, 3 mm a metre. The lowest point is the flange of the cell. A drain pipe DN50 from there to the catch tank is not drawn', 'Reactor designer, maker'),
        ('Double wall and shoulder', 'Openings for 8 sodium, 4 argon and 16 oil pipes, two steel shafts, four catch tanks of 18 t with sodium, a steel wall between the loops on each side, M-253, in the foot of the wall: schedules/mech_hull_sleeves.csv and mech_hall_sleeves.csv, M-245', 'Structure'),
        ('Hydrogen that the fuel cells let out', f'{100*PURGE:.0f} % of the use is assumed, {v.use:.1f} kg/h a unit. It is moist: the end of the pipe must stay warm, a branch of the cell water does this', 'Maker of the fuel cells')]
HOTC, COLC, H2C, ARC, OILC, COC = '#c2410c', '#8a5a00', '#7a5a96', '#0e7490', '#7a6a1f', '#2563a8'
COLR = {'sodium hot': HOTC, 'sodium cold': COLC, 'argon outlet': ARC, 'oil flow': OILC, 'oil return': OILC, 'cold oil flow': COC, 'cold oil return': COC, 'hydrogen vent': H2C}
CARDS = lambda: [('Reactor hall', box(-34, -384, 34, -304))]
def hall_plan(s, x, y, w, h, sc, z=-27., x0=-392., y0=None, tags=True):
    """the reactor hall and the inner part of both heat exchanger halls, floor -32, from the ship model and the 3D CAD places"""
    a = s.view(x, y, w, h, x0, y0 if y0 is not None else -h*sc/2000, sc, z=-32.); H_ = BG.H; draw(a, T2(box(-34, -384, 34, -304)), '#fbfbf7', INK, .5, 1)
    for k in (1, -1):
        for yy in (BG.HX['aft'], BG.HX['fore']): draw(a, T2(box(*sorted((k*37., k*83.))[:1], yy[0], sorted((k*37., k*83.))[1], yy[1])), '#f3f5f7', INK, .4, 1)
        draw(a, T2(box(min(k*34, k*37), -384, max(k*34, k*37), -304)), '#e3e7ea', INK, .3, 1.5)
        for q in (-324., -364.): draw(a, T2(box(min(k*17.8, k*24.2), q-11.2, max(k*17.8, k*24.2), q+11.2)), '#d8dde2', SOFT_, .3, 2); tags and label(a, *t2((k*21, q)), 'big turbine', 1.9, SOFT_)
        draw(a, T2(box(min(k*27.5, k*29.7), -377, max(k*27.5, k*29.7), -351)), 'none', SOFT_, .3, 2); tags and label(a, *t2((k*28.6, -371)), 'stair', 1.8, SOFT_)
    draw(a, T2(Point(CORE).buffer(13.6)), '#eef1f4', INK, .4, 2); tags and label(a, *t2(CORE), 'reactor', 2.4)
    for c in CELLS: draw(a, T2(quad(c, *CELL)), '#fff3d6', INK, .5, 3); g = quad(c, *CELL).centroid; tags and label(a, *t2((g.x, g.y)), f'SSTG-{c}', 2.1)
    return a
SOFT_ = '#8a959f'
def lines_sheet(no, pdf):
    s_ = sodium(); s = Sheet(no, 'Sodium pipes of the generators', 'As shown', 'From the four cells in the reactor hall to the radiator; argon outlets', where=[(-32., box(-37, -388, 37, -304))]); X = lambda p: t2(p[:2]); O = [q for q in pipes() if q[0][:3] in ('NAL', 'ARO')]
    s.t(24, 558, '1  Reactor hall over floor -32, 1:300', 10, w='bold'); a = hall_plan(s, 24, 262, 316, 290, 300, x0=-392., y0=-43.5)
    for t, nm, P, d in O: P_ = [p for p in P if p[2] < -20]; draw(a, T2(LineString([p[:2] for p in P_]).buffer(d/2, join_style=2)), 'w', COLR[nm], .4, 6)
    for k in (1, -1): draw(a, T2(box(min(k*SHAFT[0], k*SHAFT[1]), SHAFT[2], max(k*SHAFT[0], k*SHAFT[1]), SHAFT[3])), 'none', FIRE, .7, 8)
    for t, g, z0, z1 in solids(): t[:3] == 'NCT' and draw(a, T2(g), 'none', NACC, .5, 7, ls=(0, (3, 1.5)))
    leader(a, X((35, -386)), X((41.2, -381)), 'riser, steel shaft', 2., FIRE, 'left'); leader(a, X((35.5, CATCH['A1'])), X((41.2, -369)), 'catch tank in the foot of the wall', 2., NACC, 'left'); leader(a, X((8., -309.6)), X((12.5, -316)), 'A2: before the\nbig turbine', 2., HOTC, 'left'); leader(a, X((25.45, -341.)), X((26.6, -329)), 'A1', 2., HOTC); leader(a, X((-25.45, -347.)), X((-26.6, -357)), 'B1', 2., HOTC); leader(a, X((-14., -378.4)), X((-13.5, -371.5)), 'B2', 2., HOTC); leader(a, X((36, -331)), X((41.2, -329)), 'aft in the double wall', 2., INK, 'left'); s.bar(24, 252, 300); s.bow(112, 253)
    # section of the riser
    s.t(356, 558, '2  Section at y -386, looking forward, starboard, 1:500', 10, w='bold'); a = s.view(356, 262, 104, 290, -2., -47., 500, kind='section'); sk = [(0, 84.05), (22.95, 84.05), (30., 63.05), (49.5, 63.05), (52, 61.3)]; draw(a, Polygon([(-2, -47), (52, -47), *sk[::-1], (-2, 84.05)]), '#f7f8f9', 'none', 0, 1); line(a, sk, FIRE, .9, 5)
    for x0, z0, x1, z1, m, q in ((-2, -32, 34, 32, 'reactor hall,\nin front', (15, 4)), (37, -24, 52, 24, 'heat\nexchanger\nhall', (45, 4)), (-2, 36, 52, 56, 'shield tank, in front', (16, 46)), (-2, -47, 52, -36, 'cistern, dry', (14, -42))): draw(a, box(x0, z0, x1, z1), '#eef1f4' if 'tank' not in m else '#dcecf3', SOFT_, .3, 2); label(a, *q, m, 2., SOFT_)
    draw(a, box(-2, 83.9, 3.5, 93.3), '#dfe4e8', INK, .4, 4); draw(a, box(-.2, 94, .2, 99), INK, INK, .3, 4); label(a, 9.5, 91.5, 'pump housing', 2.)
    draw(a, box(SHAFT[0], -28, SHAFT[1], Z_SH), 'w', FIRE, .5, 3)
    for c in ('A1', 'A2'):
        P = [(abs(p[0]), p[2]) for p in way(c, 0) if p[1] < -384.2]; draw(a, LineString(P).buffer(JACKET/2, join_style=2), '#fde3d0', HOTC, .3, 6)
    P = way('A1', 2)[-2:]; leader(a, (24.6, 80.), (30.5, 82), f'{s_.p[0]} in a jacket\nof {JACKET*1000:.0f} mm, covered, M-259', 2., HOTC, 'left'); leader(a, (35.5, 64.), (39, 71), 'through the shoulder\nwith bellows; argon\nends here', 2., ARC, 'left'); leader(a, (34.3, 20), (20.5, 26), 'steel shaft', 2., FIRE, 'right'); leader(a, (0, 95), (8, 96.6), 'radiator, M-248', 2., INK, 'left'); s.bar(356, 252, 500)
    # details 1:50
    b = s.view(476, 440, 94, 112, 33.6, -29.2, 50, kind='section'); s.t(476, 558, '3  In the double wall, looking forward, 1:50', 9.4, w='bold'); s_two(b, 'z')
    b = s.view(588, 440, 90, 112, -388.4, -37.5, 50, z=0.); s.t(588, 558, '4  Riser from above, 1:50', 9.4, w='bold'); s_two(b, 'xy'); s.bar(476, 430, 50)
    rows = [(f'NAL-{c}', f'{s_.L[c]:.0f}', f'{s_.vol[c]:.1f} / {s_.tot[c]:.0f}', f'{s_.loss[c]:.2f}', f'{s_.hold[c]:.0f}', f'{s_.trace[c]}', f'NCT-{c}') for c in ('A1', 'A2', 'B1', 'B2')]; y1 = s.table(476, 416, [('Loop', 26, 'l'), ('One way, m', 28, 'r'), ('Pipes / whole loop, m3', 44, 'r'), ('Pipes, bar', 26, 'r'), ('At 120 degC, kW', 32, 'r'), ('Heaters, kW', 26, 'r'), ('Catch tank', 26, 'l')], rows, size=7.4, head='5  Loops')
    y2 = s.table(476, y1-16, [('One set at full power', 126, 'l'), ('', 76, 'r')], [('Electric power, efficiency', f'{fmt(KW_SET)} kW, {100*EFF_SET:.0f} %'), ('Heat to the sodium; three sets', f'{s_.kw/1000:.2f} MW; {s_.kw_all/1000:.1f} MW'), ('Sodium, hot / cold', f'{s_.T[0]:.0f} / {s_.T[1]:.0f} K, {s_.g.hot:.0f} / {s_.g.cold:.0f} degC'), ('Flow, pipe', f'{s_.q:.1f} L/s, {s_.p[0]}, {s_.v:.2f} m/s'), ('Pump SNP, set E: head, input', f'{s_.head/100:.1f} bar, {s_.pkw:.0f} kW'), ('  of it cooler / pipes / radiator, valves', f'{s_.cooler/100:.1f} / {max(s_.loss.values()):.1f} / {s_.other/100:.1f} bar, 10 % reserve'), ('Pressure at the cell, pump runs / loop rests', f'{s_.p_cell:.0f} / {s_.p_cell-s_.head/100:.0f} bar'), ('Loss of heat, hot / cold pipe', f'{s_.w_hot:.0f} / {s_.w_cold:.0f} W/m'), ('Growth of the hot riser', f'{s_.grow:.0f} mm, loops and bellows'), ('Catch tank NCT', f'{CATCH_S[0]*CATCH_S[1]*CATCH_S[2]:.0f} m3, holds hot and cold pipe'), ('Argon cushion on the roof', f'{s_.cushion:.1f} m3 a loop, growth {s_.grow_hot:.1f}')], size=7.4, head='6  Sizes')
    wrap_text(s, 24, 236, ['#Way', 'Each set has its own hot and cold pipe. They leave the cell in the wall away from the reactor. At A1, B1 and B2 they run along the outside of the cell to its end, so the floor in front stays free for the lifting frame, M-253. Then they go over the hall to the side wall and pass over no door of a refuge. They go aft inside the double wall and up in the gap at y -386 between the shield tank and the engine plants. They leave the hull through the flat shoulder at z 63, go up outside in a covered channel, M-259, and enter the pump housing on the roof. A1 and A2 starboard, B1 and B2 port.', '#Round the big turbines', 'The pipes of A2 and B2 do not pass over the big turbines: these must come out upwards. They go round their end, so loop A2 is the longest. The ship model still shows them over the turbines.', '#A steel plate between the loops', 'In the double wall and in the riser a plate parts the two loops of a side. A second plate and a leak sensor stand on the side of the shield tank: no water can reach the shaft, no sodium the tank. Loads and size of the wall: M-253.'], 210, 9., low=20)
    wrap_text(s, 246, 236, ['#Valves', 'NAV-1 hot and NAV-2 cold in the cell, NAV-3 hot and NAV-4 cold in the pump housing. All four shut in 5 s, by spring, without power. What can run out after that is the pipe between them: the catch tank takes all of it. If a roof valve stays open, up to '+f'{s_.v_rad:.0f} m3 run after it and the tank is too small: a second valve in line on the roof is proposed.', '#Jacket', 'Outside the cells every joint is welded. The jacket holds insulation and nitrogen at 1.5 bar abs. If its pressure falls, the pump stops and the four valves shut: IL-NA of set E.', '#Gutters', f'A steel gutter hangs under every pipe over the hall and falls to the double wall. The wall and the shaft lead to the covered tanks NCT in the foot of the wall, z {Z_CATCH:.1f}.', '#Cold loop', f'A loop that stands is kept at {HOLD:.0f} degC by the heaters NAH in its jacket.', '#Growth', f'The hot pipe grows {EXP*(s_.T[0]-293)*1000:.1f} mm a metre. In the hall the corners take it. In the double wall and the riser it needs fixed points and bellows about every 20 m, or it touches the jacket.'], 218, 9., low=20)
    wrap_text(s, 476, y2-14, ['#Nitrogen', f'About 0.24 m3 for each metre of pipe. A leak into the hall is small beside its 348,000 m3. In the shaft it is not: nobody enters it without a gas test.', '#Pumps', 'One a loop, no standby, in the cold pipe in the pump housing. A pump that fails stops its set, the fourth set starts.'], 202, 9., low=20)
    s.key([('line', HOTC, '-', 'Sodium, hot', .7), ('line', COLC, '-', 'Sodium, cold', .7), ('line', ARC, '-', 'Argon outlet, M-247', .7), ('line', FIRE, '-', 'Hull; steel shaft', .8), ('line', NACC, '--', 'Catch tank', .5), ('#fff3d6', INK, None, 'Cell of a set')], 566)
    s.notes(['#Status', 'Way and sizes. Tested against the runs of all sets, hull frames, beams and the ship model.', '#Places', 'Cells, openings and flanges: 3D CAD set, generator_cell_place.csv.', '#Assumed', f'Insulation {K_INS} W/mK. Radiator and valves: {s_.own:.0f} kPa counted, {s_.other:.0f} taken.', '#Set E', 'Pumps SNP and interlocks IL-NA-1 to 4.', '#Set F', 'Alarm panels GR-A1, -A2, -B1, -B2. No sprinklers or hose stations within 15 m of cells and pipes.', '#Set S', 'Openings in the double wall and shoulder, shafts: mech_hull_sleeves.csv, mech_hall_sleeves.csv.', '#Set P', 'Trays under FW-15 and SW-06 over A2 and B2; DM-15 leaves the starboard gap.', '#See', 'M-246 cooling of a cell. M-247 burst and argon. M-248 radiator. M-253 pipes at the cells, wall.'], 470); s.save(pdf)
NACC = '#9a3412'
def s_two(b, k):
    """the pipes of the starboard side cut across: 'z' in the double wall, 'xy' in the riser"""
    s_ = sodium(); r = s_.p[2]/2000; D_ = BG.H.DWALL
    if k == 'z':
        for x in D_['x']: draw(b, box(x-.05, -29.2, x+.05, -23.4), '#8d979f', INK, .3, 3)
        for z in (-28., -24.): draw(b, box(34, z-.02, 37, z+.02), '#8d979f', INK, .3, 3)
        [draw(b, box(x0, -28, x1, -24), 'none', SOFT_, .25, 2, ls=(0, (4, 2))) for x0, x1 in ((34.05, 34.34), (36.66, 36.95))]; draw(b, box(35.49, -27.98, 35.51, -24.02), FIRE, FIRE, .3, 4); [draw(b, box(x0, z-.05, x1, z+.05), '#f3d6d2', FIRE, .3, 3.5) for z in WALL.strut_z for x0, x1 in ((34.34, 35.49), (35.51, 36.66))]; [line(b, [(x0, -27.25), (x0+.05, -27.4), (x1-.05, -27.4), (x1, -27.25)], NACC, .8, 4) for x0, x1 in ((34.4, 35.44), (35.56, 36.6))]; F_ = lambda c, i: (X_UP[c], Z_HALL[i]); label(b, 34.9, -27.6, 'gutter A1', 1.8, NACC); label(b, 36.1, -27.6, 'gutter A2', 1.8, NACC); leader(b, (35.5, -27.85), (35.9, -29.0), 'wall between the loops, 20 mm', 1.9, FIRE, 'left'); label(b, 34.9, -28.35, 'refuges below', 1.8, SOFT_); label(b, 35.5, -23.7, 'reactor hall left, heat exchanger hall right', 1.8, SOFT_)
    else:
        x0, x1, y0, y1 = SHAFT; draw(b, T2(box(x0, y0, x1, y1)), 'w', FIRE, .8, 3); draw(b, T2(box(x0-.1, y1+.12, x1+.1, y1+.16)), FIRE, FIRE, .4, 3); draw(b, T2(box(35.49, y0, 35.51, y1)), FIRE, FIRE, .3, 4); [draw(b, T2(box(x_, y-.05, x2_, y+.05)), '#f3d6d2', FIRE, .3, 3.5) for y in WALL.strut_y for x_, x2_ in ((x0, 35.49), (35.51, x1))]; [line(b, [t2((33.6, q)), t2((37.5, q))], INK, .8, 3) for q in (-388., -384.)]; F_ = lambda c, i: t2((X_UP[c], Y_UP[i])); label(b, *t2((33.95, -385.9)), 'shaft, plate between the loops', 1.9, FIRE); label(b, *t2((37.1, -386.)), 'second plate and leak sensor on the tank side', 1.8, FIRE)
    for c in ('A1', 'A2'):
        for i, (col, d) in enumerate(((HOTC, JACKET), (COLC, JACKET), (ARC, AR_D))):
            p = F_(c, i); draw(b, Point(p).buffer(d/2), '#fdf3ec' if i < 2 else '#e6f4f7', col, .5, 6); draw(b, Point(p).buffer(r if i < 2 else .203), 'w', col, .5, 7); label(b, *p, f'{c}\n{("hot", "cold", "argon")[i]}', 1.7, col, box_=False)
def vent_sheet(no, pdf):
    D = MP.design(); v = vent(); s = Sheet(no, 'Hydrogen vents of the fuel cells', 'As shown', 'Deck 24, from the modules to space', where=[(D.byid[r].deck.z, D.byid[r].fp) for r in FU.FC_ROOMS]); X = lambda x, y: t2((x, y)); O = pipes()
    # 3 fuel cell room
    rm = FU.FC_ROOMS[0]; r = D.byid[rm]; P = spot(rm); s.t(24, 558, f'1  Fuel cell room {rm}, deck 24, 1:125. {FU.FC_ROOMS[1]} is its mirror but for the pitch of the modules', 10, w='bold'); z = r.deck.z; B = T2(r.fp).bounds; a = s.view(24, 410, 236, 140, B[0]-2.2, B[1]-2.6, 125, z=z); draw(a, T2(r.fp), '#fffdf4', INK, .5, 2); hb = G.hull(z+Z_V-1.7).boundary.intersection(r.fp.buffer(3.)); [line(a, [X(*c) for c in q.coords], FIRE, 1., 3) for q in getattr(hb, 'geoms', [hb]) if q.geom_type == 'LineString']; ang = np.array(P(1, 0)[:2])-P(0, 0)[:2]
    for u, w in PORT[rm]:
        dx, dy = (1.21, .74) if u < 11.1 else (.74, 1.21); q = MultiPoint([P(u+i*dx/2-(.45 if u < 11.1 else 0), w+(.30 if w > 5 else -.31 if u < 11.1 else .45)+j*dy/2)[:2] for i in (-1, 1) for j in (-1, 1)]).convex_hull; draw(a, T2(q.intersection(r.fp.buffer(-.05))), '#e4e9ee', INK, .25, 3)
    x_ = next(q for q in D.h2 if q.room == rm); g_ = XT.place(D, x_); draw(a, T2(g_.body), '#e8d5f0', '#7b1fa2', .5, 5); [draw(a, T2(LineString([p[:2] for p in L]).buffer(w/2, cap_style=3)), '#f3e8f7', '#7b1fa2', .25, 4) for L, w in [(g_.up, g_.w0)]+[(m, g_.wa) for m in g_.arm]]
    for t, nm, L, d in O:
        if t == 'HYV-24-1' and d > .05: line(a, [X(*p[:2]) for p in L], H2C, .8, 8)
        elif t == 'HYV-24-1' and abs(L[0][2]-L[1][2]) > .1: draw(a, T2(Point(L[0][:2]).buffer(.07)), 'w', H2C, .4, 8.5)
    draw(a, T2(LineString([P(U_OUT, V_END-.35)[:2], P(U_OUT, V_END+.05)[:2]]).buffer(.17, cap_style=2)), H2C, H2C, .3, 9); L_ = lambda u, w: X(*P(u, w)[:2]); leader(a, L_(U_OUT, V_END), L_(1.6, 8.6), f'flame arrester, sleeve 150 mm', 2., H2C); leader(a, L_(g_.uo*0-2.2, .8), L_(-4.6, -1.5), f'{XT.unit(x_)}, moved to\nthis side of the door', 2., '#7b1fa2'); leader(a, L_(8.2, V_I), L_(8.8, -1.6), f'vent {v.p}, {Z_V:.2f} m\nover the floor', 2., H2C); leader(a, L_(-7.6, 3.41), L_(-7., 1.9), 'extract duct', 2., '#7b1fa2'); s.bar(24, 400, 125)
    # 4 diagram
    s.t(290, 558, '2  Hydrogen vent of one unit', 10, w='bold'); d = Dia(s); y = 504; d.line([(520, 444), (520, 546)], FIRE, .8, '-.'); d.text(516, 542, 'room', 6.6, FIRE, ha='right'); d.text(524, 542, 'space', 6.6, FIRE, ha='left')
    for i, m in enumerate(('module 1', 'module 2', 'module 24')): xx = 300+i*52; d.box(xx, 446, 40, 26, m, INK, '#fffdf4', .5, 6.6); d.line([(xx+20, 472), (xx+20, y)], H2C, .6, arrow=.85); d.valve(xx+20, 485, H2C, r=2.4, v=True, act='M'); i == 2 and d.text(xx-6, 459, '...', 9)
    d.line([(320, y), (572, y)], H2C, 1., arrow=.55); d.valve(488, y, H2C, r=3.); d.text(488, y+10, f'spring valve, holds\n{P_BACK/1000:.0f} kPa abs.', 6.4, H2C, va='bottom'); d.box(546, y-7, 22, 14, '', H2C, '#e9e2f1', .6); d.text(557, y+11, 'flame arrester', 6.4, H2C, va='bottom'); d.line([(457, y), (457, 468)], H2C, .5, arrow=.6); d.box(445, 448, 24, 20, 'drain\ntrap', INK, 'w', .4, 6.2); d.line([(490, 454), (557, 454), (557, y-7)], HHW, .5, arrow=.5); d.text(531, 448, 'cell water, 15x1', 6.2, HHW, va='top'); d.text(376, y+4, f'{v.p}, stainless steel, welded, falls to the trap', 6.6, H2C, va='bottom')
    y1 = s.table(24, 372, [('Hydrogen, one unit', 128, 'l'), ('', 50, 'r')], [('Rating', f'{v.kw:,.0f} kW'), ('Hydrogen at full power', f'{v.full:.0f} kg/h'), (f'Let out in use, {100*PURGE:.0f} %', f'{v.use:.1f} kg/h'), ('Design: a reducing valve sticks open', f'{v.full:.0f} kg/h'), ('Pipe', v.p), ('Speed then', f'{v.v:.0f} m/s'), ('A tenth of the speed of sound', f'{MACH*v.c:.0f} m/s'), ('Loss', f'{v.dp/1000:.1f} kPa')], size=8., head='3  Vent')
    R_ = [r for r in sleeves() if r[0][:3] == 'HYV']; s.table(290, 372, [('Sleeve', 44, 'l'), ('Deck', 20, 'c'), ('Room', 30, 'l'), ('x', 30, 'r'), ('y', 32, 'r'), ('Height z', 32, 'r'), ('mm', 20, 'r'), ('What passes', 130, 'l')], R_, size=8., head='4  Sleeves in the hull')
    wrap_text(s, 24, y1-16, ['#What it is for', 'The cells let out a little hydrogen with the water they make. Each module has its own valve. All vents of a room join and leave the ship through one sleeve.', '#Spring valve', 'It keeps space from sucking the cells dry. It also opens when a reducing valve fails: the pipe is sized for the whole flow of the unit.', '#Outside', 'There is no air outside, so nothing can burn. The arrester is for a dock with air around the ship.', '#Water', 'The gas is moist. The pipe falls to a trap and its end is kept warm by a branch of the cell water, 15x1.'], 330, 9.6, low=24)
    s.key([('line', H2C, '-', 'Hydrogen vent', .8), ('line', FIRE, '-', 'Hull', 1.), ('#e8d5f0', '#7b1fa2', None, 'Extract unit and duct, M-503')], 566); s.notes(['#Moved', 'Was on M-245 until round 4.', '#Places', 'Vents of the modules: solid model of the machinery.', '#See', 'M-228 heat of the fuel cells. M-503 extract units.', '#Open', 'How much hydrogen the cells let out: maker.'], 510); s.save(pdf)
def write_sleeves(): h = ['sleeve', 'deck', 'room', 'x', 'y', 'z', 'mm', 'what']; o = sleeves(); write_csv('mech_hull_sleeves', h, [q for q in o if q[1] != 'hall']); write_csv('mech_hall_sleeves', h, [q for q in o if q[1] == 'hall'])      # hull plate; walls of the reactor hall
if __name__ == '__main__':
    import sheet as K, sys; K.load(); D = MP.design()
    if len(sys.argv) > 1:
        from matplotlib.backends.backend_pdf import PdfPages
        with PdfPages(sys.argv[1]) as p: lines_sheet('M-245', p); vent_sheet('M-250', p)
    else: [print('ok ' if q[1] else 'NO ', q[0], '|', q[2]) for q in check(D)]
