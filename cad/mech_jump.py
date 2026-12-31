"""Halls V14 to V16: jump drive hall and the two energy halls. Cooling of the superconductors, helium, vacuum of the wheel bays, heat of charging and of the ready state, air, places and pipes. The drawings are in mech_jumps.
Sizes from source/halls.py. Every place and pipe is tested against the ship model on both sides.   run: python mech_jump.py  prints the numbers and the tests"""
import math, functools, csv, os, numpy as np, basis as B, mech_model as MM, mech_cryo as CY, mech_big as BG, mech_prop as PP
from mech_model import N
H = CY.H; J, E, NA = H.JUMP, H.ENERGY, H.NAC
# ---------------------------------------------------------------- given by the round 3 basis, assumed until the owner says otherwise
MASS, WHEELS, WHEEL_T, WHEEL_GJ, T_OUT = 9600., 8, 300., 145., 60.        # t of ring and hoops; wheels a side; t and GJ of a wheel; s to empty them
P_OUT = 55.      # kW for the cold of the outer coil, over the 300
P_CHG, T_CHG, Q_CHG, P_JMP, P_ENS, AIR_J, AIR_E, SCREEN = 950., 40., 48., 300., 150., 60., 30., 24.      # MW, min and MW of heat while charging; kW when ready: jump hall, one energy hall; of that to the air; kW of the round screens in one energy hall (set E, owner), into the air as well
V_LEAD, I_LEAD = 100., 190.                                              # kV, kA
# ---------------------------------------------------------------- assumed here, printed on the sheets
COLD_PART, HE_PART, P_HE, P_TANK, T_COIL = .40, .003, 2.0, 2.0, 20.      # part of the mass that is at 20 K; part of the coils that is helium channels; MPa in the coils and in the warm tanks; K
RHO_20, H_293 = 46., 78.                                                 # kg/m3 of helium at 20 K and 2 MPa; kJ/kg to cool steel and copper from 293 to 20 K
MLI, LEAD_W, TERM_W = (.05, 1.2), (1.0, 3.0), 660.                       # W/m2 of foil insulation at 20 K and at 80 K; W/m of a lead at 20 K and 80 K; W at 80 K of one warm end of a conductor, built for 60 s
LEAD_HE = .005                                                           # m2 of helium in the cross-section of a lead
R_HE = 2077.; SPARE = 1.05
DT_RE, V_RE = 30., 3.                                                    # K the condenser water of the reactor turbines warms on its way to the shield tank, m/s in its four pipes: assumed
T_SH, SH_MAX = PP.T_TANK, 24.                                            # degC of the shield water, and the most it may reach
DT_W, DT_S, APP = 26., 16., 4.                                          # K of the cooling water and of the shield water while charging, K between them at the cold end
HOLD_LEAK = 1e-5; WAY_OUT, P_BAY = .40, 2e-3                            # Pa m3/s for each m2 in the bay (carbon ring, not baked); m of the opening to space; Pa wanted
DISCH = .025                                                            # part lost in machines and converters while the wheels empty
DN = {'DN350': (339.6, 355.6), 'DN400': (390.4, 406.4), 'DN450': (437., 457.), 'DN500': (486., 508.)}
SM = dict(kw=500., soot=PP.SOOT, ext=PP.EXT, dh=PP.DH)
VISIT = 10
def pipe_of(q):
    s = MM.size_pipe(q)
    if s[1] <= B.PIPE_V[1]: return N(n=s[0], v=s[1], r=s[2], od=MM.PIPE_OD[s[0]])
    for n, (d, od) in DN.items():
        v, r = MM.pipe_dp(q, d)
        if v <= B.PIPE_V[1]: return N(n=n, v=v, r=r, od=od/1000)
    raise ValueError(q)
