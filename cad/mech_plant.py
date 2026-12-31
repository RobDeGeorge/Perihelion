"""Second half of the mechanical design: sizes ducts, pipes, fans, coils, scrubbers, chillers, pumps, radiators and the air revitalisation from the routes of mech_model.   D = design()"""
import os, functools, math, pickle, hashlib, collections, numpy as np, networkx as nx, basis as B, geom as G, route as R, mech_model as MM
from mech_model import *
MOTORS = [.12, .18, .25, .37, .55, .75, 1.1, 1.5, 2.2, 3., 4., 5.5, 7.5, 11., 15., 18.5, 22., 30., 37., 45., 55., 75., 90., 110., 132., 160., 200., 250.]
motor = lambda kw: next(m for m in MOTORS if m >= kw*1.1)
FAN_EFF, PUMP_EFF = .60, .68                          # wire to air and wire to water, motor and drive included
FIT = dict(turn=.25, split=.20, take=.80, vav=60., fsd=15., term=20., grille=15.)     # loss factors on velocity pressure; Pa of boxes at design flow
SF_IN = [('Mixing section and dampers', 30), ('Scrubber return section', 20), ('Filter MERV 14, at change', 250), ('Cooling coil, wet', 130), ('Drift eliminator', 20), ('Reheat coil', 35), ('UV-C section and casing', 25), ('Attenuator', 40)]
RF_IN = [('Grille and room branch', 30), ('Pre-filter MERV 8, at change', 150), ('Attenuator and casing', 60)]
EF_IN = [('Grille and room branch', 30), ('Grease and lint filter', 80), ('Filter MERV 15, at change', 300), ('Carbon and permanganate bed', 220), ('Attenuator and casing', 60)]
SCRUB_DP, SCRUB_EFF, SORB_CAP, SORB_RHO, CYCLE = 450., .90, .030, 480., 1.0     # Pa; share of CO2 caught in one pass; kg CO2 per kg of solid amine per cycle; kg/m3; h on line
COIL_V = 2.3
HP_ROOM = '13TC06'                                    # the deep store that shares a wall with the wet riser: heat pumps and heating pumps stand here, so no heating main has to share a corridor lane with the chilled water ring
FANS_N = 4                                            # supply fans in one wall: any three give full flow
E_O2 = 6.25                                           # kWh per kg O2: 50 kWh per kg H2, water electrolysis
REGEN = 1.9                                           # kWh heat per kg CO2 driven off
GARDEN = dict(area=94*60.2, vol=157000., light=250., people=60, evap=.60, rh=65., units=6, q=8000., y=(205., 265.2), x=(-47., 47.), z=(-1.5, 28.))     # the garden hall of decks 16 to 23, as given by the lead: kW of sky panels and lamps; share of it that ends in transpiration
def garden():
    g = N(GARDEN); g.lat = g.light*g.evap+g.people*B.PERSON_L/1000; g.sens = g.light*(1-g.evap)+g.people*B.PERSON_S/1000; g.prim = 10*math.ceil(g.people*Q_CO2/10); g.w = w_of(B.T_DB[1], g.rh); g.q_coil = g.lat/(3.01*(g.w-W_SUP)); g.sens_coil = RC*g.q_coil*(B.T_DB[1]-T_OFF); g.sp = 420.; g.kw_fan = g.q/1000*g.sp/FAN_EFF/1000; g.duty = g.units-1; g.fans = g.kw_fan*g.duty
    g.reheat = max(0., g.sens_coil-g.sens-g.fans); g.cool = g.lat+g.sens_coil; g.chw = g.cool/KW_CHW; g.hhw = g.reheat/KW_HHW; g.cond = g.lat/HFG*3600; g.ach = g.q*g.duty*3.6/g.vol; g.motor = motor(g.kw_fan); return g
# ---- layers of COORDINATION.md, 30 December: supply main 300 high outside, return and exhaust mains 200, branches 200
SUP_H, SUP_W, RET_H, RET_W = .27, .87, .195, 1.29     # clear sizes. SUP_W + insulation is the .90 that leaves the shoes free beside the main; RET_W: return, 50 mm and exhaust together
SHEET_V = B.DUCT_V['main']
def sup_main(q): return size_duct(q, SHEET_V, hs=(.15, .2, SUP_H), wmax=SUP_W) or size_duct(q, SHEET_V, hs=(SUP_H,))
def fit_w(q, h, dp):
    """least width in 10 mm steps that holds dp Pa/m and the speed of the basis"""
    return next(((round(float(w), 2), h, *duct_dp(q/1000, float(w), h)) for w in np.arange(.1, 1.2951, .01) if (lambda v, p: v <= SHEET_V and p <= dp)(*duct_dp(q/1000, float(w), h))), None)
def split_ret(ret, exh):
    """return and exhaust beside each other in the layer 3.06 to 3.26. At DUCT_DP where they fit; else both at one higher friction, just enough to fit, and never over 7 m/s"""
    if ret <= .5 and exh <= .5: return None, None
    for dp in (B.DUCT_DP, *np.arange(.9, 4., .1)):
        o = [None if q <= .5 else (size_duct(q, SHEET_V, hs=(.1, .15, RET_H), dpmax=float(dp)) if dp == B.DUCT_DP else None) or fit_w(q, RET_H, float(dp)) for q in (ret, exh)]
        if any(q > .5 and v is None for q, v in zip((ret, exh), o)): continue
        if sum(v[0] for v in o if v)+(.05 if all(o) else 0) <= RET_W+1e-9: return tuple(o)
    raise AssertionError(('return main does not fit its layer', ret, exh))
import mech_fuel as FU
CW_CP, CW_RHO = 3.85, 1.01                            # kJ/kgK, kg/L: water with 30 % propylene glycol at 42 degC
NH3_A = (181., 150.)                                 # L/s, kPa of an ammonia pump of the aft loops, checked on M-261
NH3_CP, NH3_RHO = 4.87, .583                          # kJ/kgK, kg/L: liquid ammonia at 38 degC
KW_CW, KW_NH3 = CW_CP*CW_RHO*7, NH3_CP*NH3_RHO*7      # kW per L/s at 7 K
import mech_cold as CO; HX, FO = CO.HX, CO.H_.FORE; HX_ = dict(w=HX['x1']-HX['x0'], d=HX['aft'][1]-HX['aft'][0]+HX['fore'][1]-HX['fore'][0])
FAB_A, FAB_B = CO.fab_heat()
PLT_ = CO.H_.PLANT
HALLS = [dict(k='HLD', name='Cargo hold', rooms='Main cargo hold and its wells', part='fwd', tapkey='HOLD', at=(0, 313.5), z=0, n=1, area=92*94., vol=92*94*16.+2*36.5*57*8., light=10., heat=43., people=20), dict(k='ENH', name='Engine halls', rooms='Port and starboard engine hall', part='aft', tapkey='ENGINE', at=(0, -1000), z=0, n=2, area=72*37., vol=72*37*56., light=10., heat=150., people=5), dict(k='VEH', name='Vehicle hold', rooms='Starboard and port hall of deck 29, with the road between them', part='fwd', tapkey='VEHICLE', at=(38, 181), z=-4, n=2, area=63*86., vol=63*86*16., light=10., heat=60., people=12), dict(k='FAB', name='Fabrication hall', rooms='Hall over deck 23 with its two entry pits', part='fwd', tapkey='FABRICATION', at=(0, 170.), z=0, n=1, area=94*37., vol=94*37*20.+2*16*18.8*4., light=15., heat=150., people=15), dict(k='PLT', name='Engine plants', rooms='Upper engine plant on deck 15 and lower one on deck 35, off stairs L', part='aft', tapkey='ENGPLANT', at=(0, -1000), z=0, n=2, area=2*PLT_['hx']*(PLT_['y1']-PLT_['y0']), vol=2*PLT_['hx']*(PLT_['y1']-PLT_['y0'])*(PLT_['up'][1]-PLT_['up'][0]+PLT_['low'][1]-PLT_['low'][0])/2, light=10., heat=60., people=4), dict(k='HEH', name='Heat exchangers', rooms='Port and starboard heat exchanger hall', part='aft', tapkey='HEATEX', at=(0, -1000), z=0, n=2, area=HX_['w']*HX_['d'], vol=HX_['w']*HX_['d']*(HX['z1']-HX['z0']), light=10., heat=150., people=4), dict(k='FST', name='Fore stores', rooms='Fore stores of deck 29, before the vehicle hold', part='fwd', tapkey='FORESTORE', at=(-38, 176), z=-4, n=1, area=2*FO['x']*(FO['y1']-FO['y0']), vol=2*FO['x']*(FO['y1']-FO['y0'])*(FO['z1']-FO['z0']), light=10., heat=15., people=6)]      # sizes from source/halls.py; W/m2 of light; kW of machines per hall (allowance)
import mech_big as BG; HALLS += BG.halls()                                # spine cargo bays, nacelle drives, tank galleries
CORR_M2 = dict(fwd=26000., aft=7100.)             # floor of the corridors: 33,075 m2 (set E) in the ratio of the rooms
def big_halls(L=None):
    """recirculating units and smoke extract of the halls that have no rooms: an allowance"""
    out = []
    for h in L or HALLS:
        g = N(h); g.no = h.get('no') or (29 if g.k in ('VEH', 'FST') else 15 if g.k == 'PLT' else 23); g.u = h.get('u', 8000.); g.big = h.get('big', 0); g.own = h.get('own', 0); lat = h.get('lat', 0.); g.sp = 420.; g.kw_fan = g.u/1000*g.sp/FAN_EFF/1000; g.motor = motor(g.kw_fan); s0 = g.area*g.light/1000+g.heat+g.people*B.PERSON_S/1000; g.duty = h.get('dmin', 1)
        while g.duty*g.u/1000*RC*8. < s0+g.duty*g.kw_fan: g.duty += 1
        g.plate = g.area*g.n*MM.PLATE/1000; s0 += g.plate/g.n if g.part == 'fwd' else 0.; g.dt = (s0+g.duty*g.kw_fan)/(g.duty*g.u/1000*RC)      # heat of the field plates; the same units with colder air
        g.units = g.duty+1; g.sens = s0; g.fans = g.duty*g.kw_fan*g.n; g.cool1 = s0+g.duty*g.kw_fan+g.people*B.PERSON_L/1000+lat; g.cool = g.cool1*g.n; g.water = FAB_B if g.k == 'FAB' else 0.; g.cool += g.water; g.chw = g.cool/KW_CHW; g.cond = g.n*(g.people*B.PERSON_L/1000+lat)/HFG*3600; g.trans = 10*math.ceil(g.n*g.people*Q_CO2/10); g.prim = 0 if h.get('prim0') else g.trans; g.ach = g.duty*g.u*3.6/g.vol
        qc = h.get('qc', 3500.); zc = 4.; g.sm_qc = qc; m = .071*qc**(1/3)*zc**(5/3)+.0018*qc; dt = qc/m; g.sm_m = m; g.sm_q = m*(297+dt)/353.; g.sm_t = 24+dt; g.sm_sp = 900.; g.sm_kw = g.sm_q*g.sm_sp/FAN_EFF/1000; g.sm_motor = motor(g.sm_kw/2); out.append(g)
    return out
