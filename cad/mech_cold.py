"""Cold store and seed vault of deck 29, and the second way out for the heat of the aft chillers through the heat exchanger halls. Sizes from source/halls.py."""
import ast, functools, math, os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'source'))
import halls as H_, basis as B
CS, HX = H_.COLD, H_.HEAT
T = dict(store=-25., vault=-18., dock=2.); T_OUT = 22.                # degC
U_PIR, U_DOCK = .12, .20                                              # W/m2K: 200 mm and 100 mm of PIR foam with joints
T_LT, T_MT, T_CO = -32., -6., 14.                                     # evaporating of the store, evaporating of the dock, condensing on chilled water
CARNOT = .55; RUN_H = 18.; GOODS = 1500.; AT = dict(store=((-31., 324.8), (31., 324.8), (0., 288.5), (0., 313.5)), dock=((-26., 267.2), (-2., 267.2), (38., 267.2))); RACK_X = (-18.2, -11., 11., 18.2, 25.4, 32.6); LANE_X = (-14.6, 14.6, 29.)     # places of the ceiling coolers, goods racks and cranes in source/build_cold_hall.py
# part of Carnot; hours a day the compressors may need; t of frozen goods, assumed
def fab_heat():
    """heat that the fabrication hall gives into water, read from the list of the plumbing sheets: (closed machine loop to the condenser water, chilled water) in kW"""
    t = ast.parse(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plumb_calc.py')).read()); L = next(ast.literal_eval(n.value) for n in t.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'FAB_HEAT')
    return tuple(float(sum(k for _, k, g in L if g == w)) for w in 'AB')
def door(A, h, ti, rhi, tr, rhr, open_, eff):
    """air that falls through an open door, after ASHRAE Refrigeration, chapter 24: (kW as a mean, kg of water an hour)"""
    from mech_plant import h_of, w_of
    wi, wr = w_of(ti, rhi), w_of(tr, rhr); ri, rr = 353./(ti+273.15), 353./(tr+273.15); Fm = (2/(1+(rr/ri)**(1/3)))**1.5; m = .221*A*rr*math.sqrt(1-ri/rr)*math.sqrt(9.81*h)*Fm*open_*(1-eff); return m*(h_of(ti, wi)-h_of(tr, wr)), m*(wi-wr)*3.6
def size():
    from mech_plant import N, KW_CHW, FAN_EFF, motor, Q_CO2, RC, size_pipe
    x, dk, y0, yd, y1 = CS['x'], CS['dock'], CS['y0'], CS['yd'], CS['y1']; h = CS['z1']-CS['z0']; v = CS['vault']; vh = CS['z1']-CS['vz']; W = CS['way']*2; WH = CS['way_h']; c = N(k='CST', no=29, name='Cold store and seed vault', part='fwd', tapkey='COLDSTORE', at=(16., 268.), z=-4, n=1, people=6)
    c.Z = {}
    z = N(name='Store', t=T['store'], area=2*x*(y1-yd), vol=2*x*(y1-yd)*h); a = 2*z.area+2*(y1-yd)*h+2*x*h-(v[1]-v[0])*vh; inf, w1 = door(2*W*WH, WH, T['dock'], 80., T['store'], 90., .10, .8)
    z.rows = [('Walls, floor, ceiling to 22 degC', a*U_PIR*(T_OUT-z.t)/1000), ('Wall to the dock', 2*x*h*U_PIR*(T['dock']-z.t)/1000), ('Two fast doors, open 10 % of the time', inf), ('Lights 5 W/m2, half on', z.area*5*.5/1000), ('Three stacker cranes, 15 kW, 60 % of the time', 27.), ('Freezing 2 t a day from +5 degC', 2000*330/86400), ('Defrost, 8 %', 0.)]; z.water = w1; c.Z['store'] = z
    z = N(name='Seed vault', t=T['vault'], area=(v[1]-v[0])*(v[3]-v[2]), vol=(v[1]-v[0])*(v[3]-v[2])*vh); a = 2*z.area+2*(v[3]-v[2])*vh+(v[1]-v[0])*vh; inf, w2 = door(4., 2., T['store'], 90., T['vault'], 60., 0., .8) if T['store'] > T['vault'] else (0., 0.)
    z.rows = [('Walls, floor, ceiling to 22 degC', a*U_PIR*(T_OUT-z.t)/1000), ('Lights 5 W/m2, a tenth on', z.area*.5/1000), ('Defrost, 8 %', 0.)]; z.water = w2; c.Z['vault'] = z
    z = N(name='Loading dock', t=T['dock'], area=2*dk*(yd-y0), vol=2*dk*(yd-y0)*h); a = 2*z.area+2*(yd-y0)*h+2*dk*h+2*(dk-x)*h; inf, w3 = door(2*W*WH, WH, T_OUT, 50., T['dock'], 80., .15, .8)
    z.rows = [('Walls, floor, ceiling to 22 degC', a*U_DOCK*(T_OUT-z.t)/1000), ('Two ways to the vehicle hold, open 15 %', inf), ('Lights 10 W/m2', z.area*10/1000), ('Trucks and the freight lift', 12.), (f'{c.people} people', c.people*.25), ('Treated air', 0.), ('Defrost, 8 %', 0.)]; z.water = w3; c.Z['dock'] = z
    c.prim = 10*math.ceil(c.people*Q_CO2/10)
    for k, z in c.Z.items():
        if k == 'dock': i = [r[0] for r in z.rows].index('Treated air'); z.rows[i] = (f'Treated air {c.prim} L/s, 18 to 2 degC', RC*c.prim/1000*(18-z.t)*1.5)
        s = sum(r[1] for r in z.rows); z.rows[-1] = (z.rows[-1][0], .08*s); s *= 1.08; z.unit = {'store': 60., 'vault': 25., 'dock': 55.}[k]; z.pre = {'store': 'EVS', 'vault': 'EVV', 'dock': 'EVD'}[k]; dt = 6.; z.q = z.unit*1000/(353./(z.t+273.15)*1006*dt)*1000; z.kwf = z.q/1000*220/FAN_EFF/1000; z.motor = motor(z.kwf)
        z.duty = max(1, math.ceil((s*24/RUN_H)/(z.unit-z.kwf))); z.units = z.duty+1; z.fans = z.duty*z.kwf*RUN_H/24; z.rows.append((f'Fans of {z.duty} cooler'+('s' if z.duty > 1 else ''), z.fans)); z.load = s+z.fans; z.cap = z.load*24/RUN_H
    assert all(len(AT[k]) == c.Z[k].units for k in AT), ('coolers in the model and here', {k: z.units for k, z in c.Z.items()}); te = lambda t: CARNOT*(t+273.15)/(T_CO-t); c.cop_lt, c.cop_mt = te(T_LT), te(T_MT); c.lt = c.Z['store'].cap+c.Z['vault'].cap; c.mt = c.Z['dock'].cap; c.r_lt = 5*math.ceil(c.lt/2/5); c.r_mt = 5*math.ceil(c.mt/2/5); c.r_kw = c.r_lt/c.cop_lt+c.r_mt/c.cop_mt; c.r_rej = c.r_lt+c.r_mt+c.r_kw; c.racks = 3; c.r_chw = c.r_rej/KW_CHW; c.motor = motor(c.r_kw)
    c.load = sum(z.load for z in c.Z.values()); c.cool = 2*c.r_rej; c.chw = c.cool/KW_CHW; c.sc = size_pipe(c.chw); c.water = w1+w2+w3; c.cond = c.water
    c.heaters = (2*(2*WH+W)+2*(2*WH+W))*.1                                # kW, 100 W for each metre of door frame
    ch = lambda k: 3.*c.Z[k].cap; c.charge = sum(ch(k) for k in c.Z); c.ppm = {k: q/1.84/c.Z[k].vol*1e6 for k, q in (('store', c.charge), ('dock', c.charge), ('vault', ch('vault')))}; c.ch_v = ch('vault')
    c.hours = GOODS*1000*2.0/(c.Z['store'].load*3600); c.gx = 1500.; c.gx_kw = c.gx/1000*350/FAN_EFF/1000; return c
def smoke(c, h): c.sm_q, c.sm_t, c.sm_sp, c.sm_kw, c.sm_motor = h.sm_q, h.sm_t, h.sm_sp, h.sm_kw, h.sm_motor
def fin(D):
    """backup of the aft radiators: half of the heat goes to one plate exchanger in the cold bay of each hall, and there into the water of the shield tank above. The loop of the generator radiator is far too hot for it"""
    from mech_plant import N, size_pipe, FAN_EFF, motor, PUMP_EFF, DK, KW_CW
    q = D.plant['aft']; import mech_jump as MJ; t = N(kw=q.rej/2, u=3000., ts=(MJ.T_SH, MJ.T_SH+12.)); a_, b_ = 45-t.ts[1], 38-t.ts[0]; t.dt = (b_-a_)/math.log(b_/a_); t.A = t.kw*1000/t.u/t.dt; t.q = t.kw/KW_CW; t.qf = t.kw/(4.18*.998*12); t.sc = size_pipe(t.q); rm = [r for d in DK.values() for r in d.rooms if r.id in q.rooms]; c = min(rm, key=lambda r: r.deck.z); x = (HX['x0']+HX['x1'])/2; y = sum(HX['aft'])/2; t.at = (x, y); t.down = c.deck.z-0.; t.L, t.dp = 298., 210;      # m each way and kPa of the way that is drawn, M-254 (mech_cond.size)
    t.kwp = t.q*t.dp/1000/PUMP_EFF; t.motor = motor(t.kwp); t.vol = 2*2*t.L*math.pi*(int(t.sc[0][2:])/2000)**2
    t.ss = size_pipe(t.qf); t.Ls = MJ.route_len('JSW')+abs(x-51.)+abs(y+382.); t.dps = 5*math.ceil((2*t.Ls*1.5*t.ss[2]/1000+50+20)*1.1/5); t.kws = t.qf*t.dps/1000/PUMP_EFF; t.motors = motor(t.kws); t.m = MJ.size().X.m; t.day = q.rej*86400e3/(t.m*4186); t.room = MJ.SH_MAX-MJ.T_SH; t.days = t.room/t.day; t.g = gen_radiator(); return t
VIEW_GR = .835                                                       # part of space that both faces of the flat radiator see, measured with rays on the hull model
FIN_H = 148.                                                         # m: top of the radiator, decided by the owner on 31 December. source/flight.py still says 136 until the outside is built anew; then this line does nothing and can go
GEN = dict(kw=12430., n=3, eff=.29, Th=672., Tc=452., white=.20, aged=.30, drop=6., q=.0524, fin=.9665, tiles=.973)      # heat of one set, sets that run, efficiency, K of the sodium in and out, part of the sunlight that the white coating takes in, new and old, K from the tube to the tile, m3/s of a loop, fin efficiency, part of the face that has tiles: 3D CAD set, cad/equipment/radiator.py
def gen_out(A, al=0., view=VIEW_GR, eps=.88, drop=GEN['drop'], back=0., loops=GEN['n'], n=800):
    """(MW, K) that the radiator gives away and how cold the sodium comes back: full flow of the loops from Th on, followed along the tubes in steps, as the 3D CAD set does; al: part of the sunlight taken in, sun straight on one face; back: W/m2 from hot parts of the ship"""
    from mech_plant import SIG; e = eps*view*SIG; s = 1361*al/2+back; mc = loops*GEN['q']*850*1270; T, q, a = GEN['Th'], 0., A*GEN['tiles']*GEN['fin']/n
    for _ in range(n): d = a*(e*(T-drop*(T/552)**4)**4-s); q += d; T -= d/mc
    return q/1e6, T
def gen_cap(A, al=0., **k): return gen_out(A, al, **k)[0]
@functools.lru_cache(None)
def gen_radiator():
    """the flat radiator of the turbine generators: place from source/flight.py, height and coating as decided; what it gives away in full sun and edge-on"""
    import re; from mech_plant import N; F = eval(re.search(r'FIN = (dict\(.*?\))', open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../source/flight.py')).read()).group(1)); g = N(F); g.z1 = max(g.z1, FIN_H); g.q = GEN['kw']*GEN['n']; g.eff = GEN['eff']; g.hot, g.cold = GEN['Th']-273.15, GEN['Tc']-273.15
    g.w = (g.y1-g.y0)/g.n-.35; g.h = g.z1-g.z0; g.A = 2*g.n*g.w*g.h; g.edge, g.sun, g.old = (gen_cap(g.A, a)*1000 for a in (0., GEN['white'], GEN['aged'])); g.off, g.old_off = (gen_cap(g.A*(g.n-1)/g.n, a)*1000 for a in (GEN['white'], GEN['aged'])); g.cap = g.sun; a, b = GEN['Tc']-GEN['drop'], GEN['Th']-GEN['drop']; g.T = (3*(b-a)/(a**-3-b**-3))**.25; return g