# the lead of the starboard side as source/leads.py and the build files have it: round, 0.60 m; and the square ducts of the bars between switch room and machine
EX = E['x']+E['switch'][0]; SX, SY = J['switch']
VENT_X, Z_DISCS = -31.5, 44.      # between two webs of the double roof, which stand every 3.0 m across; source/halls.py still has -33
LEAD = [[(EX-1, E['y0']+2.9, -33.05), (EX-1, E['y0']+2.9, -14.4), (149, E['y0']+2.9, -14.4), (149, E['y0']-.4, -14.4)], [(149, -153, -14.4), (149, -155, -14.4), (144.6, -161.5, -14.4), (144.6, -380, -14.4), (141.4, -380, -14.4)], [(141.4, -380, -14.4), (83, -377, -2), (77, -377, -2), (77, -304, -2)], [(77, -304, -2), (77, -302, -2), (SX, -302, 3.6), (SX, -262, 3.6)], [(SX, -262, 3.6), (SX, SY-8, 3.6), (SX, SY-8, -34.3), (SX, SY-1.95, -34.3)]]
BARS = [([(167.5, -100.6, -12.8), (167.5, -148.4, -12.8), (167.5, -148.4, -34.2), (EX+1.95, -148.4, -34.2)], .84), ([(SX, SY-1, -33.05), (SX, SY-1, -24.5), (7.9, SY-1, -24.5), (7.9, -228.2, -24.5)], 1.)]
def lead_len(): return sum(math.dist(a, b) for P in LEAD for a, b in zip(P, P[1:]))
@functools.lru_cache(None)
def size():
    from mech_plant import FAN_EFF, PUMP_EFF, motor
    D = N(); D.E1 = WHEELS*WHEEL_GJ; D.Etot = 2*D.E1/1000; D.P1 = D.E1/T_OUT; D.net = P_CHG-Q_CHG; D.t_chg = D.Etot*1e6/D.net/60; D.heat = Q_CHG*D.t_chg*60/1000; D.heat40 = Q_CHG*T_CHG*60/1000
    # superconductors
    R, r = J['R'], J['r']; a_ring = 4*math.pi**2*R*r; a_hoop = sum(2*2*math.pi*(q+.35)*2*(2+.9) for _, q in J['hoops']); c = D.cold = N(a=a_ring+a_hoop, ring=a_ring, hoop=a_hoop, L=2*lead_len(), m=MASS*COLD_PART)
    sup = 1.35*1.12*1.25*c.m*9.81e3/1e8/.30; c.q20 = [c.a*MLI[0], sup*20., c.L*LEAD_W[0]]; c.q80 = [c.a*MLI[1], sup*130., c.L*LEAD_W[1], 8*TERM_W]
    co = lambda tc, eta: eta*tc/(CY.T_REJ-tc); c.cop20, c.cop80 = co(19., .25), co(78., .30); c.kw20, c.kw80 = sum(c.q20)/1000/c.cop20*SPARE, sum(c.q80)/1000/c.cop80*SPARE; c.kw = c.kw20+c.kw80
    c.cool_GJ = c.m*1000*H_293/1e6
    vol = 2*math.pi**2*R*(r-.4)**2+a_hoop*.10; c.he_coil = vol*HE_PART*RHO_20; c.he_lead = c.L*LEAD_HE*RHO_20; c.he = c.he_coil+c.he_lead; c.v293 = lambda m: m*R_HE*293/101325; c.tank_v = 7*math.pi*1.55**2*5.6; c.tank = c.tank_v*P_TANK*1e6/(R_HE*293); c.sector = c.he_coil/12
    c.hoop_w = a_hoop*1.0; c.hoop_m = c.m*a_hoop/c.a; c.hoop_h = c.hoop_m*1e3*8.*5./c.hoop_w/3600
    # halls
    V = (2*J['hx'])*(J['y1']-J['y0'])*(J['z1']-J['z0']); tube = 2*J['tube'][0]*(J['tube'][2]-J['tube'][1])*(J['y1']-J['y0']); D.J = N(k='JMP', name='Jump drive hall', no='V14', vol=V-tube-2*math.pi**2*R*r*r-a_hoop*.3, area=2*J['hx']*(J['y1']-J['y0']), kw=P_JMP, air=AIR_J, hgt=J['z1']-J['z0'], he=c.he, n=1)
    a = (E['front']+E['half'])*(E['y1']-E['y0']); D.E = N(k='EN', name='Energy hall', no='V15, V16', vol=a*(E['z1']-E['z0'])+5.5*7*8, area=a, kw=P_ENS, air=AIR_E+SCREEN, hgt=E['z1']-E['z0'], he=c.he_lead/2, n=2)
    for h, qf, dut in ((D.J, 5., 2), (D.E, 2.5, 2)):
        h.duty, h.units = dut, dut+1; h.fan_q = qf; h.q = qf*dut; h.sp = 420.; h.fan_kw = qf*h.sp/FAN_EFF/1000; h.motor = motor(h.fan_kw); h.cool = h.air+h.fan_kw*dut; h.dt = h.cool/(1.2*1.006*h.q); h.ach = h.q*3600/h.vol; h.o2 = PP.O2_AIR*(1-c.v293(h.he)/h.vol)*100; h.layer = c.v293(h.he)/(h.area if h is D.J else h.area); h.dp_he = c.v293(h.he)/h.vol*101.3
        h.flap = c.v293(h.he)/60/(PP.CD*math.sqrt(2*500/1.2)); k = SM['kw']/1000/SM['dh']*SM['soot']*1000*SM['ext']*600/h.vol; h.see = 8/k; h.co2_h = h.vol*.019/(VISIT*.022); h.dp_t = 101.3*5/297
    # corridor between the gates
    y0, y1 = J['gates']; t = D.T = N(L=y1-y0, w=4.5, h=3.7); t.vol = t.L*t.w*t.h; t.co2_h = t.vol*(.02-.001)/.022; t.cp = PP.CD
    # vacuum of the wheel bays
    v = D.V = N(); v.vol = BAY_W*BAY_H*BAY_D-math.pi*E['R']**2*4.5; v.lin = 2*(BAY_W+BAY_H)*BAY_D+2*BAY_W*BAY_H; v.air = v.vol*1.2; rim = math.pi*(E['R']**2-2.6**2)*4.5*1600; k2 = (rim*(2.6**2+E['R']**2)/2+(WHEEL_T*1e3-rim)*2.2**2/2)/(WHEEL_T*1e3); v.w = math.sqrt(2*WHEEL_GJ*1e9/(WHEEL_T*1e3*k2)); v.rpm = v.w*30/math.pi; v.rim = v.w*E['R']
    v.bend = math.pi*WAY_OUT**2/4; v.S = 116.*v.bend*.55; v.area = 2*math.pi*(E['R']**2-2.6**2)*2+2*math.pi*(E['R']+2.6)*4.5+v.lin; v.leak = HOLD_LEAK*v.area; v.p = v.leak/v.S+1e-4
    drag = lambda p: p/math.sqrt(2*math.pi*287*300)*v.w**2*(math.pi*(E['R']**4-2.6**4)+2*math.pi*(E['R']**3+2.6**3)*4.5); v.drag = drag(v.p)/1000; v.drag1 = drag(1.)/1000
    v.pump = .28; v.n = 2; v.t1 = v.vol/(v.pump*v.n)*math.log(101325/100.)/60; v.kw = 11.; v.F = 101.3*BAY_W*BAY_H/1000
    # water
    w_ = D.W = N(); w_.side = Q_CHG/2*1000; w_.q = w_.side/(4.18*DT_W); w_.t1 = T_SH+APP; w_.t2 = w_.t1+DT_W; w_.qs = w_.side/(4.18*DT_S); w_.ts2 = T_SH+DT_S; w_.p, w_.ps = pipe_of(w_.q), pipe_of(w_.qs); w_.lm = ((w_.t2-w_.ts2)-APP)/math.log((w_.t2-w_.ts2)/APP); w_.A = w_.side*1000/3000/w_.lm
    w_.L = route_len('JCW'); w_.Ls = route_len('JSW'); w_.dp = 5*math.ceil((2*w_.L*1.25*w_.p.r/1000+60+100)/5); w_.dps = 5*math.ceil((2*w_.Ls*1.5*w_.ps.r/1000+60+20)/5); w_.kw = w_.q*w_.dp/1000/.78; w_.kws = w_.qs*w_.dps/1000/.78; w_.vol = 2*2*w_.L*math.pi/4*DN[w_.p.n][0]**2/1e6 if w_.p.n in DN else 0.
    w_.rj, w_.re = P_JMP/(4.18*10), P_ENS/(4.18*5); w_.pj = pipe_of(w_.rj); w_.kwr = [(w_.re+(w_.rj if s else 0))*150/1000/.60 for s in (1, 0)]; PJ = [p for t, nm, p, _ in pipes() if t == 'JCW J' and nm.endswith('flow')]; w_.Lj = sum(math.dist(a, b) for p in PJ for a, b in zip(p, p[1:])); w_.rq = w_.rj+(P_OUT+X_COOL)/(4.18*10)
    h_ = lambda q: 5*math.ceil((2*w_.Lj*1.25*w_.pj.r*(q/w_.rj)**1.85/1000+60+60)/5); w_.dpj, w_.dpq = h_(w_.rj+P_OUT/41.8), h_(w_.rq); w_.vq = w_.pj.v*w_.rq/w_.rj; w_.kwj = (w_.rj+P_OUT/41.8)*(w_.dpj-150)/1000/.60; w_.kwq = w_.rq*w_.dpq/1000/.60; w_.wheel = w_.q/WHEELS; w_.pw = pipe_of(w_.wheel); w_.pd = pipe_of(2*w_.wheel)
    # where the heat goes
    import mech_props; m = 167170e3; x = D.X = N(m=m, dT=D.heat*1e9/(m*4186), day=(P_JMP+2*P_ENS)*86400e3/(m*4186), room=SH_MAX-T_SH); x.jumps = x.room/x.dT; x.days = x.room/x.day; x.buffer = D.heat*1e6/2/(4.186*40)/1000; x.disch = 2*D.E1*DISCH; x.dT2 = x.disch*1e9/(m*4186); x.wheel = WHEEL_GJ*DISCH
    x.rad = lambda kw: D.heat*1e6/kw/3600
    # switch rooms at both ends of each lead: numbers of set E, elec_jump.py
    import elec_jump as EJ; q = EJ.size(); s = D.SW = N(vol=3.76*2.8*2.6, q=.2, dT=5.55); s.lead_MJ = .5*q.L_co*lead_len()*(I_LEAD*1e3)**2/1e6; s.uohm = (I_LEAD*1e3)**2*1e-6/1000; s.kw = s.q*1.2*1.006*s.dT; s.fan = s.q*150/FAN_EFF/1000; s.ach = s.q*3600/s.vol; s.he = c.v293(c.he_lead/2)/s.vol; s.low = s.vol*(1-PP.O2_LO/PP.O2_AIR)/c.v293(1.)
    s.steel = 1.8*1.2*1.15*7.85; s.box_GJ = s.steel*1e3*500*450/1e9; s.ring_GJ = 170.        # energy of the ring as it is run, two windings: COORDINATION.md, round 5
    b_ = D.B = N(kw=EJ.WHEELS*EJ.balance().bear, conv=EJ.CONV+EJ.CTRL); b_.q = b_.kw/(4.18*5); b_.q1 = b_.q/WHEELS; b_.p = pipe_of(b_.q1); b_.both = b_.kw+b_.conv      # heat of the magnetic bearings of one hall, all of it in the vacuum of the bays, and of the converters: set E
    # the reactor while it charges: heat of the turbines at the efficiency of the generators of set E
    import mech_cold as CO; g = CO.gen_radiator(); x.re_MW = P_CHG*(1/g.eff-1); x.re_eff = g.eff; x.re_n = x.re_MW*1000/g.cap; x.re_K = x.re_MW*1e6*D.t_chg*60/(m*4186); x.re_T = g.T
    # that heat in the shield tank, and the slow way: only as much power as the reserve of the generator radiator lets out
    x.re_J = x.re_MW*1e6*D.t_chg*60; x.re_q = x.re_MW*1e3/(4.186*DT_RE); x.re_pipe = math.sqrt(x.re_q/1000/4/V_RE*4/math.pi); x.re_top = T_SH+x.re_K+x.dT; x.slow_MW = (g.cap-g.q)/1000*g.eff/(1-g.eff); x.slow_h = D.Etot*1e12/(x.slow_MW*1e6*(1-Q_CHG/P_CHG))/3600; return D