def lobby29():
    """lift lobby of deck 29: one fan coil, treated air from deck 24 by the lift side, two smoke fans of 10 air changes or more"""
    d = DK.get(-24)
    if d is None or d.hall.is_empty: return None
    a = d.hall.area; v = a*B.HALL_H; q = 5*math.ceil((a*B.OA_AREA+4*B.OA_PERSON)/5); s = 50*math.ceil(max(v*10/3.6, 400)/50); c = (a*15+4*(B.PERSON_S+B.PERSON_L))/1000*1.1; return N(tag='FCU-29-1', area=a, vol=v, q=q, fan=200., fan_kw=.07, cool=c, chw=max(c/KW_CHW, Q_MIN_W), cond=4*B.PERSON_L/1000/HFG*3600, sm=s, sm_tag='SXF-29-L', sm_kw=s/1000*600/FAN_EFF/1000, box=d.hall.bounds)
def ang(a, b, c):
    u, v = np.subtract(b, a), np.subtract(c, b); return abs(math.degrees(math.atan2(u[0]*v[1]-u[1]*v[0], u[0]*v[0]+u[1]*v[1])))
BR_W = dict(s=.55, r=.60, e=.30)                      # widest branch, clear: the slots of the basis are .60, .60 and .30 outside
def branch(q, hs, k='s', vmax=B.DUCT_V['branch']):
    """(number, w, h, v, dp) of a room branch"""
    if q < .5: return None
    for n in range(1, 12):
        s = size_duct(q/n, vmax, hs=hs, wmax=BR_W[k])
        if s: return (n, *s)
def pipe_tree(z, src, need, ban=None):
    """shortest pipe routes from src nodes to rooms: need = {room id: (chw, hhw, cond)} -> {(a, b): [..sums..]}, parents, distance"""
    g = R.net(z); tap = g.graph['tap']; dist, P = nx.multi_source_dijkstra(g, set(src), weight=(lambda a, b, e: None if ban and frozenset((a, b)) in ban else e['length'])); E = collections.defaultdict(lambda: np.zeros(3)); par = {}
    for r, v in need.items():
        n = tap.get(r)
        if n is None or n not in P: continue
        for a, b in zip(P[n], P[n][1:]): E[(a, b)] += v; par[b] = a
    return dict(E), par, dist
def hydronic(z, E, par, tap, need):
    """sizes every pipe; pressure drop of the worst circuit, flow and return, fittings 40 %"""
    out = {}
    for e, (c, h, w) in E.items(): out[e] = N(L=math.dist(*e), chw=c, hhw=h, cond=w, sc=size_pipe(c) if c > 1e-6 else None, sh=size_pipe(h) if h > 1e-6 else None, main='')
    worst = {'sc': (0, None), 'sh': (0, None)}
    for r in need:
        n = tap.get(r)
        for k in worst:
            p = 0; m = n
            while m in par: e = out[(par[m], m)]; p += e[k][2]*e.L*2*1.4 if e[k] else 0; m = par[m]
            if p > worst[k][0]: worst[k] = (p, r)
    return out, worst
def used(sc, sh):
    """width of chilled water flow and return and heating water flow and return, side by side, m"""
    return (2*(PIPE_OD[sc[0]]+2*ins_c(sc[0])) if sc else 0.)+(2*(PIPE_OD[sh[0]]+.04) if sh else 0.)
ins_c = lambda n: .010 if n == 'DN200' else INS_P      # chilled water insulation, m. A DN200 keeps to the layer of 240 only with 10 mm: its surface is then 17 degC, over the dew point of 11 degC
LANE_PIPE, UNDER = .38, .24                           # m: width of the wet lane left to M (u -1.28 to -.90), height of the layer 2.80 to 3.04 under the return main
def lane_cap(sh):
    """most chilled water, L/s, that fits the lane beside a heating pair"""
    return .999*B.PIPE_V[1]*math.pi*159.3**2/4e3      # a DN150 pair under the return main; a larger pipe is only let through at BIG_AT
BIG_AT = (-30.1, -5.8, 201.4)                         # deck 24, x from and to, y: the corridor from the port chillers to the wet riser takes a DN200 pair
def hyd_two(z, chw_src, hhw_src, need):
    """chilled water from one set of places, heating water from another, in the same lanes"""
    tap = R.net(z).graph['tap']; ch = lambda f: {k: np.array(f(v)) for k, v in need.items()}; E1, p1, _ = pipe_tree(z, chw_src, ch(lambda v: (v[0], 0., 0.))); E2, p2, _ = pipe_tree(z, hhw_src, ch(lambda v: (0., v[1], v[2]))); E = {}
    for (a, b), v in E1.items():
        if v[0] > 1e-9: E[(a, b)] = v
    for (a, b), v in E2.items(): k = (a, b) if (a, b) in E else (b, a) if (b, a) in E else (a, b); E[k] = E.get(k, 0.)+v
    out, w1 = hydronic(z, E, {b: a for b, a in p1.items() if (a, b) in E and E[(a, b)][0] > 0}, tap, need); worst = dict(w1); worst['sh'] = (0, None)
    for i in need:
        p = 0; m = tap.get(i)
        while m in p2: e = out.get((p2[m], m)) or out.get((m, p2[m])); p += e.sh[2]*e.L*2.8 if e and e.sh else 0; m = p2[m]
        if p > worst['sh'][0]: worst['sh'] = (p, i)
    return out, worst
def grid_flow(z, src, cap, demand, width):
    """least-length flow of chilled water from several chiller rooms to all takers inside the pipe lanes. src = {node: L/s it can give}, width = {frozenset(edge): most L/s} -> {(a, b): L/s} or None"""
    g = R.net(z); F = nx.DiGraph(); K_ = 1000; tot = sum(int(round(v*K_)) for v in demand.values())
    for a, b, d in g.edges(data=True): c = int(width.get(frozenset((a, b)), cap)*K_); w = int(d['length']*10)+1+(60 if bulk_cross(z, a, b) else 0); F.add_edge(a, b, capacity=c, weight=w); F.add_edge(b, a, capacity=c, weight=w)
    for n, v in demand.items(): F.nodes[n]['demand'] = F.nodes[n].get('demand', 0)+int(round(v*K_))
    F.add_node('S', demand=-tot)
    for n, v in src.items(): F.add_edge('S', n, capacity=int(v*K_), weight=0)
    try: f = nx.min_cost_flow(F)
    except nx.NetworkXUnfeasible: return None
    return {(a, b): v/K_ for a in f if a != 'S' for b, v in f[a].items() if v > 5}
def pump(tag, name, q, dp, n_duty, n_stand, room, ess='essential', side=None):
    """q L/s and dp kPa of one pump"""
    kw = q*dp/1000/PUMP_EFF; return N(tag=tag, name=name, q=q, dp=dp, kw=kw, motor=motor(kw), duty=n_duty, stand=n_stand, room=room, ess=ess, side=side)