def smoke_kw(): D = size(); return max(D.J.fan_kw, D.E.fan_kw)
# ---------------------------------------------------------------- places, starboard: x, y, z of the floor, size x, y, height
UNIT = dict(JHX=[(51., -382.4, -24., 5.0, 1.6, 3.2), (60.5, -382.4, -24., 5.0, 1.6, 3.2)], JCP=[(66.6, -382.4, -24., 1.2, 2.0, 1.6), (69.2, -382.4, -24., 1.2, 2.0, 1.6), (71.6, -382.4, -24., .8, 1.4, 1.2), (77.5, -382.4, -24., .8, 1.4, 1.2)], EAU=[(154.0, y, -36., 1.6, 2.4, 2.4) for y in (-109.6, -106.4, -103.2)], EVP=[(154.2, y, -36., 1.4, 2.0, 1.6) for y in (-125.4, -122.4)])
JU = dict(JAU=[(x, -259.6, -36., 3.0, 2.6, 3.0) for x in (34., 30.4, 26.8)], JCB=[(22.4, -258.8, -36., 3.0, 3.0, 4.2), (18.2, -258.8, -36., 3.0, 3.0, 4.2), (14.0, -259.2, -36., 3.0, 3.0, 4.2)], JHC=[(-x, -259.6, -36., 2.2, 3.4, 2.4) for x in (27.6, 30.8, 34.)])
KEEP = dict(JHC=[(x, -259.6, -36., 2.2, 3.4, 2.4) for x in (-7., -3.4, 6.4)], JCB=[(10., -259.2, -36., 3.0, 3.0, 4.2)])      # places kept free for a full second set of cooling machines; its other cold box is JCB-32-3
X_JW = -30.6      # relief of the vacuum jackets: a pipe of its own to space
ARM = 2.2; BAY_P = (E['y1']-E['y0']-ARM)/4; BAY_W, BAY_H, BAY_D = BAY_P-ARM, (E['z1']-E['z0']+E['slab']*0-4)/2-ARM, E['half']-E['front']-ARM; BAYS = [E['y0']+ARM+BAY_W/2+i*BAY_P for i in range(4)]; BAY_Z = (E['z0']+6, E['levels'][0]+6); WX = E['x']+9.55      # armour of fibre, 2.2 m for every wall and slab, sheet S-142: clear width, height and depth of a bay, middles along the ship and in height; x of the middle of a wheel. The ship model still has the older bays
YN = -157.2; X_COOL = 210.; JRA_FREE = 2.3      # m from the aft wall that the crane must keep free: return duct, 1.1 wide at y -260.4, and the helium vent
def hull_x(y, z): return 192.3-(y+146.3)*.0757-(4.6 if z > -24 else 0.)      # outer skin of the nacelle beside the wheel bays, from the hull model
def way_z(x): return float(np.interp(x, (83., 95., 114., 136.), (5.8, 5.3, 2.2, -1.9)))
def way_y(x, o): return NA['way_y']-1.2-o+NA['k']*(x-NA['u1'])
YRP = -230.4; RP_ = [tuple(map(float, r[1:4])) for r in __import__('csv').reader(open(MM.HERE+'/equipment/jump_cold_connections.csv')) if r[0].startswith('Relief plate')]      # eight relief plates DN150 of cases and jackets, 3D CAD set
@functools.lru_cache(None)
def pipes():
    """[(tag, system, points, diameter)] of both sides; tags end with S or P"""
    o = []; add = lambda t, n, P, d: o.append((t, n, [tuple(float(c) for c in p) for p in P], d)); W = N(p=.42, s=.52, j=.139, d=.219, w=.19); two = ('cooling water flow', 'cooling water return')
    for sx, t in ((1, 'S'), (-1, 'P')):
        X = lambda P: [(sx*x, y, z) for x, y, z in P]
        for i, nm in enumerate(two):
            f = .5*i; way = [(x, way_y(x, f), way_z(x)) for x in (84.6, 95., 114., 135.5+f)]; xe = 153.5+f; zi = -9.0; yv = way_y(138.2, 0)+1.2+3.55-f
            add('JCW '+t, nm, X([(49.8+f, -381.9, -20.4), (49.8+f, -381.9, -17.1-f), (71.+f, -381.9, -17.1-f), (71.+f, -381.9, 5.8), (71.+f, way_y(84.6, f), 5.8), *way, (135.5+f, yv, way_z(135.5+f)), (138.2, yv, way_z(135.5+f)), (138.2, yv, zi), (144.+f, yv, zi), (144.+f, YN-f, zi), (xe, YN-f, zi), (xe, -149.7, zi)]), W.p)
            add('JCW '+t, nm, X([(xe, -149.7, zi), (xe, -148.8-f, zi), (166.9+f, -148.8-f, zi), (166.9+f, -107.3, zi)]), W.p)
            for yb in BAYS: y = yb+(5.45 if i == 0 else 4.95); add('JCW '+t, nm, X([(166.9+f, y, zi), (166.9+f, y, zi-.45), (168.45, y, zi-.45), (168.45, y, -33.6)]), W.d)
            xs = 47.+8.*i; add('JSW '+t, ('shield water flow', 'shield water return')[i], X([(xs, -382.4, -20.4), (xs, -382.4, -18.9-0*i), (xs, -378., -18.9), (xs, -378., 36.)]), W.s)
        add('ERA '+t, 'return air', X([(153.0, -106.4, -9.2), (153.0, -106.4, -33.2)]), .75); add('ESA '+t, 'supply air', X([(155.4, -109.8, -33.0), (155.4, -103., -33.0)]), .75); add('EVA '+t, 'vacuum', X([(154.2, -122.4, -34.2), (154.2, -122.4, -26.6), (167.6, -122.4, -26.6)]), .15); add('EVA '+t, 'vacuum', X([(167.6, -144., -26.6), (167.6, -106., -26.6)]), .15)
        for yb in BAYS:
            for z in BAY_Z: add('EVS '+t, 'vent to space', X([(179.95, yb-3., z), (hull_x(yb-3., z), yb-3., z)]), .42)
    for i, nm in enumerate(two):
        f = .25*i; z = 7.2+f; y = -379.-.5*i; x = 29.+f; yj = -261.4+f; add('JCW J', nm, [(71.+.5*i, y, 5.8), (71.+.5*i, y, z), (79.05+f, y, z), (79.05+f, -305.6+f, z), (38.2+f, -305.6+f, z), (38.2+f, -305.6+f, 6.4+f), (38.2+f, -298.6+f, 6.4+f), (38.2+f, -298.6+f, 5.+f), (x, -298.6+f, 5.+f), (x, yj, 5.+f), (x, yj, -32.4), (35., yj, -32.4)], W.j); add('JCW J', nm, [(x, yj, -32.4), (-34.6, yj, -32.4)], W.j)
    add('JRA', 'return air', [(36.2, -260.4, 33.6), (36.2, -260.4, -32.2)], 1.1); add('JRA', 'return air', [(36.2, -260.4, -32.2), (26.8, -260.4, -32.2)], .8); add('JSA', 'supply air', [(35., -257.6, -34.8), (26., -257.6, -34.8)], .9)
    add('JHE', 'helium cold', [(18.2, -257.2, -33.6), (18.2, -255.4, -33.6), (9.9, -255.4, -33.6), (9.9, -231.73, -33.6)], .25); add('JHE', 'helium cold', [(9.9, -255.4, -33.6), (-9.9, -255.4, -33.6), (-9.9, -231.73, -33.6)], .25)      # to the feeds of the outer coil, 3D CAD set
    add('JHE', 'helium cold', [(14., -257.7, -33.6), (14., -255.4, -33.6)], .25); add('JHP', 'helium high pressure', [(14., -257.4, -33.0), (14., -257.7, -33.0)], .114); add('JHP', 'helium high pressure', [(-34., -258.2, -33.0), (-27.6, -258.2, -33.0)], .114)
    add('JHL', 'helium return', [(22.4, -257.1, -33.0), (-34., -257.1, -33.0)], .219); add('JHL', 'helium return', [(14., -257.1, -33.0), (14., -257.1, -32.6), (14., -257.7, -32.6)], .219)
    add('JVR', 'helium vent', [(X_JW, -230.2, 21.5), (X_JW, J['y0']+.8, 21.5), (X_JW, J['y0']+.8, 60.2)], .457)
    for x, y, z in RP_:
        zu = 29. if y > -226 else z+.35      # the plate on the bow side goes up over the outer coil
        add('JVR', 'helium vent', [(x, y, z), (x, y, zu), (x, YRP, zu), (x, YRP, 26.)], .1683)      # from the relief plates of cases and jackets
    add('JVR', 'helium vent', [(max(p[0] for p in RP_), YRP, 26.), (X_JW, YRP, 26.), (X_JW, YRP, 21.5)], .273)
    for k in (1, -1): add('JHR', 'helium cold', [(k*9.9, -233., -33.6), (k*6.2, -233., -33.6), (k*6.2, -231.4, -33.6), (k*6.2, -231.4, -25.0)], .25)      # to the feeds of the ring, equipment/jump_cold_connections.csv
    add('JHV', 'helium vent', [(-21.602, -229., 21.5), (VENT_X, -229., 21.5), (VENT_X, J['y0']+.8, 21.5), (VENT_X, J['y0']+.8, Z_DISCS)], .356); add('JHV', 'helium vent', [(VENT_X, J['y0']+.8, Z_DISCS), (VENT_X, J['y0']+.8, 60.2)], .273); add('JHP', 'helium high pressure', [(-27.6, -258.2, -33.0), (-27.6, -257.4, -33.0), (22.4, -257.4, -33.0)], .114)
    return o
def route_len(tag):
    """m one way of the starboard main"""
    P = [p for t, nm, p, _ in pipes() if t == tag+' S' and nm.endswith('flow')][:2 if tag == 'JCW' else 1]; return sum(math.dist(a, b) for p in P for a, b in zip(p, p[1:]))
def runs(run): return [run(nm, tag, pts, dia=d) for tag, nm, pts, d in pipes()]
# ---------------------------------------------------------------- tests
REG = [(f'nacelle_{s}', lambda p, k=k: 141.95 < k*p[0] < 190 and p[1] < -153.05) for k, s in ((1, 's'), (-1, 'p'))]+[(f'energy_{s}', lambda p, k=k: (152. < k*p[0] < 180 or 146.5 < k*p[0] <= 152 and p[1] < -143 and p[2] > -16) and p[1] > -149.95 and p[2] < -8) for k, s in ((1, 's'), (-1, 'p'))]+[(f'heat_{s}', lambda p, k=k: 37 < k*p[0] < 83 and p[1] < -304.05 and not -354.7 < p[1] < -345.3 and p[2] < 24) for k, s in ((1, 's'), (-1, 'p'))]+[('jump', lambda p: abs(p[0]) < 38 and -261.95 < p[1] < -190 and -36 < p[2] < 40), ('oxy_u', lambda p: abs(p[0]) < 39 and -300 < p[1] < -278 and p[2] > 8), ('oxy_l', lambda p: abs(p[0]) < 39 and -300 < p[1] < -278 and p[2] < -4), ('corridors_reactor', lambda p: abs(p[0]) < 14 and -304 < p[1] < -262 and -1 < p[2] < 4)]
DECK_HOLES = dict(energy_s=(-24., -12.), energy_p=(-24., -12.), jump=(0., 40.), heat_s=(0.,), heat_p=(0.,))      # floors that an upright pipe passes through a sleeve
def pieces(a, b, step=.05):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); n = max(2, int(L/step)); o = []; cur = None; up = abs(a[2]-b[2]) > .1 and math.dist(a[:2], b[:2]) < .01
    for i in range(n+1):
        p = a+(b-a)*i/n; m = next((k for k, f in REG if f(p)), None)
        if m and up and any(-.75 < p[2]-z < .3 for z in DECK_HOLES.get(m, ())): m = None
        if m != (cur and cur[0]): cur = [m, p, p] if m else None; m and o.append(cur)
        elif m: cur[2] = p
    return [q for q in o if np.linalg.norm(q[2]-q[1]) > .15]