@functools.lru_cache(None)
def design(fresh=False):
    load(); M = build(); f = f'{HERE}/.mechp.pkl'; key = hashlib.sha1(open(__file__, 'rb').read()+open(MM.__file__, 'rb').read()+open(CO.__file__, 'rb').read()+open(FU.__file__, 'rb').read()+open(BG.__file__, 'rb').read()+repr((HALLS, BG.SP, BG.NA, BG.TK, HX, FO, CO.CS, FAB_A, FAB_B, FU.heat_list())).encode()+basis_text()+plan_text()).hexdigest()
    if os.path.exists(f) and not fresh:
        k, D = pickle.load(open(f, 'rb'))
        if k == key: return D
    D = _design(M); pickle.dump((key, D), open(f, 'wb')); return D
def _design(M):
    D = Sys(); D.M = M; D.rooms = M.rooms; D.units = []; D.edges = []; D.ties = []; D.bids = []; byid = {r.id: r for d in DK.values() for r in d.rooms}; D.byid = byid
    # ------------------------------------------------ air units and their ducts
    for z, nm, src, ids, add, res, DV, need, x in M.air:
        L = {i: M.rooms[i] for i in ids}
        if not src:                                                     # hangar deck: one unit on a platform over the Ready room
            U = [N(room='38PLAT', z=z, served=list(ids), outs=[], extra=False)]
        else:
            back = {v: [k for k in add if add[k] == v] for v in add.values()}; U = [N(room=s, z=z, served=[j for i in res['served'][s] for j in back.get(i, []) + ([i] if i in L else [])], outs=res['outlets'][s], extra=not byid[s].type == AHR, via=res['via'].get(s, [])) for s in src]
            for u in U: u.served = sorted(set(u.served))
            for u in U:                                                     # transfer air stays inside the zone of one air unit: supply = return + exhaust for every unit
                rr = [L[j] for j in u.served]; dlt = sum(r.tin-r.tout for r in rr)
                if dlt > 0: w = [r for r in rr if r.ret > 1]; t = sum(r.ret for r in w); assert t > dlt, (u.room, 'no return air to turn into transfer air'); [(setattr(r, 'tout', r.tout+dlt*r.ret/t), setattr(r, 'ret', r.ret*(1-dlt/t))) for r in w]
                elif dlt < 0:                                               # more return: first from rooms on mains that are not full, then from the nearest
                    t_ = R.net(z).graph['tap']; ld = {}
                    for (a_, b_), v_ in res['edges'].items(): k_ = lane2(sum(q.ret for q in v_), sum(q.exh for q in v_)); [ld.__setitem__(q.id, max(ld.get(q.id, 0), k_)) for q in v_]
                    far = lambda r: (round(ld.get(r.id, 0), 1), min([math.dist(t_.get(r.id, (0, 0)), n) for n in u.outs] or [0])); d_ = -dlt
                    for r in sorted((r for r in rr if r.tout > 1e-6), key=far): k_ = min(d_, r.tout); r.tout -= k_; r.ret += k_; d_ -= k_
        d = DK[z].no
        for i, u in enumerate(U):
            k = i+1+sum(v.deck == d for v in D.units); u.deck = d; u.tag = f'DOAS-{d:02d}-{k}'; u.part = nm; u.x = x; rr = [L[j] for j in u.served]; u.norm = sum(r.s for r in rr); u.q = max(sup_need(rr), u.norm); u.exh = sum(r.exh for r in rr); u.tout = sum(r.tout for r in rr); u.tin = sum(r.tin for r in rr); u.ret = sum(r.ret for r in rr); u.people = min(B.PEAK_ABOARD, sum(r.people for r in rr)); u.lat = sum(r.lat for r in rr)*u.people/max(1, sum(r.people for r in rr))/1000; u.qmin = sum(max(r.qmin, r.exh*x if r.exh else 0) for r in rr)
            for j in u.served: L[j].unit_air = u.tag
        # edges
        if src:
            who = {}; own = {s: u for s, u in zip(src, U)}; par = res['par']
            def top(n):
                while par[n] is not None: n = par[n]
                return res['root'][n]
            for (a, b), rr in res['edges'].items():
                R3 = [q for i_ in dict.fromkeys(r.id for r in rr) for q in ([L[j] for j in back.get(i_, []) if j != i_]+([L[i_]] if i_ in L else []))]; qs = sup_need(R3); qr = sum(r.ret for r in R3); qe = sum(r.exh for r in R3); s = sup_main(qs); rt, ex = split_ret(qr, qe); D.edges.append(N(z=z, a=a, b=b, L=math.dist(a, b), unit=own[top(b)].tag, qs=qs, qr=qr, qe=qe, qn=sum(r.s for r in R3), s=s, r=rt, e=ex, n=len(R3)))
            # tie dampers where two units meet
            g = R.net(z); used = {frozenset(e) for e in res['edges']}; seen = set()
            for a, b in g.edges:
                if a in par and b in par and frozenset((a, b)) not in used and par.get(a) != b and par.get(b) != a:
                    ta, tb = top(a), top(b)
                    if ta != tb: D.ties.append(N(z=z, a=a, b=b, u=(own[ta].tag, own[tb].tag), L=math.dist(a, b)))
        D.units += U
    cnt = collections.Counter()
    for t in D.ties: d = DK[t.z].no; cnt[d] += 1; t.tag = f'TD-{d:02d}-{cnt[d]}'
    # the bow rooms of deck 36: a small tree of its own from the slab opening, fed by the unit of deck 35 that serves it
    g = R.net(-52); tp = g.graph['tap']; ids = [i for i in bow36() if i in M.rooms]; cc = nx.node_connected_component(g, tp[ids[0]]); assert all(tp[i] in cc for i in ids); tp['36DROP'] = d36 = min(cc, key=lambda n: math.dist(n, (0, 250.1))); own_ = next(u for u in D.units if ids[0] in u.served); assert all(i in own_.served for i in ids)
    par = {}; T_ = collections.defaultdict(list); P_ = nx.single_source_dijkstra_path(g, d36, weight='length'); D.drop36 = N(unit=own_.tag, ids=ids, at=d36, top=R.net(-48).graph['tap']['35DROP'], s=sup_need([M.rooms[i] for i in ids]), r=sum(M.rooms[i].ret for i in ids), e=sum(M.rooms[i].exh for i in ids))
    for i in ids: [T_[e].append(M.rooms[i]) for e in zip(P_[tp[i]], P_[tp[i]][1:])]
    for (a, b), rr in T_.items(): qs = sup_need(rr); qr = sum(r.ret for r in rr); qe = sum(r.exh for r in rr); rt, ex = split_ret(qr, qe); D.edges.append(N(z=-52, a=a, b=b, L=math.dist(a, b), unit=own_.tag, qs=qs, qr=qr, qe=qe, qn=sum(r.s for r in rr), s=sup_main(qs), r=rt, e=ex, n=len(rr)))
    D.fuel = FU.size(M, D); D.halls = big_halls(); D.cold = CO.size(); CO.smoke(D.cold, D.halls[0]); D.taps = [t for h in D.halls if not h.own for t in BG.taps(h)]+[D.cold]; g_ = {h.k: h for h in D.halls}; D.nac = BG.nac_plant(g_['NAC']); D.corr = BG.corridors(); D.shaft_d = next(d for d in (.2, .25, .315, .4) if (g_['ENH'].prim+g_['PLT'].prim+sum(c.q for c in D.corr if c.no in (15, 30)))/1000/(math.pi/4*d*d) <= 6.)+.026; D.garden = Gd = garden(); u = min((u for u in D.units if u.z == 0), key=lambda u: byid[u.room].c.distance(Point(0, 262))); Gd.unit = u.tag; u.q += Gd.prim; u.norm += Gd.prim; u.ret += Gd.prim; u.qmin += .3*Gd.prim; u.people = min(B.PEAK_ABOARD, u.people+Gd.people); u.lat += Gd.people*B.PERSON_L/1000; u.garden = Gd.prim; D.lobby = Lb = lobby29()
    if Lb: u = min((u for u in D.units if u.z == -4), key=lambda u: byid[u.room].c.distance(Point(0, 201.4))); Lb.unit = u.tag; u.q += Lb.q; u.norm += Lb.q; u.ret += Lb.q
    for c in D.corr: u = min((u for u in D.units if u.z == c.src and u.part == c.part), key=lambda u: byid[u.room].c.distance(Point(c.at))); c.unit = u.tag; u.q += c.q; u.norm += c.q; u.ret += c.q
    for h in D.taps+[h for h in D.halls if h.own]:
        u = min((u for u in D.units if u.z == (h.z if h.part == 'fwd' else 68) and u.part == h.part), key=lambda u: byid[u.room].c.distance(Point(h.at))); h.unit = u.tag; u.q += h.prim; u.norm += h.prim; u.ret += h.prim; u.people = min(B.PEAK_ABOARD, u.people+h.people*h.n); u.lat += h.n*h.people*B.PERSON_L/1000
    for h in D.halls: h.unit = h.get('unit') or next(v.unit for v in D.taps if v.k == h.k)
    gal = next(r for r in M.rooms.values() if r.kx); w_ = w_of(24., 50.); D.kxu = kx = N(tag='KXU-12-1', room='12TC28', galley=gal.id, q=gal.kx, exh=gal.exh_all, sp=5*math.ceil((90+120+300+250+130+60+40)*1.05/5)); kx.kw = kx.exh/1000*kx.sp/FAN_EFF/1000; kx.motor = motor(kx.kw); kx.cool = RHO*kx.q/1000*(h_of(26., w_)-h_of(T_OFF, W_SUP)); kx.chw = kx.cool/KW_CHW; kx.cond = RHO*kx.q/1000*(w_-W_SUP)*3.6
    # pressure drops
    E = {(e.z, e.b): e for e in D.edges}; tap = {z: R.net(z).graph['tap'] for z in DK}; D.path = {}
    for u in D.units:
        w = {'s': (0, None, 0), 'r': (0, None, 0), 'e': (0, None, 0)}
        for i in u.served:
            r = M.rooms[i]; n = tap[u.z].get(i)
            if u.z == 80 and r.deck == 1: n = tap[80]['03TV01']
            low = u.z == -48 and r.deck == 36; zz = -52 if low else u.z
            if low: n = tap[-52][i]
            if u.room == '38PLAT' or n is None: continue
            ps = pr = pe = 0; ln = 0; m = n; last = None
            while (zz, m) in E or (low and zz == -52):
                if (zz, m) not in E: zz = -48; m = tap[-48]['35DROP']; last = None; continue
                e = E[(zz, m)]; ln += e.L; k = FIT['split']*(sum(1 for q in D.edges if q.z == zz and q.a == e.a) > 1)+(FIT['turn'] if last is not None and ang(e.a, e.b, last) > 20 else 0)
                for nm_, sz in (('s', e.s), ('r', e.r), ('e', e.e)):
                    if sz: v = sz[3]*e.L+k*RHO/2*sz[2]**2; ps += v if nm_ == 's' else 0; pr += v if nm_ == 'r' else 0; pe += v if nm_ == 'e' else 0
                last = e.b; m = e.a
            ex = 8. if r.deck != d_no(u.z) else 0.; far = 0
            if ex: far = 1.; b_ = 4. if low else 14.; ps += .8*b_; pr += .8*b_; ln += b_
            r.run = ln; D.path[i] = (ps, pr, pe, ln)
            if ps > w['s'][0]: w['s'] = (ps, i, ln)
            if pr > w['r'][0] and r.ret > 1: w['r'] = (pr, i, ln)
            if pe > w['e'][0] and r.exh > 1: w['e'] = (pe, i, ln)
        if u.room == '38PLAT': w = {'s': (52*.8+30, '38HC03', 52), 'r': (52*.8+20, '38HS01', 52), 'e': (46*.8+25, '38HC03', 46)}
        u.worst = w; pv = .6*B.DUCT_V['branch']**2; u.ext_s = w['s'][0]+FIT['take']*pv+FIT['vav']+FIT['fsd']*2+FIT['term']+30; u.ext_r = w['r'][0]+FIT['take']*pv+FIT['fsd']*2+15; u.ext_e = w['e'][0]+FIT['take']*pv+FIT['fsd']*2+30
        u.sp_s = 5*math.ceil((u.ext_s+sum(v for _, v in SF_IN))*1.05/5); u.sp_r = 5*math.ceil((u.ext_r+sum(v for _, v in RF_IN))*1.05/5); u.sp_e = 5*math.ceil((u.ext_e+sum(v for _, v in EF_IN))*1.05/5)
        # air states. Mixed = return and cleaned exhaust; the room latent brings it from W_SUP up
        u.crop = sum(M.rooms[i].ret for i in u.served if M.rooms[i].unit == 'CAU')/max(u.ret+u.exh, 1); w_r = W_ROOM+u.crop*(max([M.rooms[i].w_room for i in u.served if M.rooms[i].unit == 'CAU'], default=W_ROOM)-W_ROOM); w_m = min(w_r, W_SUP+u.lat/(3.01*u.q/1000)+u.crop*(w_r-W_SUP)); u.t_mix = B.T_DB[1]+(u.ret/max(1, u.ret+u.exh)*u.sp_r+u.exh/max(1, u.ret+u.exh)*u.sp_e)/FAN_EFF/(RC*1000); u.w_mix = w_r; u.w_bal = w_m; u.h_mix = h_of(u.t_mix, w_r); u.h_off = h_of(T_OFF, W_SUP); m_ = RHO*u.q/1000; u.cool = m_*(u.h_mix-u.h_off); u.cool_s = m_*(CP+1.86*w_r/1000)*(u.t_mix-T_OFF); u.cond = m_*(w_r-W_SUP)*3.6; u.t_sup = T_OFF+u.sp_s/FAN_EFF/(RC*1000); u.heat = RC*u.q*max(0, T_HEAT-T_OFF)/1000; u.chw = u.cool/KW_CHW; u.hhw = u.heat/KW_HHW; u.cond_n = 1.2*u.q/1000*(w_m-W_SUP)*3.6
        k_s, k_r, k_e = u.q/1000*u.sp_s/FAN_EFF/1000, max(u.ret, 1)/1000*u.sp_r/FAN_EFF/1000*u.q/u.norm, u.exh/1000*u.sp_e/FAN_EFF/1000; u.kw_s, u.kw_r, u.kw_e = k_s, k_r, k_e; u.m_s = motor(k_s/(FANS_N-1)); u.m_r = motor(k_r); u.m_e = motor(k_e) if u.exh else 0
        # scrubber: side stream that takes out what the people make
        co2 = u.people*CO2_LS; u.co2 = co2; c_ret = CO2_SUP+co2*1e6/u.q; u.c_ret = c_ret; u.q_scr = 10*math.ceil(max(co2/(SCRUB_EFF*c_ret*1e-6), 50)/10); u.kg_co2 = u.people*B.CO2_PERSON; u.sorb = 5*math.ceil(max(u.kg_co2, 5)/24*CYCLE/SORB_CAP/5); u.kw_c = u.q_scr/1000*SCRUB_DP/FAN_EFF/1000; u.m_c = motor(u.kw_c)
        # casing: coil face at COIL_V, 1.10 high; two decks, supply train below and return and exhaust above
        u.W = round(max(1.3, u.q/1000/COIL_V/1.10+.25)/.05)*.05; u.H = 2.90; u.L = 6.0 if u.q > 2200 else 5.4; u.scr = (round(max(1.4, 1.0+u.q_scr/1000*.9)/.05)*.05, 1.2, 2.3); u.face = u.q/1000/((u.W-.25)*1.10); u.mass = 420+u.q*.55; u.narrow = False
        if u.room in D.byid and D.byid[u.room].fp.area/max(D.byid[u.room].fp.bounds[2]-D.byid[u.room].fp.bounds[0], D.byid[u.room].fp.bounds[3]-D.byid[u.room].fp.bounds[1]) < 2.4: u.narrow = True; u.W = 1.10; u.H = 3.40; u.scr = (u.scr[0]*1.2, 1.0, 2.3); u.face = u.q/1000/((u.W-.25)*1.35)    # a room only 2.1 m wide: higher and narrower unit, sections come out to the end
    # ------------------------------------------------ water: every deck from its riser
    pf = {}; wet = lambda z, part: next((r.id for r in DK[z].rooms if r.type == ('Wet riser' if part == 'fwd' else 'Aft riser')), None) if z in DK else None
    B36 = bow36(); D.bow36 = B36; tap0 = R.net(0).graph['tap']; nr = lambda x: min(R.net(0).nodes, key=lambda n: math.dist(n, (x, 201.4)))
    for t, x in (('PS-1', 49.), ('PS-2', -49.)): tap0[t] = nr(x)
    D.hyd = {}; D.riser = {'fwd': collections.OrderedDict(), 'aft': collections.OrderedDict()}
    coils = collections.defaultdict(lambda: np.zeros(3))
    for r in M.rooms.values(): coils[r.id] += (r.chw, r.hhw, r.cond)
    for u in D.units: coils[u.room] += (u.chw, u.hhw, u.cond)
    coils[D.kxu.room] += (D.kxu.chw, 0, D.kxu.cond)
    gn = R._r(min(R.net(0).nodes, key=lambda n: math.dist(n, (0, 262)))); tap[0]['GARDEN'] = gn; coils['GARDEN'] = np.array((Gd.chw, Gd.hhw, Gd.cond))
    D.coils = {k: tuple(v) for k, v in coils.items()}
    if D.lobby: tap[-4]['LOBBY29'] = min(R.net(-4).nodes, key=lambda n: math.dist(n, (0, 201.4))); coils['LOBBY29'] = np.array((D.lobby.chw, 0., D.lobby.cond))
    for h in D.taps: n0 = [n for n in R.net(h.z).nodes if (n[1] < -200) == (h.part == 'aft')]; tap[h.z][h.tapkey] = min(n0, key=lambda n: math.dist(n, h.at)); coils[h.tapkey] = np.array((h.chw, 0., h.cond))
    for c in D.corr: n0 = [n for n in R.net(c.src).nodes if (n[1] < -200) == (c.part == 'aft')]; tap[c.src][c.tapkey] = min(n0, key=lambda n: math.dist(n, c.at)); coils[c.tapkey] = np.array((c.chw, 0., 0.))
    for z in sorted(DK, reverse=True):
        for part in ('fwd', 'aft'):
            ids = [r.id for r in DK[z].rooms if (R.AREA_OF(r) == 'fwd') == (part == 'fwd')]
            if not ids: continue
            need = {i: coils[i] for i in ids if sum(coils[i]) > 0}
            if (z, part) == (0, 'fwd'): need['GARDEN'] = coils['GARDEN']
            for h in D.taps:
                if (z, part) == (h.z, h.part): need[h.tapkey] = coils[h.tapkey]
            if (z, part) == (-4, 'fwd') and D.lobby: need['LOBBY29'] = coils['LOBBY29']
            for c in D.corr:
                if (z, part) == (c.src, c.part): need[c.tapkey] = coils[c.tapkey]
            if z == -60: need['38PLAT'] = coils['38PLAT']
            c36 = [i for i in ids if z == -52 and i in B36]
            if z == -48: need['35DROP'] = sum(coils[i] for i in B36)
            src = wet(z, part) if z in (88,) or z > -60 else None; tot = sum(need[i] for i in need if i not in c36)
            D.riser[part][z] = N(chw=tot[0], hhw=tot[1], cond=tot[2])
            if z == 88: node = [tap[z][ids[0]]]
            elif z == -60: node = []
            else: node = [tap[z][src]]
            if (z, part) == (0, 'fwd'): out, worst = hyd_two(z, [tap[0]['PS-1'], tap[0]['PS-2']], node, need); D.hyd[(z, part)] = N(edges=out, worst=worst, src=[*node, tap[0]['PS-1'], tap[0]['PS-2']], need=need, tot=tot); continue
            ban = {frozenset((node[0], min(R.net(z)[node[0]], key=lambda n: n[0])))} if (z, part) == (-4, 'fwd') else None          # heating leaves the riser on the starboard side only, so the port lane is free for the chilled water main
            Ed, par, dist = pipe_tree(z, node, {k: v for k, v in need.items() if k not in c36}, ban) if node else ({}, {}, {}); 
            if c36: E2, p2, _ = pipe_tree(z, [tap[z]['36DROP']], {k: need[k] for k in c36}); Ed.update(E2); par.update(p2)
            out, worst = hydronic(z, Ed, par, tap[z], need); D.hyd[(z, part)] = N(edges=out, worst=worst, src=node, need=need, tot=tot)
    # ------------------------------------------------ block loads and plants
    D.plant = {}
    for part in ('fwd', 'aft'):
        rr = [r for r in M.rooms.values() if ('fwd' if r.id not in {q.id for z in DK for q in DK[z].rooms if R.AREA_OF(q) == 'aft'} else 'aft') == part]; us = [u for u in D.units if u.part == part]; q = N(part=part); T_ = B.TYPES
        q.people = min(B.PEAK_ABOARD, sum(r.people for r in rr)); r2 = [r for r in rr if r.unit != 'CAU']; q.crop = sum(r.cool for r in rr if r.unit == 'CAU'); q.crop_n = sum(r.unit == 'CAU' for r in rr); q.eq = sum(r.area*(T_[r.type]['equip']+T_[r.type]['light']) for r in r2)/1000; glass = sum(r.sens-r.people*B.PERSON_S-r.clean_kw*1000-r.plate for r in r2)/1000-q.eq; q.glass = max(0, glass); q.fans = (D.kxu.kw if part == 'fwd' else 0)+sum(r.fan_kw*r.duty+r.clean_kw for r in r2)+sum(u.kw_s+u.kw_r+u.kw_e+u.kw_c for u in us)
        q.conn = sum(r.cool for r in rr)+sum(u.cool for u in us)+(D.kxu.cool if part == 'fwd' else 0)
        q.rows = [('Equipment and lights, connected %.0f kW x %.2f' % (q.eq, DIV_EQ), q.eq*DIV_EQ), ('Sun through windows, connected %.0f kW x %.2f' % (q.glass, DIV_SUN), q.glass*DIV_SUN), ('People, %d at %.0f W' % (q.people, B.PERSON_S+B.PERSON_L), q.people*(B.PERSON_S+B.PERSON_L)/1000), ('Fans of units and rooms', q.fans)]
        if part == 'fwd': q.rows.append(('Garden: panels and lamps, fans, people, dehumidifying reheat', Gd.cool)); q.conn += Gd.cool; q.rows.append((f'Crop halls: {q.crop_n} halls, two thirds of the lamps on at once, with their fans', q.crop*MM.LIT))
        for h in D.taps:
            if h.part == part: q.rows.append((h.name+', allowance', h.cool)); q.conn += h.cool
        if part == 'fwd' and D.lobby: q.rows.append(('Lift lobby of deck 29', D.lobby.cool)); q.conn += D.lobby.cool
        q.plates = (sum(r.plate for r in rr)/1000, CORR_M2[part]*MM.PLATE/1000, sum(h.plate for h in D.halls if h.part == part and h.k != 'NAC'), sum(h.plate for h in D.halls if h.part == part and h.k == 'NAC'))      # kW of the field plates: rooms, corridors, halls, nacelle halls
        if part == 'fwd': q.rows.append((f'Field plates, {MM.PLATE:g} W/m2: rooms and corridors; halls are in their rows', sum(q.plates[:2])))      # corridors have no coils of their own: not in q.conn
        cc = sum(c.cool for c in D.corr if c.part == part); q.rows.append(('Corridors without rooms', cc)); q.conn += cc
        q.sub = sum(v for _, v in q.rows); q.pumps = .035*q.sub; q.rows.append(('Chilled water pumps, 3.5 %', q.pumps)); q.block = q.sub+q.pumps; q.loss = sum(r.loss for r in rr)/1000
        q.heat = (Gd.reheat if part == 'fwd' else 0)+q.loss+sum(u.q for u in us)/1000*RC*(T_HEAT-T_OFF)*.35+sum(RC*r.s*(B.T_DB[0]-T_HEAT) for r in rr)/1000    # third term: DOAS reheat is needed only while the block runs at part load
        n = 5 if part == 'fwd' else 3; size = 50*math.ceil(max(q.block*(1. if part == 'fwd' else 1.10), 0. if part == 'fwd' else q.block+4*87.)/n/50); q.n_ch = n; q.ch_kw = size; te, tc = 4+273.15, 47+273.15; q.cop = .60*te/(tc-te); q.comp = size/q.cop; q.ext = FAB_A if part == 'fwd' else D.fuel.gen_water; q.ext_nm = ('fabrication hall', 'FWP') if part == 'fwd' else ('generator oil coolers', 'GCP'); q.own = 2*D.nac.rej if part == 'aft' else 0.; q.rej = q.block*(1+1/q.cop)+q.ext+q.own; q.te, q.tc = te, tc; q.chw = q.block/KW_CHW; q.ch_chw = size/KW_CHW; q.rooms = CHILLERS_F if part == 'fwd' else CHILLERS_A
        # heat recovery heat pumps for the heating water, evaporator in the chilled water return
        q.hp_n = 2; q.hp_kw = 25*math.ceil(q.heat/2/25); tch = 52+273.15; q.hp_cop = .60*tch/(tch-te); q.hp_ev = q.hp_kw*(1-1/q.hp_cop); q.hp_comp = q.hp_kw/q.hp_cop; q.hhw = q.heat/KW_HHW
        # condenser water and radiators
        q.cw_t = (45., 38.); q.cw = size*(1+1/q.cop)/KW_CW; q.cw_all = q.rej/KW_CW; q.nh3_t = (42., 35.); q.nh3 = q.rej/KW_NH3
        tm = 273.15+sum(q.nh3_t)/2-1.5; q.t_rad = tm; q.eps, q.eta, q.alpha, q.view = .88, .93, .15, .95; q.emit = q.eps*q.eta*SIG*tm**4*q.view; q.absorb = q.alpha*1361.*.95*q.eta; q.back = q.eps*q.eta*SIG*250**4*(1-q.view); q.dark = q.emit-q.back; q.sun = q.dark-q.absorb; q.area = q.rej*1000*1.10/(q.dark+q.sun); q.bank_w = 90.; q.pan_gap = .3; q.pan_n = 12; q.pan_l = math.ceil(q.area/q.bank_w/q.pan_n*2)/2; q.a_bank = q.bank_w*q.pan_n*q.pan_l; y1, sg = (134., -1) if part == 'fwd' else (-176., 1); q.y1, q.ysg = y1, sg; q.span = tuple(sorted((y1, y1+sg*q.pan_n*(q.pan_l+q.pan_gap))))
        # risers
        z_src = -4 if part == 'fwd' else 72; z_h = 40 if part == 'fwd' else 72; rc = {z: (0. if part == 'fwd' and z in (0, -4) else D.riser[part][z].chw) for z in D.riser[part]}; q.zs = z_src; f = q.block/q.conn; q.f = f; q.risers = []; zs = [z for z in D.riser[part] if z != 40 or part == 'aft']; lv = sorted(D.riser[part], reverse=True); q.div = f
        for a, b in zip(lv, lv[1:]):
            z_hi, z_lo = a, b; up_ = z_lo >= z_src if part == 'fwd' else None
            if part == 'fwd': tot = sum((rc[z] for z in lv if (z >= z_hi if z_lo >= z_src else z <= z_lo)), 0.); th = sum((D.riser[part][z].hhw for z in lv if (z >= z_hi if z_lo >= z_h else z <= z_lo)), 0.)
            else: tot = max(sum(D.riser[part][z].chw for z in lv)*f/2, 0)/f; th = sum(D.riser[part][z].hhw for z in lv)/2       # header between the decks of the reactor housing: half of the block can pass
            if part == 'aft' and z_lo < 60: tot = D.riser[part][z_lo].chw; th = D.riser[part][z_lo].hhw
            c = max(tot*f, tot if tot < 5 else 0); h = th*min(1, q.hhw/max(sum(D.riser[part][z].hhw for z in lv), 1e-6)*1.25); q.risers.append(N(hi=z_hi, lo=z_lo, chw=c, hhw=h, sc=size_pipe(c), sh=size_pipe(max(h, .05))))
        # mains. Forward: chiller rooms of deck 24 feed the lanes of that deck as a grid; the takers are its rooms, the wet riser and two short risers to deck 23. Every chiller is taken out in turn, each pipe is sized for its worst case. Aft: one pair per deck
        q.mains = []
        if part == 'fwd':
            z = -4; g = R.net(z); tp = g.graph['tap']; H = D.hyd[(z, part)]; ris = tp[wet(z, part)]; need = H.need; crop = {r.id for r in rr if r.unit == 'CAU'}|{h.tapkey for h in D.taps if h.part == part and h.z == -4}; hold = Gd.chw+sum(h.chw for h in D.taps if h.part == part and h.z == 0); c_ = sum(need[i][0] for i in need if i in crop); f2 = (q.chw-c_-hold)/(q.conn/KW_CHW-c_-hold); q.f2 = f2
            for v in H.edges.values():                                                              # heating pipe one size smaller, up to 450 Pa/m, where that leaves room for a DN150 chilled water pair
                if v.sh and v.sh[0] == 'DN100' and pipe_dp(v.hhw, 82.5)[0] <= B.PIPE_V[1] and pipe_dp(v.hhw, 82.5)[1] <= 450: v.sh = ('DN80', *map(float, pipe_dp(v.hhw, 82.5)))
            sh = {frozenset(e): v.sh for e, v in H.edges.items() if v.sh}
            def takers():
                t = collections.Counter()
                for i, v in need.items(): t[tp[i]] += v[0]*(1. if i in crop else f2)
                d23 = D.hyd[(0, part)]; own = lambda k: d23.edges and sum(e.chw for (a, b), e in d23.edges.items() if a == tap[0][k]) or 0.
                p1, p2 = own('PS-1'), own('PS-2'); all23 = D.riser[part][0].chw; w23 = (all23-hold)*f2+hold; q.ps = (w23*p1/(p1+p2), w23*p2/(p1+p2)); t[tp['24EN110']] += q.ps[0]; t[tp['24EN120']] += q.ps[1]; q.up = sum(v for z_, v in rc.items() if z_ > 0)*f2; q.down = sum(v for z_, v in rc.items() if z_ < -4)*f2; t[ris] += q.up+q.down; return t
            dem = takers(); q.kd = min(1., q.chw/sum(dem.values())); dem = {k: v*q.kd for k, v in dem.items()}; q.up *= q.kd; q.down *= q.kd; q.ps = tuple(v*q.kd for v in q.ps)       # least flows of small coils add 2 to 3 % that the block load does not have
            capm = lane_cap(None); wd = {frozenset(e): .999*B.PIPE_V[1]*math.pi*207.3**2/4e3 for e in g.edges if all(abs(p[1]-BIG_AT[2]) < .1 and BIG_AT[0] < p[0] < BIG_AT[1] for p in e)}; q.cases = []; env = {}
            for off in [None, *range(len(q.rooms))]:
                sr = collections.Counter(); [sr.__setitem__(tp[rm], sr[tp[rm]]+q.ch_chw) for i, rm in enumerate(q.rooms) if i != off]; fl = grid_flow(z, sr, capm, dem, wd); assert fl is not None, ('chilled water of deck 24 does not fit the lanes', off, [(round(v.hhw, 2), v.sh) for e, v in H.edges.items() if ris in e], (q.up, q.down, q.ps, q.block, q.crop, q.chw, q.ch_kw), dem[ris], sum(dem.values()), {k: round(wd.get(frozenset((ris, k)), capm)) for k in g[ris]}); q.cases.append(fl)
                for (a, b), v in fl.items(): k = frozenset((a, b)); env[k] = max(env.get(k, (0,)), (v, a, b))
            new = {}
            for k, (v, a, b) in env.items(): o = H.edges.get((a, b)) or H.edges.get((b, a)); new[(a, b)] = N(L=math.dist(a, b), chw=v, hhw=o.hhw if o else 0., cond=o.cond if o else 0., sc=size_pipe(v), sh=o.sh if o else None, main='')
            for (a, b), o in H.edges.items():
                if frozenset((a, b)) not in env and o.hhw > 1e-6: new[(a, b)] = N(o, chw=0., sc=None)
            H.edges = new; H.src = [tp[rm] for rm in q.rooms]+[ris]; sz = {frozenset(e): v for e, v in new.items()}; q.route = {}; wst = {}
            for fl in q.cases:                                                                  # longest way against friction from the chiller rooms to every taker, in every case
                T_c = nx.DiGraph(); [T_c.add_edge(a, b, dp=pipe_dp(v, next(d for n_, d, _ in PIPES if n_ == sz[frozenset((a, b))].sc[0]))[1]*math.dist(a, b)*2.8) for (a, b), v in fl.items()]; P_ = collections.defaultdict(float); up_ = {}
                for n_ in nx.topological_sort(T_c):
                    for m_ in T_c.successors(n_):
                        if P_[n_]+T_c[n_][m_]['dp'] > P_[m_]: P_[m_] = P_[n_]+T_c[n_][m_]['dp']; up_[m_] = n_
                for k, n_ in [('riser', ris), ('PS', tp['24EN110']), ('PS', tp['24EN120'])]+[(i, tp[i]) for i in need]:
                    if P_[n_] > wst.get(k, (0,))[0]:
                        w_ = [n_]
                        while w_[0] in up_: w_.insert(0, up_[w_[0]])
                        wst[k] = (P_[n_], w_)
            q.wst = wst; bad = max((i for i in need if i in wst), key=lambda i: wst[i][0]); H.worst['sc'] = (wst[bad][0], bad); w_ = wst['riser'][1]; rm = next((r_ for r_ in q.rooms if tp[r_] == w_[0]), q.rooms[0]); q.mains = [N(name='grid of deck 24', room=rm, z=z, path=w_)]; q.main_edges = [N(z=z, name='grid', a=a, b=b, L=e.L, n=1, q=e.chw, sc=e.sc, hq=0., sh=e.sh) for (a, b), e in new.items() if e.sc]
        else:
            me = {}
            for i, rm in enumerate(q.rooms):
                z = byid[rm].deck.z; g = R.net(z); tp = g.graph['tap']; q.mains.append(N(name='deck %d' % byid[rm].deck.no, room=rm, z=z, path=nx.shortest_path(g, tp[rm], tp[wet(z, part)], 'length')))
            for m in q.mains:
                for a, b in zip(m.path, m.path[1:]): me.setdefault((m.z, frozenset((a, b))), (a, b, q.ch_chw))
            q.main_edges = [N(z=k[0], name='main', a=v[0], b=v[1], L=math.dist(v[0], v[1]), n=1, q=v[2], sc=size_pipe(v[2]), hq=q.hhw/2 if byid[q.rooms[1]].deck.z <= k[0] else 0) for k, v in me.items()]
            for m in q.main_edges:
                H = D.hyd[(m.z, part)]; f_ = next((e for e in ((m.a, m.b), (m.b, m.a)) if e in H.edges), (m.a, m.b)); o = H.edges.get(f_); loc = o.hhw if o else 0.; hq = m.hq+loc; m.sh = size_pipe(hq) if hq > 1e-6 else None; m.hq = hq; H.edges[f_] = N(L=m.L, chw=m.q, hhw=hq, cond=0., sc=m.sc, sh=m.sh, main=m.name, loc=o.chw if o else 0.)
        # pump heads
        wt = lambda zs_: max(((D.hyd[k].worst['sc'][0], k) for k in D.hyd if k[1] == part and k[0] in zs_), default=(0, None)); wh = max((h.worst['sh'][0], k) for k, h in D.hyd.items() if k[1] == part); rh = max(sum(s.sh[2]*(s.hi-s.lo) for s in q.risers if s.lo >= z_h), sum(s.sh[2]*(s.hi-s.lo) for s in q.risers if s.hi <= z_h))*2*1.4; leg = lambda lo, hi: sum(s.sc[2]*(s.hi-s.lo) for s in q.risers if s.lo >= lo and s.hi <= hi)*2.8
        dp_m = lambda m: sum(next(e for e in q.main_edges if e.z == m.z and {e.a, e.b} == {a_, b_}).sc[2]*math.dist(a_, b_) for a_, b_ in zip(m.path, m.path[1:])); wm = max(q.mains, key=dp_m); q.main_L = sum(math.dist(a_, b_) for a_, b_ in zip(wm.path, wm.path[1:])); q.main_dp = dp_m(wm); fix = [('Coil', 30.), ('Control valve, pressure independent', 30.), ('Strainer, isolation, meter', 20.)]; ways = []; wr = lambda k: (D.hyd[k].worst['sc'][0]/1000, 'Deck %d, to %s' % (DK[k[0]].no, D.hyd[k].worst['sc'][1]))
        if part == 'fwd':
            m0 = q.wst['riser'][0]/1000; L0 = q.main_L
            for z in lv:
                k = (z, part)
                if k not in D.hyd or not D.hyd[k].edges: continue
                p, nm = wr(k)
                if z == -4: ways.append([(nm.replace('Deck 24, to', 'Grid of deck 24, worst crop hall or room:'), p)])
                elif z == 0: ways.append([('Grid of deck 24 to the short riser', q.wst.get('PS', (0,))[0]/1000), ('Short riser PS, 4 m', 2.), (nm, p)])
                else: ways.append([('Grid of deck 24 from %s to the wet riser, %.0f m x 2' % (wm.room, L0), m0), ('Wet riser, deck 24 to %d' % DK[z].no, leg(-4, z)/1000 if z > 0 else leg(z, -4)/1000), (nm, p)])
        else:
            for k in D.hyd:
                if k[1] == part and D.hyd[k].edges: p, nm = wr(k); ways.append([('Main %s from %s to the riser, %.0f m x 2' % (wm.name, wm.room, q.main_L), q.main_dp*2.8/1000), ('Riser', leg(60, 99)/1000 if k[0] > 60 else leg(-99, 99)/1000), (nm, p)])
        q.head = max(ways, key=lambda w: sum(v for _, v in w))+fix; q.head_kpa = 5*math.ceil(sum(v for _, v in q.head)*1.1/5); q.hhead_kpa = 5*math.ceil((max((m.sh[2] for m in q.main_edges if m.sh), default=0)*q.main_L*2.8/1000+rh/1000+wh[0]/1000+20+25+20)*1.1/5)
        # condenser water from the farthest chiller room to the exchangers beside the spine, and the ammonia loop
        far = max(q.rooms, key=lambda i: abs(byid[i].c.x)+abs(byid[i].c.y-y1)+abs(byid[i].deck.z)); r_ = byid[far]; q.cw_L = abs(r_.c.x)+abs(r_.c.y-y1)+max(0., abs(r_.deck.z)-36.); q.cw_sz = size_pipe(q.cw); q.cw_head = [(f'{q.cw_sz[0]} from {far} to the exchangers and back, 2 x {q.cw_L:.0f} m, fittings 40 %', 2*q.cw_L*1.4*q.cw_sz[2]*1.15/1000), ('Condenser', 45.), ('Exchanger IFHX', 50.), ('Mixing valve and strainer', 30.)]; q.cw_dp = 5*math.ceil(sum(v for _, v in q.cw_head)*1.1/5)
        q.nh3_n = math.ceil(q.nh3/2/(.95*B.PIPE_V[1]*math.pi*309.7**2/4e3)); q.nh3_sz = pipe_dp(q.nh3/2/q.nh3_n, 309.7, nu=2.1e-7); q.nh3_head = [(f'Headers, {q.nh3_n} x DN300 for each bank, 2 x {q.span[1]-q.span[0]:.0f} m, fittings 40 %', 2*(q.span[1]-q.span[0])*1.4*q.nh3_sz[1]*NH3_RHO/1000), ('Panel', 60.), ('Exchanger IFHX', 50.), ('Panel valves, bypass valve', 30.)]; q.nh3_dp = 5*math.ceil(sum(v for _, v in q.nh3_head)*1.1/5); q.pan_q = q.nh3/2/q.pan_n; q.pan_sz = size_pipe(q.pan_q); q.byp_sz = size_pipe(q.nh3*.3/2)
        a, b = q.rooms[:2]; d_ = q.rooms[-1]; k = 'F' if part == 'fwd' else 'A'; q.k = k; dk = lambda i: byid[i].deck.no; q.pumps_ = []
        for i, rm in enumerate(q.rooms):
            sd = 'AB'[i % 2]; q.pumps_ += [pump(f'PCHP-{dk(rm):02d}-{i+1}', 'Primary chilled water pump', q.ch_chw, 95., 1, 0, rm, side=sd), pump(f'CWP-{dk(rm):02d}-{i+1}', 'Condenser water pump', q.cw, q.cw_dp, 1, 0, rm, side=sd)]
        for i, rm in enumerate(q.rooms): q.pumps_.append(pump(f'SCHP-{dk(rm):02d}-{i+1}', 'Secondary chilled water pump', q.ch_chw, q.head_kpa, 1, 0, rm, side='AB'[i % 2]))
        ha, hb = (HP_ROOM, HP_ROOM) if part == 'fwd' else (a, b); q.hp_rooms = (ha, hb)
        for i, rm in enumerate((ha, hb)): q.pumps_ += [pump(f'HHWP-{dk(rm):02d}-{i+1}', 'Heating water pump', q.hhw, q.hhead_kpa, 1, 0, rm, side='AB'[i])]
        for i in range(3 if part == 'fwd' else 4): q.pumps_.append(pump(f'NH3P-{k}-{i+1}', 'Ammonia loop pump, outside the pressure hull', q.nh3/2 if part == 'fwd' else NH3_A[0], q.nh3_dp if part == 'fwd' else NH3_A[1], 1, 0, 'OUTSIDE', side='ABA'[i] if part == 'fwd' else 'AABB'[i]))
        q.ext_q = q.ext/KW_CW
        if part == 'fwd': q.pumps_ += [pump(f'{q.ext_nm[1]}-{dk(d_):02d}-{i+1}', 'Condenser water pump, '+q.ext_nm[0], q.ext_q, q.cw_dp, 1, 0, d_, side='AB'[i]) for i in range(2)]
        q.stand = {f'{q.ext_nm[1]}-{dk(d_):02d}-2', f'PCHP-{dk(d_):02d}-{n+1}', f'CWP-{dk(d_):02d}-{n+1}', f'SCHP-{dk(d_):02d}-{n+1}', f'HHWP-{dk(hb):02d}-2', f'NH3P-{k}-3'} if part == 'fwd' else {f'{q.ext_nm[1]}-{dk(d_):02d}-2', f'PCHP-{dk(d_):02d}-{n+1}', f'CWP-{dk(d_):02d}-{n+1}', f'SCHP-{dk(d_):02d}-{n+1}', f'HHWP-{dk(hb):02d}-2', f'NH3P-{k}-2', f'NH3P-{k}-4'}
        q.chs = [N(tag=f'CH-{dk(rm):02d}-{i+1}', room=rm, kw=size, comp=q.comp, side='AB'[i % 2], stand=i == n) for i, rm in enumerate(q.rooms)]; q.hps = [N(tag=f'HP-{dk(rm):02d}-{i+1}', room=rm, kw=q.hp_kw, comp=q.hp_comp, side='AB'[i % 2], stand=False) for i, rm in enumerate((ha, hb))]; q.ifhx = [N(tag=f'IFHX-{k}-{i+1}', kw=size*(1+1/q.cop), room='OUTSIDE', n=i) for i in range(n+1)]+([N(tag=f'IFHX-{k}-{n+2+i}', kw=q.ext+q.own, room='OUTSIDE', n=(n+5, n)[i]) for i in range(2)] if q.ext else [])
        D.plant[part] = q
    D.fin = CO.fin(D); FU.finish(D); D.inlets = BG.inlets(D)
    # bulkhead dampers, and the hydrogen extract of the battery rooms
    D.bhd = []; bn = collections.Counter()
    for e in sorted(D.edges, key=lambda e: (-e.z, e.a, e.b)):
        p = bulk_cross(e.z, e.a, e.b)
        if p: bn[e.z] += 1; [D.bhd.append(N(tag=f'BHD-{DK[e.z].no}-{bn[e.z]}{k_}', z=e.z, p=p, e=e, size=s_, unit=e.unit)) for k_, s_ in (('S', e.s), ('R', e.r), ('E', e.e)) if s_]
    D.h2 = []; H2N = collections.Counter()
    for r in sorted((r for r in M.rooms.values() if r.type == 'Battery room'), key=lambda r: r.id): H2N[r.deck] += 1; D.h2.append(N(tag=f'HXF-{r.deck}-{H2N[r.deck]}', room=r.id, deck=r.deck, q=r.exh, sp=450., kw=r.exh/1000*450/FAN_EFF/1000*1.3, motor=motor(r.exh/1000*450/FAN_EFF/1000*1.3), ach=r.exh*3.6/r.vol, vol=r.vol, h2=.01*r.exh*3.6))
    ext = FU.extracts(); more = lambda i, q: N(tag='', room=i, deck=M.rooms[i].deck, q=q, sp=450., kw=q/1000*450/FAN_EFF/1000*1.3, motor=motor(q/1000*450/FAN_EFF/1000*1.3), ach=q*3.6/M.rooms[i].vol, vol=M.rooms[i].vol, h2=.01*q*3.6)
    for x in D.h2:                                                           # batteries: as much as the electrical set asks for
        if ext.get(x.room, 0.) > x.q: x.update({k: v for k, v in more(x.room, ext[x.room]).items() if k != 'tag'})
    D.leak = FU.leak(); q_ = 50*math.ceil(D.leak*1000*FU.H2_MIX/(.25*FU.H2_LIM)/50)                    # fuel cell rooms: under 25 % of the lower limit at the stated leak
    for i in FU.FC_ROOMS: r = M.rooms[i]; H2N[r.deck] += 1; k_ = q_/1000*450/FAN_EFF/1000*1.3; D.h2.append(N(tag=f'HXF-{r.deck}-{H2N[r.deck]}', room=i, deck=r.deck, q=float(q_), sp=450., kw=k_, motor=motor(k_), ach=q_*3.6/r.vol, vol=r.vol, h2=.25*FU.H2_LIM*q_*3.6, use='fuel cell'))
    for i in sorted(set(ext)-{x.room for x in D.h2}): x = more(i, ext[i]); H2N[x.deck] += 1; x.tag = f'HXF-{x.deck:02d}-{H2N[x.deck]}'; D.h2.append(x)
    for x in D.h2: x.use = x.get('use', 'battery')
    # ------------------------------------------------ air revitalisation, per day
    A = N(); D.arev = A; A.co2 = B.PEAK_ABOARD*B.CO2_PERSON; A.o2 = B.PEAK_ABOARD*B.O2_PERSON; A.vol = sum(r.vol for r in M.rooms.values())+sum(d.hall.area*B.HALL_H for d in DK.values()); A.mass = A.vol*RHO; A.bay_vol = sum(r.vol for r in M.rooms.values() if r.type.startswith('Hangar bay')); A.leak = LEAK_FRAC*A.mass; A.leak_o2 = A.leak*.2314; A.leak_n2 = A.leak-A.leak_o2
    A.o2_make = A.o2+A.leak_o2; mw = dict(o2=31.998, h2o=18.015, h2=2.016, co2=44.009, ch4=16.043); A.h2o_in = A.o2_make*2*mw['h2o']/mw['o2']; A.h2 = A.o2_make*2*mw['h2']/mw['o2']; conv = .95; A.co2_red = min(A.co2, A.h2/(4*mw['h2'])*mw['co2']*conv); mol = A.co2_red/mw['co2']; A.h2_used = 4*mol*mw['h2']; A.h2_left = A.h2-A.h2_used; A.ch4 = mol*mw['ch4']; A.h2o_back = 2*mol*mw['h2o']; A.co2_left = A.co2-A.co2_red; A.h2o_net = A.h2o_in-A.h2o_back; A.kwh = A.o2_make*E_O2; A.lat = B.PEAK_ABOARD*B.PERSON_L*86.4/HFG            # kg/day of water breathed and sweated out
    A.n_oga = 3; A.oga = 10*math.ceil(A.o2_make/2/10); A.oga_kw = A.oga*E_O2/24; A.regen_kw = A.co2*REGEN/24; A.res_days = 30; A.o2_res = A.o2_make*7; A.n2_res = A.leak_n2*90+A.vol*.05*RHO*.75
    ap = [r for z in DK for r in DK[z].rooms if r.type == 'Air plant']; pick = lambda no: [r.id for r in ap if r.deck.no == no]; D.ap = {}
    use = {'OGA': [pick(7)[0], pick(9)[0], pick(11)[0]], 'SAB': [pick(7)[1], pick(9)[1], pick(11)[1]], 'GAS': [pick(7)[2], pick(8)[2], pick(10)[0], pick(13)[0]], 'TCC': [pick(8)[0], pick(8)[1], pick(9)[2]], 'CPR': [pick(7)[3], pick(9)[3]]}
    for k, v in use.items(): [D.ap.__setitem__(i, k) for i in v]
    [D.ap.setdefault(r.id, 'RES') for r in ap]
    return D