def seen(m, p, q, d):
    """triangles of the model as it is seen, not the coarse one, in a pipe along an axis"""
    import mech_guard as G; h = np.where(np.abs(q-p) < .01, d/2, 0.); return G.inside(m, np.minimum(p, q)-h, np.maximum(p, q)+h)
def model_hits():
    bad = []; n = 0; ub = []; nu = 0
    for tag, nm, P, d in pipes():
        for a, b in zip(P, P[1:]):
            for m, p, q in pieces(a, b): e = (q-p)/np.linalg.norm(q-p)*.06; n += 1; k = BG.hits(m, p+e, q-e, d, d); k = seen(m, p+e, q-e, d) if k and d in (.1683, .273) and tag == 'JVR' else k; k and bad.append((tag, nm, m, [round(float(v), 2) for v in (*p, *q)], k))
    for U, ss in ((UNIT, (1, -1)), (JU, (1,))):
        for k, u in U.items():
            for x, y, z, dx, dy, dh in u:
                for sx in ss: m = 'jump' if U is JU else ('energy_' if x > 100 else 'heat_')+('s' if sx > 0 else 'p'); nu += 1; c = BG.hits(m, (sx*x-dx/2, y, z+.12+dh/2), (sx*x+dx/2, y, z+.12+dh/2), dy, dh-.1); c and ub.append((k, m, x, y, c))
    return bad, n, ub, nu
def seg_dist(a, b, c, d):
    """least distance of two lines in space"""
    u, v, w = b-a, d-c, a-c; A, B_, C, D_, E_ = u@u, u@v, v@v, u@w, v@w; den = A*C-B_*B_
    s = np.clip((B_*E_-C*D_)/den, 0, 1) if den > 1e-9 else 0.; t = (B_*s+E_)/C if C > 1e-9 else 0.
    if t < 0: t = 0.; s = np.clip(-D_/A, 0, 1) if A > 1e-9 else 0.
    elif t > 1: t = 1.; s = np.clip((B_-D_)/A, 0, 1) if A > 1e-9 else 0.
    return float(np.linalg.norm(a+u*s-c-v*t))
def leads():
    """round leads and square ducts of the ship model, starboard and port: [(a, b, width)]"""
    return [(np.array((k*a[0], *a[1:]), float), np.array((k*b[0], *b[1:]), float), w) for k in (1, -1) for P, w in [(P, .60) for P in LEAD]+BARS for a, b in zip(P, P[1:])]
@functools.lru_cache(None)
def JOINTS():
    """{tag of set P: pipe of mine that ends at its first point}: connections of the shield tank, same place and size"""
    import json; f = f'{MM.HERE}/routes/P.json'; ends = [(t, P[-1], d) for t, nm, P, d in pipes() if t[:3] == 'JSW']
    return {q['tag']: t for q in (json.load(open(f)) if os.path.exists(f) else []) if q['tag'].startswith('JSW') for t, e, d in ends if q['tag'].startswith(t.replace(' ', '-')) and math.dist(e, q['pts'][0]) < .02 and abs(d-(q.get('d') or 0)) < .05}
def route_hits(new=None):
    """overlaps of the new runs with the routes of all sets and with the lead ducts, over 10 mm; same pipe line of this module left out"""
    import json; bad = []; src = new or pipes(); other = new is not None; new = [(t, nm, np.array(a, float), np.array(b, float), d) for t, nm, P, d in src for a, b in zip(P, P[1:]) if math.dist(a, b) > .01]
    lo = np.array([np.minimum(a, b)-d/2 for *_, a, b, d in new]); hi = np.array([np.maximum(a, b)+d/2 for *_, a, b, d in new])
    def test(L, name, a, b, w, h):
        r = max(w, h)/2; k = ((lo < np.maximum(a, b)+r) & (hi > np.minimum(a, b)-r)).all(1)
        for i in np.nonzero(k)[0]:
            t, nm, p, q, d = new[i]; g = seg_dist(p, q, a, b)-d/2-min(w, h)/2
            if (t[:3], name.split(' ')[-1][:3]) in (('JHV', 'JHB'), ('JHP', 'JHF')) or t[:3] == 'JSW' and ('SHP-W' in name or ' LMS-' in name): continue      # they join there
            if g < -.01: bad.append((round(g*1000), t, nm, L, name, [round(float(v), 1) for v in a], [round(float(v), 1) for v in p]))
    for a, b, w in leads(): test('lead', 'duct of the jump lead', a, b, w, w)
    mine = {t for t, *_ in pipes()}
    for L in 'PFETS' if other else 'MPFETS':
        f = f'{MM.HERE}/routes/{L}.json'
        for q in json.load(open(f)) if os.path.exists(f) else []:
            if L == 'M' and q['tag'] in mine: continue
            if L == 'P' and q['tag'] in JOINTS(): continue
            P = np.array(q['pts'], float)
            if (P.min(0) > hi.max(0)).any() or (P.max(0) < lo.min(0)).any(): continue
            d = q.get('d'); w, h = (d, d) if d else (q.get('w') or .05, q.get('h') or .05)
            for a, b in zip(P, P[1:]): test(L, f"{q['sys']} {q['tag']}", a, b, w, h)
    for i, (t, nm, a, b, d) in enumerate(() if other else new):
        for t2, nm2, p, q, d2 in new[:i]:
            if (t, nm) == (t2, nm2) or {t, t2} == {'JHE', 'JHR'} or (t[:3] in ('JCW',) and t2[:3] == 'JCW' and nm == nm2): continue
            g = seg_dist(a, b, p, q)-d/2-d2/2
            if g < -.01: bad.append((round(g*1000), t, nm, 'self', t2+' '+nm2, [round(float(v), 1) for v in a], [round(float(v), 1) for v in p]))
    return bad
def old_runs(runs):
    """runs of this set that stand in the new halls: [(hall, tag, system, m)], and in the tube of the corridor"""
    B_ = {'jump drive hall': (-J['hx'], J['hx'], J['y0'], J['y1'], J['z0'], J['z1'])}; tx, ta, tb = J['tube']; T = (-tx, tx, J['y0'], J['y1'], ta, tb); g = lambda q, k: q.get(k) if isinstance(q, dict) else getattr(q, k, None); mine = {t for t, *_ in pipes()}; o = {}; tube = {}
    for k, s in ((1, 'starboard'), (-1, 'port')): x = sorted((k*(E['x']-E['half']), k*(E['x']+E['half']))); B_['energy hall, '+s] = (*x, E['y0'], E['y1'], E['z0'], E['z1'])
    def clip(a, b, bx):
        t0, t1 = 0., 1.
        for i in range(3):
            d = b[i]-a[i]
            if abs(d) < 1e-9:
                if not bx[2*i] < a[i] < bx[2*i+1]: return 0.
            else: u, v = sorted(((bx[2*i]-a[i])/d, (bx[2*i+1]-a[i])/d)); t0, t1 = max(t0, u), min(t1, v)
        return max(0., t1-t0)*math.dist(a, b)
    for q in runs:
        if g(q, 'tag') in mine: continue
        for a, b in zip(g(q, 'pts'), g(q, 'pts')[1:]):
            for n, bx in B_.items():
                L = clip(a, b, bx)
                if L < .01: continue
                k = (n, g(q, 'tag'), g(q, 'sys')); t = clip(a, b, T) if n[0] == 'j' else 0.; r = tube if L-t < .01 else o; r[k] = r.get(k, 0.)+L
    return [(*k, v) for k, v in o.items()], [(*k, v) for k, v in tube.items()]
OWN = ('JAU-32-1', 'EAU-32-S1', 'EAU-32-P1')      # one fan a hall stays on the ship's net, so that smoke is filtered when the turbines are off
def loads():
    """(rows for the ship's own net, rows for the transformer of the reactor turbines): tag, name, deck, kW, when"""
    D = size(); W = D.W; o = []; r = []; c = D.cold; e = outer(); K20, K80 = c.kw20+e.w20/1000/c.cop20*SPARE, c.kw80+e.w80/1000/c.cop80*SPARE      # with the outer coil
    for i in range(D.J.units): r.append((f'JAU-32-{i+1}', 'Air unit of the jump drive hall'+(', standby' if i == D.J.duty else ''), 32, D.J.fan_kw, 'ready'))
    for s in 'SP': r += [(f'EAU-32-{s}{i+1}', 'Air unit of an energy hall'+(', standby' if i == D.E.duty else ''), 32, D.E.fan_kw, 'ready') for i in range(D.E.units)]+[(f'EVP-32-{s}{i+1}', 'Vacuum pump of the wheel bays, runs only after service', 32, D.V.kw, 'after service') for i in range(2)]
    r += [(f'JHC-32-{i+1}', ('Helium compressor of the 20 K machine', 'Helium compressor of the 80 K machine', 'Helium compressor, standby for both; after a quench it runs with them')[i], 32, (K20, K80, max(K20, K80))[i], 'ready') for i in range(3)]
    for j, s in enumerate('SP'): r += [(f'JCP-29-{s}1', 'Cooling water pump, charging', 29, W.kw, 'charging'), (f'JSP-29-{s}1', 'Shield water pump, charging', 29, W.kws, 'charging'), (f'JCP-29-{s}2', 'Small cooling and shield water pumps, ready', 29, 2*W.kwr[j]+(0 if j else W.kwj), 'ready')]
    r += [('JCP-29-S3', 'Water pump of the jump hall, cooling after a quench', 29, W.kwq, 'cooling')]
    r += [(f'JSF-32-{i+1}', 'Fan of a switch room of the jump leads', 32, D.SW.fan, 'ready') for i in range(4)]
    return [q[:4] for q in r if q[0] in OWN], [q for q in r if q[0] not in OWN]
def load_rows():
    """rows for loads_M: the ship's net on side A or B; side JD is the transformer of the jump drive on the reactor turbines"""
    v = lambda kw: (277, 1) if kw < .75 else (480, 3); o, r = loads(); return [(t, n+', stays on the net of the ship', '', d, round(k, 3), *v(k), 'life safety', 'A' if t == 'EAU-32-S1' else 'B', 'yes') for t, n, d, k in o]+[(t, n, '', d, round(k, 3), *v(k), {'ready': 'jump drive, ready', 'charging': 'jump drive, charging', 'cooling': 'jump drive, cooling after a quench'}.get(w, 'jump drive, service'), 'JD', 'yes') for t, n, d, k, w in r]
def ready_kw():
    D = size(); r = loads()[1]; s = lambda f: sum(k for t, n, _, k, w in r if w == 'ready' and 'standby' not in n and f(t)); return N(jump=s(lambda t: t[:3] in ('JAU', 'JHC') or t[:3] == 'JCP' and t[7] == 'S')+2*D.SW.fan, ens=s(lambda t: t[:6] == 'EAU-32' and t[7] == 'S')+D.SW.fan)