def d_no(z): return DK[z].no
def stairs():
    """{letter: (x, y, stops)} of every stair, read as text from CORES of source/corridors.py, because that file needs the modules of the modeller. geom.CORES does not have the new stairs yet"""
    import ast, re; src = open(os.path.join(FU.HERE, '..', 'source', 'corridors.py')).read(); ns = {}
    for q in ast.parse(src).body:
        if isinstance(q, ast.Assign) and 'CORES' not in ns:
            try: exec(compile(ast.Module([q], []), 'corridors', 'exec'), ns)
            except NameError: pass                    # a name of the modeller's own modules
    o = {}
    for n, c in ns['CORES'].items(): k = c.get('label', 'STAIRS R').split()[-1]; assert k not in o, k; o[k] = (c['stair'], c['y'], sorted(c['stops'], reverse=True))
    return o
def stair_fans(D):
    """one pressure fan per stair, letters as on the A sheets: gaps of the shut doors plus one open door at 0.75 m/s. The fan stands on the highest deck of the stair, or on the nearest deck above or below that has a room within 30 m"""
    o = []; leak = .6*.02*2*math.sqrt(2*25/1.2)*1000; H_ = sorted((z for z in DK if DK[z].rooms), reverse=True)
    for k, (x, y, zs) in stairs().items():
        top = 80 if max(zs) == 88 else max(zs); near_ = lambda v: min(r.fp.distance(Point(x, y-2.6)) for r in DK[v].rooms) < 30; z = next(v for v in sorted(H_, key=lambda v: (abs(v-top), v not in zs)) if near_(v))
        c = [r for r in DK[z].rooms if r.type in (*MM.VIA_OK, AHR, 'Wet riser', 'Cleaners room', 'Hangar corridor')] or DK[z].rooms; r = min(c, key=lambda r: r.fp.distance(Point(x, y-2.6))); q = len(zs)*leak+1.10*2.15*.75*1000; kw = q/1000*400/FAN_EFF/1000; o.append(N(tag='SPF-'+k, stair=k, z=z, room=r.id, deck=DK[z].no, n=len(zs), q=q, sp=400., kw=kw, motor=motor(kw), top=DK[max(zs)].no if max(zs) in DK else None, low=DK[min(zs)].no if min(zs) in DK else None, at=(x, y), dist=r.fp.distance(Point(x, y-2.6))))
    return sorted(o, key=lambda s: s.tag)