def own_kw(): return sum(k for *_, k in loads()[0])
def check(D_):
    """[(name, ok, text)]"""
    D = size(); b, n, ub, nu = model_hits(); K = [dict(sys=s, tag=t, pts=p, d=d) for t, s, p, d in pipes()]; dh = PP.door_hits(K); rh = route_hits(); r = ready_kw(); c, W, X, V = D.cold, D.W, D.X, D.V; rad = D_.plant['aft']; spare = rad.a_bank*(rad.dark+rad.sun)/1000-rad.rej
    ab = {s_: sum(q[4] for q in load_rows() if q[8] == s_) for s_ in 'AB'}
    return [('Jump and energy halls: machines stand clear of the ship model', not ub, f'{nu} units {ub[:4] or ""}'), ('Jump and energy halls: ducts and pipes clear the ship model, starboard and port', not b, f'{n} pieces {b[:4] or ""}'), ('Jump and energy halls: new runs clear the lead ducts and the runs of all sets', not rh, f'{len(K)} runs {rh[:3] or ""}'), ('Shield water pipes end at the four connections of the tank (set P)', len(JOINTS()) == 4, f'{len(JOINTS())} of 4'), ('Jump and energy halls: no run in the opening or pocket of a hall door', not dh, f'{len(PP.keepouts())} doors {dh[:3] or ""}'),
        ('Jump drive, ready: this set stays inside the 300 kW and 55 for the outer coil, and 150 kW', r.jump <= P_JMP+P_OUT and r.ens+W.re*0 <= P_ENS, f'{r.jump:.0f} and {r.ens:.1f} kW'), ('Small water loop takes the heat of bearings, converters and air units of an energy hall', D.B.both+D.E.fan_kw*2+SCREEN <= P_ENS, f'{D.B.kw:.0f} kW of bearings, {D.B.conv:.0f} kW of converters, {SCREEN:.0f} kW of screens, room for {P_ENS:.0f} kW'), ('Helium of all coils and leads fits in the coolant tanks', c.tank >= c.he, f'{c.he:.0f} kg, room for {c.tank:.0f} kg at {P_TANK:g} MPa'), (lambda k: ('Quench: vent of both coils keeps the channels under 6 MPa', k.p < 6., f'{k.p:.1f} MPa, {k.q:.0f} kg/s, 90 % out in {k.t:.1f} s'))(quench()), ('All helium let into the jump hall: air can still be breathed', D.J.o2 > 100*PP.O2_LO, f'{D.J.o2:.1f} % oxygen when mixed'), ('Helium of one side let into an energy hall: air can still be breathed', D.E.o2 > 100*PP.O2_LO, f'{D.E.o2:.1f} % oxygen when mixed'),
        ('Wheel bays hold their vacuum with the pipe to space', V.p <= P_BAY, f'{V.p*1000:.1f} mPa, {P_BAY*1000:g} wanted'), ('Heat of one charge into the shield tank', X.dT < X.room, f'{X.dT:.2f} K a charge, {int(X.jumps)} charges for {X.room:g} K'), ('Heat of one charge into the aft radiators would take', X.rad(max(spare, 1)) > 24, f'{X.rad(rad.a_bank*(rad.dark+rad.sun)/1000):.1f} h with all of them, {X.rad(max(spare, 1)):.0f} h with their spare {spare:.0f} kW'), ('Fans on the ship\'s net: at most 10 kW a side', max(ab.values()) <= 10., f'side A {ab["A"]:.2f} kW, side B {ab["B"]:.2f} kW')]
WARM_T = ((1.2, 60), (1.5, 63), (2, 67), (3, 77), (5, 97), (8, 132), (12, 179), (20, 241), (40, 266), (300, 267))      # s and K of all windings after a quench, both heater circuits, E-199F
RISER, BR = N(d=.25, L=72., k=5.), {'ring': N(d=.2544, L=12., k=4.), 'outer': N(d=.2544, L=14., k=4.)}      # common vent pipe from (-31.5, -229, 21.5) to space, and the DN250 of each coil to there, 273 x 9.3, equipment/jump_cold.py: bore, length m, bends and discs in heads of speed, assumed
@functools.lru_cache(None)
def quench():
    """both coils go warm at once: the helium cannot leave as fast as it warms. Helium as warm as the winding, channels of fixed size, pipes with friction; the common pipe blows at the speed of sound into space"""
    import numpy as np
    M = {'ring': size().cold.he_coil, 'outer': outer().he}; V = {k: m/RHO_20 for k, m in M.items()}; m0 = sum(M.values()); T_, K_ = zip(*WARM_T); T = lambda s: float(np.interp(s, (0, .7)+T_, (20, 20)+K_)); ar = lambda b: math.pi*b.d**2/4; fr = lambda b: .013*b.L/b.d+b.k; n = fr(RISER); lo, hi = 1e-6, 1.
    for _ in range(60): x = (lo+hi)/2; lo, hi = (x, hi) if 1/x-1-math.log(1/x) > n else (lo, x)
    psi = math.sqrt(lo); m = dict(M); s, pk, q, t90 = .7, 0., 0., None
    while sum(m.values()) > .05*m0 and s < 300:
        k = T(s); c = math.sqrt(R_HE*k); p = {b: m[b]*R_HE*k/V[b] for b in m}; f = lambda b, h: ar(BR[b])/c*math.sqrt(max(0., p[b]**2-h*h)/(fr(BR[b])+2*math.log(max(p[b]/h, 1.)))) if p[b] > h else 0.; a, z = 1e3, max(p.values())
        for _ in range(30): h = (a+z)/2; a, z = (h, z) if sum(f(b, h) for b in m) > h*ar(RISER)*psi/c else (a, h)
        w = {b: f(b, h) for b in m}; pk, q = max(pk, *p.values()), max(q, sum(w.values())); m = {b: m[b]-w[b]*.005 for b in m}; s += .005
        if t90 is None and sum(m.values()) < .1*m0: t90 = s
    return N(m=m0, V=sum(V.values()), p=pk/1e6, q=q, t=t90, F=2*q*math.sqrt(R_HE*60.)/1000, shut=RHO_20*R_HE*T(300)/1e6)      # F: kN on the outlet, blowing straight up
def outer():
    """outer coil of the ring, COORDINATION.md round 5: 34.0 m, clamps 1.94 m, fibre 1.45 m in radius, 6,400 t with links, all taken as cold; helium channels as in the ring"""
    c = size().cold; R, rc, rf, m = 34., 1.94, 1.45, 6400.; a = 4*math.pi**2*R*rc; sup = 1.35*1.12*1.25*m*9.81e3/1e8/.30; o = N(w20=a*MLI[0]+sup*20, w80=a*MLI[1]+sup*130, he=2*math.pi**2*R*rf**2*HE_PART*RHO_20)
    o.kw = (o.w20/1000/c.cop20+o.w80/1000/c.cop80)*SPARE; return o