def purge(kw):
    """refrigerant purge fan of a chiller room after ASHRAE 15: 70 sqrt(kg) L/s, 0.25 kg of refrigerant per kW -> (kg, L/s, kW)"""
    G = .25*kw; q = 70*math.sqrt(G); return G, q, q/1000*900/FAN_EFF/1000
LFL = .30                                             # kg/m3, R-1234ze(E), lower flammable limit; it burns only over 30 degC
CARB = .25                                            # kg of refrigerant held by 1 kg of carbon
def leak_text(D, q):
    """what one circuit of a chiller does to the air of its room"""
    G = purge(q.ch_kw)[0]/2; V = min(D.rooms[r].vol for r in q.rooms); c = G/V; Q = purge(q.ch_kw)[1]
    return ['#Refrigerant leak', f'All of one circuit, {G:.0f} kg, in the smallest room of {V:,.0f} m3 gives {c:.2f} kg/m3, {c/LFL*100:.0f} % of the lower flammable limit of {LFL:.2f}; both circuits {2*c:.2f}. The purge fan turns the room air over in {V/Q*1000/60:.0f} min. Its bed holds one circuit: {G/CARB:,.0f} kg of carbon. Over 200 ppm: alarm, fan on. Over 300 ppm, by hard wire: chiller off, no spark sources, horn and lamp.']