def open_points(D_):
    import mech_prop as PP; D = size(); X, W, c, V = D.X, D.W, D.cold, D.V; q = D_.plant['aft']; cap = q.a_bank*(q.dark+q.sun)/1000; r = PP.radiators(D_.plant); kw = P_JMP+2*P_ENS; month = (D.heat+X.disch)*1e6/(30*86400)
    return [('Heat of the jump drive needs more radiators', f'One charge gives {D.heat:.0f} GJ. The shield tank takes it and warms by {X.dT:.2f} K. But {kw:.0f} kW when ready and {month:.0f} kW for one jump a month have to leave the ship, and the aft radiators lack {r.short:.0f} kW already: {kw/cap*100:.0f} to {(kw+month)/cap*100:.0f} % more area, M-243', 'Owner, structure'),
        ('Shield tank as store of heat: connections', f'Two pipes {W.ps.n} a side in the floor of the tank, {W.qs:.0f} L/s, tank from {T_SH:.0f} to {SH_MAX:.0f} degC, M-243. They end at the connections of set P, z +36, y -378, x 47 and 55 on both sides, valves XV-15-25 to XV-15-32', 'Plumbing, structure'),
        ('Cooling of the product water of the fuel cells', f'Set P needs 124 kW a unit, 70 to 25 degC, at the water plant 24EN113 while the cells run. Then the chillers have {D_.fuel.cool:,.0f} kW left for the whole forward ship, M-228, and normal loads are shed. The cell water loop comes back at 55 degC, so it can only take the first part, down to 60 degC. No pipe is drawn', 'Lead: next run; plumbing, electrical'),
        ('How often a jump may follow, and when the hoops turn', f'Hoops that turn cannot be cooled; they warm by 5 K in {c.hoop_h:.1f} hours. {int(X.jumps)} charges without cooling fill the shield tank, M-241, M-243', 'Owner'),
        ('One lead a side', f'With one coaxial lead the cooling machines need {c.kw:.0f} of the {P_JMP:.0f} kW. With two {c.kw+(c.q20[2]/1000/c.cop20+c.q80[2]/1000/c.cop80)*SPARE:.0f} kW, M-241', 'Maker of the coils'),
        ('Outer wall of the wheel bays', f'A bay full of air for service pushes outward with {V.F:.0f} MN on a panel that shall blow out. S-142 lets the panel hold it; then it must still open for a burst wheel. Eight holes DN400 a side to space, M-242', 'Structure'),
        ('Pipes through the armour of the wheel bays', f'Four a bay through the front wall, {ARM:g} m of fibre, with two bends inside it. The ship model still has bays with walls of 1.2 m, M-242', 'Structure, maker of the armour'),
        ('Heat of the machines while the wheels empty', f'{X.wheel:.1f} GJ in each machine in {T_OUT:.0f} s at {100*DISCH:g} % loss, assumed. About {X.wheel*1e3/45:.0f} t of metal must take it, M-242', 'Maker of the machines, electrical'),
        ('Resistor of the switch rooms', f'It is large enough for the {D.SW.lead_MJ:.1f} MJ in a lead. The {D.SW.ring_GJ:.0f} GJ of the ring stay in its two windings in a quench, 178 GJ with the heaters in 2,989 t, 60 kJ/kg, if heaters make both warm within 5 s. E-199F shows heaters that need 1.2 to 1.6 s, on paper. The helium that then leaves is on M-241', 'Maker of the coils'),
        ('Outer coil: cold machines', f'{outer().kw:.0f} kW more than the {P_JMP:.0f}, in the loads of JHC-32: {outer().w20:.0f} W at 20 K, {outer().w80/1000:.1f} kW at 80 K. Its cold lines end at the heads of the feeds, (9.9, -231.4, -33.6) and (-9.9, -231.4, -33.6), its vent at (-31.5, -229, 21.5): there the parts of the 3D CAD set begin, which take the 103 mm of growth', 'Electrical'),
        (lambda k: ('Helium in a quench', f'The heaters of E-199F warm all windings in 1.2 to 1.6 s. Then {k.m:.0f} kg of helium push out at up to {k.p:.1f} MPa and {k.q:.0f} kg/s; 90 % are gone after {k.t:.0f} s. Channels in both coils must hold {k.p:.0f} MPa in every quench and {k.shut:.0f} MPa if the vent stays shut. Recommended: steel tubes made for {k.shut:.0f} MPa, so that the vent is not what keeps the coil whole. The outlet pushes {k.F:.0f} kN down into the roof. The spare filling is on M-264', 'Maker of the coils, structure, owner'))(quench()),
        ('Heat of the reactor turbines while they charge', f'{P_CHG:.0f} MW at {100*X.re_eff:.0f} % efficiency leave {X.re_MW:,.0f} MW of heat, {X.re_n:.0f} times what the generator radiator gives away at {X.re_T:.0f} K. Proposed: condenser water into the shield tank, {X.re_K:.1f} K a charge. The radiators need weeks to take that out again, and this sets how often the ship can jump. Or charge slowly with {X.slow_MW:.0f} MW in {X.slow_h:.0f} hours: then the generator radiator is enough. M-243', 'Owner, reactor designer'),
        ('Crane of the jump hall', f'Return duct and helium vent stand at the aft wall up to the roof. The crane must stop {JRA_FREE:.1f} m before that wall, M-240', 'Structure, owner'),
        ('Pipes in the head of the two gates of deck 23', 'The refill and sprinkler mains and three pipes of plumbing pass the bulkheads between 2.86 and 3.00 m. Tight sleeves, M-244', 'Plumbing, fire protection, structure')]
def hall_rows():
    D = size(); o = []; f = lambda v, n=1: f'{v:.{n}f}'; c, W, X, V = D.cold, D.W, D.X, D.V
    for v, h in (('V14', D.J), ('V15', D.E), ('V16', D.E)): o += [(v, a, b) for a, b in (('floor m2', f(h.area, 0)), ('air m3', f(h.vol, 0)), ('heat to the air, ready kW', f(h.air, 0)), ('fans', f'{h.duty}+1 x {h.fan_q:g} m3/s, {h.fan_kw:.2f} kW'), ('air m3/s', f(h.q)), ('air changes an hour', f(h.ach, 2)), ('helium that can come out kg', f(h.he, 0)), ('oxygen when mixed %', f(h.o2)), ('pressure rise by helium kPa', f(h.dp_he, 2)))]
    o += [('V14', a, b) for a, b in (('surface of ring and hoops m2', f(c.a, 0)), ('length of leads m', f(c.L, 0)), ('heat at 20 K W', f(sum(c.q20), 0)), ('heat at 80 K W', f(sum(c.q80), 0)), ('power of the cooling machines kW', f(c.kw, 0)), ('days to cool down', f(__import__('mech_quench').cool(warm=True)[0], 0)), ('helium kg', f(c.he, 0)))]
    return o+[('V15', a, b) for a, b in (('time to charge min', f(D.t_chg)), ('heat of one charge GJ', f(D.heat, 0)), ('cooling water L/s, pipe', f'{W.q:.0f}, {W.p.n}'), ('shield water L/s, pipe', f'{W.qs:.0f}, {W.ps.n}'), ('exchangers m2', f(W.A, 0)), ('shield tank warms K a charge', f(X.dT, 2)), ('charges until the tank is at 24 degC', f(X.jumps, 0)), ('shield tank warms K a day, ready', f(X.day, 3)), ('air in a wheel bay m3', f(V.vol, 0)), ('hours to empty a bay', f(V.t1/60)), ('pressure in a bay mPa', f(V.p*1000)), ('drag of a wheel kW', f(V.drag, 2)))]
if __name__ == '__main__':
    D = size()
    for k in D: print(k, {a: (round(v, 3) if isinstance(v, float) else v) for a, v in D[k].items() if not callable(v)} if isinstance(D[k], dict) else D[k])
    o, r = loads(); [print(q) for q in o+r]; print(ready_kw())
    b, n, ub, nu = model_hits(); print(n, 'pieces', nu, 'units'); [print('U', q) for q in ub]; [print('B', q) for q in b]
    h = route_hits(); print(len(h), 'overlaps'); [print(q) for q in sorted(h)[:60]]