LEAK_FRAC = 1e-4                                      # share of the cabin air lost through seals in a day, assumed (a tight hull; the space station loses about 2e-4)
if __name__ == '__main__':
    D = design(True); A = D.arev
    for u in D.units: print(u.tag, u.room, 'q %.0f norm %.0f exh %.0f ret %.0f ppl %.0f' % (u.q, u.norm, u.exh, u.ret, u.people), 'SP', u.sp_s, u.sp_r, u.sp_e, 'cool %.0f' % u.cool, 'scr', u.q_scr, u.sorb, 'size', round(u.L, 2), round(u.W, 2), 'worst', [(round(v[0]), v[1], round(v[2])) for v in u.worst.values()], 'extra' if u.extra else '')
    for q in D.plant.values(): print({k: (round(v, 2) if isinstance(v, float) else v) for k, v in q.items() if k not in ('rows', 'head', 'risers', 'pumps_', 'chs', 'hps', 'ifhx')}); print(q.rows, q.head); [print(s.hi, s.lo, round(s.chw, 1), s.sc, round(s.hhw, 2), s.sh) for s in q.risers]; [print(p.tag, round(p.q, 1), p.dp, round(p.kw, 1), p.motor) for p in q.pumps_]
    print({k: round(v, 1) if isinstance(v, float) else v for k, v in A.items()}); bad = [e for e in D.edges if e.s is None or (e.r and e.r[0] or 0)+(e.e and e.e[0] or 0)+(.05 if e.r and e.e else 0) > MAIN_W+1e-9]; print('bad edges', [(e.z, e.unit, round(e.qs), round(e.qr), round(e.qe)) for e in bad]); print('ties', len(D.ties), 'units', len(D.units), 'fcu', sum(r.n for r in D.rooms.values()))
