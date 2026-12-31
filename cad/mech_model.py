"""The mechanical design as data: every load, flow, size, tag and balance on the M and C sheets comes from here.   M = build() (kept in .mech_<key>.pkl)
Forward tower + gallery + hangar and the reactor housing are two separate chilled and heating water systems; air is separate on every deck."""
import mech_types
import os, math, json, pickle, hashlib, collections, functools, random, numpy as np, networkx as nx, basis as B, geom as G, route as R
from shapely.geometry import Point, LineString, Polygon, box
from shapely.ops import unary_union, nearest_points
from sheet import DK, HERE, load
RHO, CP, HFG, SIG = 1.2, 1.006, 2501., 5.670e-8       # kg/m3, kJ/kgK, kJ/kg, W/m2K4
RC = RHO*CP                                           # W per L/s and K
# ---------------------------------------------------------------- design values this discipline adds
CO2_LS = B.CO2_PERSON*1e3/86400/1.815                 # L/s of CO2 per person at 22 degC (1.815 g/L)
CO2_SUP = 300.                                        # ppm in the supply air after the scrubbers
Q_CO2 = CO2_LS*1e6/(B.CO2_MAX-CO2_SUP)                # L/s per person that hold CO2_MAX at that supply
T_OFF, RH_OFF, T_HEAT = 12., 95., 18.                 # DOAS coil leaving air; +1 K fan heat gives T_SUPPLY. T_HEAT = supply air when rooms need heat
DIV_EQ, DIV_SUN = .80, .50                            # block diversity: equipment and light together; windows, as only one side faces the sun
SPINE_Q = .3*4.2*414.                                 # L/s for the spine walkway, 0.3 L/s m2 (ASHRAE 62.1 corridors)
INS_S, INS_P = .013, .025                             # m of closed-cell insulation on supply duct and on pipes
MAIN_H, MAIN_W = .25, 1.25                            # m, largest clear main: 1250 x 250, with 13 insulation and joints 1296 x 276 in a lane of 1300 x 280
WET_M = (3.08, 3.34)                                  # agreed with P and F: M has the upper part of the wet lane
CHILLERS_F = ('24EN109', '24EN120', '24EN131', '24EN121', '24EN110', '24EN138'); CHILLERS_A = ('03RC08', '04RC08', '05RC08', '06RC10')
KEEP = {'24ES07', '24EP07'}; EXTRA = {9: ['09TK03'], 10: ['10TK04'], 11: ['11TC30'], 12: ['12TK06']}      # rooms that take one more air unit on the decks where the mains of the listed air handling rooms cannot carry the flow; found by trying every store, lounge and garden of the deck                                          # stores that must stay stores
AHR = 'Air handling room'; CRAH_TYPES = ('Computer room', 'Telecom room'); CROP = 'Crop hall'; PLATE = 5.; LIT = 2/3; CROP_EVAP, CROP_T, CROP_RH = .55, 26., 75.      # share of the lamp heat that ends in water vapour of the plants, room air of the crop halls
BULK_Y, BULK_X = (202.85, 280.85, 346.55), 66.65      # pressure bulkheads of decks 23 and 24 (source/shaping.py BULKHEAD)
def bulk_cross(z, a, b):
    """point where a corridor segment goes through a pressure bulkhead, or None"""
    if z not in (0, -4): return None
    for y in BULK_Y:
        if (a[1]-y)*(b[1]-y) < 0: t = (y-a[1])/(b[1]-a[1]); return (a[0]+t*(b[0]-a[0]), y)
    for x in (BULK_X, -BULK_X):
        if (a[0]-x)*(b[0]-x) < 0:
            t = (x-a[0])/(b[0]-a[0]); y = a[1]+t*(b[1]-a[1])
            if 202.85 < y < 320.: return (x, y)
OWN = []                                                # rooms beside the tank wall with a second door to a corridor on their own side
def own_side():
    """rooms inboard of the wall at BULK_X whose first door opens to the corridor outboard of it, but which also touch a corridor on their own side: air and water come from there, so nothing passes the wall"""
    if OWN: return
    for z in (0, -4):
        by = {r.id: r for r in DK[z].rooms}
        for q in DK[z].doors:
            if q['kind'] == 'room' and q.get('second') and abs(abs(by[q['room']].door[0][0])-BULK_X) < .3 and abs(q['p'][0]) < BULK_X-.5: r = by[q['room']]; OLD_DOOR[r.id] = (r.door, r.out); r.door = (np.array(q['p']), q['w']); r.out = np.array(q['n']); OWN.append(r.id)
OLD_DOOR = {}
def doors(z, old):
    """the rooms of OWN on deck z get their first door back while the zones are cut, so that the zones, units and mains of the other rooms stay as they are"""
    for r in DK[z].rooms:
        if r.id in OLD_DOOR:
            if old: r._new = (r.door, r.out); r.door, r.out = OLD_DOOR[r.id]
            else: r.door, r.out = r._new
def to_own_side(z, res, src, loc):
    """hangs the rooms of OWN one after the other on the nearest main of their own side and works out the flows again; the tree of the mains does not change. A room that would overload a main keeps its first door -> their numbers"""
    g = R.net(z); tap = g.graph['tap']; par = res['par']; mine = [r for r in DK[z].rooms if r.id in OLD_DOOR]; n0 = {i for v in res['served'].values() for i in v}; all_ = {r.id: r for r in loc if r.id in n0}; back = []
    f = lambda rr: max(sup_need(rr)/Q_CAP, lane2(sum(r.ret for r in rr), sum(r.exh for r in rr))) if rr else 0.
    def flows():
        have = collections.defaultdict(list)
        for q in all_.values():
            n = tap[q.id]
            while n is not None: have[n].append(q); n = par[n]
        return have, {n: f(v) for n, v in have.items() if par[n] is not None}
    have, k = flows()
    for r in mine:
        p = Point(r.door[0]); e = min(g.edges, key=lambda e: LineString(e).distance(p)); a, b = e; m = add_node(z, LineString(e).interpolate(LineString(e).project(p)).coords[0], e); old = tap[r.id]; tap[r.id] = m; k0 = max(k.values())
        if m not in par:
            if par.get(b) == a: par[m] = a; par[b] = m
            elif par.get(a) == b: par[m] = b; par[a] = m
            else: par[m] = min((n for n in (a, b) if n in par), key=lambda n: math.dist(n, m))
        have, k = flows()
        if max(k.values()) > max(1., k0): print('  stays on the wall', r.id, 'worst %.2f' % max(k.values())); tap[r.id] = old; back.append(r.id); have, k = flows(); r.door, r.out = OLD_DOOR[r.id]
    OUT = res['outlets']
    res.update(edges={(par[n], n): have[n] for n in k}, worst=max(k.values()), over=sum(max(0, v-1) for v in k.values()), flow={s: sum(sum(r.s for r in have[n]) for n in OUT[s]) for s in res['flow']}, served={s: [r.id for n in OUT[s] for r in have[n]] for s in res['served']}, back=back)
    assert {i for v in res['served'].values() for i in v} == n0, ('a room lost its air', z)
    print('deck', DK[z].no, 'rooms on their own side', [(r.id, next(s for s, v in res['served'].items() if r.id in v)) for r in mine if r.id not in back], 'worst %.2f' % res['worst'], flush=True)
def put_back(air):
    """the rooms that could not move get their first door again, in this process too"""
    by = {r.id: r for z in (0, -4) for r in DK[z].rooms}
    for q in air:
        for i in (q[5] or {}).get('back', []):
            by[i].door, by[i].out = OLD_DOOR[i]
            if i in OWN: OWN.remove(i)
def tight_room(r):
    """a room inboard of the tank wall whose only corridor lies outboard of it: its branches pass the wall, with airtight dampers BHD-room-S, -R, -E instead of FSD"""
    return r.deck.z in (0, -4) and r.id not in OWN and abs(abs(r.door[0][0])-BULK_X) < .3 and abs(r.c.x) < BULK_X-.05
POND = (20.5, 233.4, 38.7, 245.5)                      # the basin of the garden pond takes the ceiling void of deck 24 here
def pond(z, g, d=.65): return z == -4 and g.distance(box(*POND)) < d
def cut_pond():
    """no duct or pipe under the pond: the corridor pieces there leave the network"""
    g = R.net(-4); g.remove_edges_from([e for e in list(g.edges) if pond(-4, LineString(e))])
def comp_of(z, c):
    """compartment between the bulkheads of decks 23 and 24: A aft, M middle, P and S sides, D beside the cargo wells, B bow"""
    if z not in (0, -4) or c[1] < 0: return ''
    x, y = c; return 'A' if y < BULK_Y[0] else 'B' if y > BULK_Y[2] else 'S' if x > BULK_X else 'P' if x < -BULK_X else 'M' if y < BULK_Y[1] else 'D'
def bow36():
    """rooms of deck 36 whose corridor is not joined to its air handling room"""
    g = R.net(-52); t = g.graph['tap']; a = next(r.id for r in DK[-52].rooms if r.type == AHR); c = nx.node_connected_component(g, t[a]); return {r.id for r in DK[-52].rooms if t[r.id] not in c}
def psat(t): return 610.94*math.exp(17.625*t/(t+243.04))
def w_of(t, rh): p = rh/100*psat(t); return 621.98*p/(B.P_IN*1e3-p)          # g/kg
def h_of(t, w): return CP*t+w/1000*(HFG+1.86*t)                              # kJ/kg
def dew(w): p = w*B.P_IN*1e3/(621.98+w); a = math.log(p/610.94); return 243.04*a/(17.625-a)
W_ROOM, W_SUP = w_of(B.T_DB[1], B.RH), w_of(T_OFF, RH_OFF)
def friction(re, rel):
    if re < 2300: return 64/max(re, 1)
    f = .02
    for _ in range(12): f = (-2*math.log10(rel/3.7+2.51/re/math.sqrt(f)))**-2
    return f
@functools.lru_cache(None)
def duct_dp(q, w, h, eps=.00015):
    """(m/s, Pa/m) of q m3/s in a w x h m steel duct at 20 degC (Darcy with Colebrook on the hydraulic diameter)"""
    v = q/(w*h); d = 2*w*h/(w+h); return v, friction(v*d/1.5e-5, eps/d)/d*RHO/2*v*v
WS = [.1, .125, .15, .2, .25, .3, .35, .4, .45, .5, .55, .6, .65, .7, .75, .8, .85, .9, .95, 1., 1.05, 1.1, 1.15, 1.2, 1.25]
@functools.lru_cache(None)
def size_duct(q, vmax, hs=(.15, .2, .25), dpmax=B.DUCT_DP, wmax=MAIN_W):
    """least sheet metal that keeps velocity and friction inside the basis -> (w, h, v, dp) or None. q in L/s"""
    best = None
    for h in hs:
        for w in WS:
            if w > wmax+1e-9 or (w < h and h > .15): continue
            v, dp = duct_dp(q/1000, w, h)
            if v <= vmax and dp <= dpmax:
                if best is None or w+h < best[0]+best[1]-1e-9: best = (w, h, v, dp)
                break
    return best
def cap_of(w, h, vmax=B.DUCT_V['main']):
    lo, hi = 0., 5000.
    for _ in range(40): m = (lo+hi)/2; v, dp = duct_dp(m/1000, w, h); lo, hi = (m, hi) if v <= vmax and dp <= B.DUCT_DP else (lo, m)
    return lo
Q_CAP = cap_of(MAIN_W, MAIN_H)
PIPES = [('10x1', 8., 10.), ('12x1', 10., 12.), ('15x1', 13., 15.), ('18x1', 16., 18.), ('22x1.2', 19.6, 22.), ('28x1.2', 25.6, 28.), ('35x1.5', 32., 35.), ('42x1.5', 39., 42.), ('DN50', 54.5, 60.3), ('DN65', 70.3, 76.1), ('DN80', 82.5, 88.9), ('DN100', 107.1, 114.3), ('DN125', 131.7, 139.7), ('DN150', 159.3, 168.3), ('DN200', 207.3, 219.1), ('DN250', 260.4, 273.), ('DN300', 309.7, 323.9)]
PIPE_OD = {p[0]: p[2]/1000 for p in PIPES}
@functools.lru_cache(None)
def pipe_dp(q, d, nu=1.3e-6):
    """(m/s, Pa/m) of q L/s in a pipe of d mm"""
    v = q/1000/(math.pi*d*d/4e6); return v, friction(v*d/1000/nu, .045/d)/(d/1000)*500*v*v
@functools.lru_cache(None)
def size_pipe(q):
    """smallest pipe within PIPE_V[1] and 300 Pa/m -> (name, m/s, Pa/m). One size smaller is taken, up to 450 Pa/m, where that is needed to hold PIPE_V[0]"""
    ok = [(n, *pipe_dp(q, d)) for n, d, _ in PIPES]; i = next((i for i, k in enumerate(ok) if k[1] <= B.PIPE_V[1] and k[2] <= 300), len(ok)-1)
    if ok[i][1] < B.PIPE_V[0] and i and ok[i-1][2] <= 450: i -= 1
    return tuple([ok[i][0], float(ok[i][1]), float(ok[i][2])])
Q_MIN_W = .031                                        # L/s, least water flow of a coil, gives 0.6 m/s in the smallest tube
KW_CHW, KW_HHW = 4.19*(B.CHW[1]-B.CHW[0]), 4.18*(B.HHW[0]-B.HHW[1])*.988    # kW per L/s
FCU_SIZES = [(100, .6), (200, .8), (300, 1.0), (450, 1.3), (600, 1.7), (800, 2.2)]    # L/s, width m; all 0.25 high, 0.65 deep
CRAH_SIZES = [(5., 420, .8, .5), (10., 830, .9, .6), (20., 1660, 1.0, .9), (32., 2650, 1.6, .9)]    # kW, L/s, width, depth
CLEAN = ('Repair shop', 'Workshop', 'Recycling plant', 'Water plant', 'Harvest room')
CROP_SIZES = [(1000, 1.5, .9), (1300, 1.8, .9)]                                 # crop air units, floor standing: L/s, width, depth
VAV_SIZES = [(100, 50), (125, 80), (160, 135), (200, 210), (250, 330), (315, 530), (400, 850)]                 # mm, L/s at about 6.7 m/s in the neck
C = collections.namedtuple
class N(dict):
    __getattr__ = dict.__getitem__; __setattr__ = dict.__setitem__
    def __getstate__(s): return None
def tag_no(r): return r.id
def room_data(r, D, x):
    """air balance and unit of one room. D = share of the listed people that can be there at the same time on this deck; x = share of an exhaust that is made up with treated air"""
    l = B.loads(r); q = B.TYPES[r.type]; a = l['area']; p = l['people']; f5 = lambda v: 5.*math.ceil(v/5-1e-6)
    n = N(id=r.id, type=r.type, deck=r.deck.no, z=r.deck.z, area=a, vol=l['volume'], people=p, press=q['press'], nc=q['nc'], basis_supply=l['supply'], total=l['supply']+l['coil'], sens=l['sensible'], lat=l['latent'], loss=l['loss'], exh=float(q['exhaust']))
    n.qmin = f5(a*B.OA_AREA); n.s = max(f5(a*B.OA_AREA+p*D*B.OA_PERSON), f5(x*n.exh)); n.qmax = max(n.s, f5(max(l['fresh'], p*Q_CO2))); n.p_eff = p*D; n.kx = 0.; n.exh_all = n.exh
    n.clean = n.clean_kw = 0.
    n.plate = PLATE*a; n.sens += n.plate; n.total += 10*math.ceil(n.plate/(RC*(B.T_DB[1]-B.T_SUPPLY))/10-1e-6)
    if r.type in CLEAN and r.deck.z in (0, -4): n.clean = f5(.7*n.exh); n.exh -= n.clean; n.exh_all = n.exh; n.clean_kw = n.clean/1000*600/.60/1000; n.sens += n.clean_kw*1000; n.s = max(f5(a*B.OA_AREA+p*D*B.OA_PERSON), f5(x*n.exh)); n.qmax = max(n.s, f5(p*Q_CO2)); n.clean_tag = f'LAC-{r.id}'       # a local air cleaner takes 70 % of the exhaust at the source, cleans it and gives it back; 30 % leaves by the exhaust main and keeps the room under the corridor
    n.absorb = 0.
    if r.type == 'Muster hall' and n.qmax > 1400: n.qmax = 1400.; n.absorb = p*CO2_LS*1e6-n.qmax*(B.CO2_MAX-CO2_SUP)          # one duct cannot bring the air of 190 people: CO2 cartridges in the hall take the rest, 1e-6 L/s
    if r.type == CROP: lamp = a*q['equip']*(2/3 if pond(r.deck.z, r.fp, 0.) or r.fp.intersects(box(*POND)) and r.deck.z == -4 else 1.); n.lat = lamp*CROP_EVAP+l['latent']; n.sens = lamp*(1-CROP_EVAP)+a*q['light']+l['people']*B.PERSON_S+n.plate
    if r.type == 'Galley': n.kx = l['supply']; n.s = n.qmax = f5(l['fresh']); n.exh = n.exh-n.kx; n.qmin = f5(a*B.OA_AREA)       # its own kitchen unit cleans the hood air and gives it back (NFPA 96 pattern: no shared grease duct); the network sees only the rest
    return n
def finish_room(n):
    n.fan = max(0., n.total-n.s-n.kx); prim = RC*(n.s+n.kx)*(B.T_DB[1]-B.T_SUPPLY); n.cool_s = max(0., n.sens*1.1-prim); w_r = min(W_ROOM, W_SUP+n.lat/(3.01*n.s) if n.s else W_ROOM); n.cool_l = max(0., n.lat-3.01*(n.s+n.kx)*(W_ROOM-W_SUP)); n.heat = n.loss+RC*n.s*(B.T_DB[0]-T_HEAT)
    n.co2_full = CO2_SUP+(n.people*CO2_LS*1e6-n.absorb)/n.qmax if n.people else CO2_SUP
    if n.type == CROP:
        n.w_off = w_of(T_OFF, RH_OFF); q = max(n.sens*1.05/(RC*(CROP_T-T_OFF-1.)), n.lat/(3.01*(w_of(CROP_T, CROP_RH)-n.w_off))); n.unit = 'CAU'; n.n = n.duty = 2 if q <= 2*CROP_SIZES[-1][0] else math.ceil(q/CROP_SIZES[-1][0]); n.unit_q = 10*math.ceil(q/n.n/10); n.size = next(i for i, c in enumerate(CROP_SIZES) if c[0] >= n.unit_q-1e-6); n.fan = n.unit_q*n.n; n.fan_kw = .5*n.unit_q/1000; n.cool_s = n.sens; n.cool_l = n.lat; n.cool = (n.sens+n.lat)/1000+n.fan_kw*n.n; n.unit_kw = n.cool/n.n; n.heat = 0.; n.w_room = n.w_off+n.lat/(3.01*n.fan); n.tags = [f'CAU-{n.id}-{j+1}' for j in range(n.n)]
    elif n.type in CRAH_TYPES:
        k = ((n.sens-n.plate)*1.1+n.plate)/1000; o = min((max(1, math.ceil(k/c)), i) for i, (c, *_ ) in enumerate(CRAH_SIZES) if math.ceil(k/c) <= 3)
        N_, i = o; i = next(j for j, c in enumerate(CRAH_SIZES) if math.ceil(k/c[0]) == N_ or c[0]*N_ >= k); c = CRAH_SIZES[i]; n.unit = 'CRAH'; n.duty = N_; n.n = N_+1; n.size = i; n.unit_kw = c[0]; n.unit_q = c[1]; n.kw = k; n.cool = max(k, 1.3); n.heat = 0.; n.fan_kw = .40*c[1]/1000; n.tags = [f'CRAH-{n.id}-{j+1}' for j in range(n.n)]; n.fan = c[1]*N_
    elif n.type.startswith('Hangar bay'): n.unit = 'HRU'; n.n = 4; n.duty = 4; n.unit_q = math.ceil(n.fan/4/100)*100; n.cool = (n.cool_s+n.cool_l+n.fan*.45)/1000; n.unit_kw = n.cool/4; n.fan_kw = .45*n.unit_q/1000; n.tags = [f'HRU-{n.id}-{j+1}' for j in range(4)]; n.size = 0; n.heat /= 1000
    else:
        n.unit = 'FCU'; n.n = max(1, math.ceil(n.fan/800-1e-9)); per = max(n.fan/n.n, 40.); i = next(j for j, s in enumerate(FCU_SIZES) if s[0] >= per-1e-6); n.size = i; n.duty = n.n; n.unit_q = 10*math.ceil(per/10-1e-9); n.fan_kw = .35*n.unit_q/1000; n.cool = (n.cool_s+n.cool_l+n.fan*.35)/1000; n.unit_kw = n.cool/n.n; n.heat /= 1000
        n.tags = [f'FCU-{n.id}'] if n.n == 1 else [f'FCU-{n.id}-{j+1}' for j in range(n.n)]
    n.chw = max(n.cool/KW_CHW, Q_MIN_W*n.duty); n.hhw = max(n.heat/KW_HHW, Q_MIN_W*n.duty) if n.heat > 0 else 0.
    n.cond = n.cool_l/1000/ (HFG/3600)                      # L/h of condensate at full latent load
    n.vav = next((d for d, q in VAV_SIZES if q >= n.qmax), 400); n.nvav = 1 if n.qmax <= 850 else math.ceil(n.qmax/850)
    lim = 140 if n.nc <= 30 else 200 if n.nc <= 45 else 300; tot = n.fan+n.s+n.kx; n.diff = 0 if n.unit in ('CRAH', 'HRU', 'CAU') else max(1, math.ceil(tot/lim)); n.diff_q = tot/n.diff if n.diff else 0
    return n
def sup_need(rooms):
    """largest air flow a duct to these rooms can be asked for: all at the balanced flow, or 380 people gathered where they need most"""
    a = sum(r.s for r in rooms); left = B.PEAK_ABOARD; b = sum(max(r.qmin, r.s if r.exh > 0 else 0) for r in rooms)
    for r in sorted((r for r in rooms if r.people and r.exh <= 0), key=lambda r: -(r.qmax-r.qmin)/r.people): k = min(left, r.people); b += (r.qmax-r.qmin)*k/r.people; left -= k
    return max(a, b)
def ret_widths(ret, exh):
    """return and exhaust side by side in the return lane"""
    a = size_duct(max(ret, 1.), B.DUCT_V['main']); b = size_duct(max(exh, 1.), B.DUCT_V['main'])
    return a, b
VIA_USED = {}; TT = 3.
def outlets(z, rid):
    """corridor nodes where an air handling room can put a duct through its wall: opposite its door, and on every other corridor it touches"""
    g = R.net(z); g.graph.setdefault('out', {})
    if rid in g.graph['out']: return g.graph['out'][rid]
    r = next(q for q in DK[z].rooms if q.id == rid); t = g.graph['tap'][rid]; out = [t]; dirs = {}
    for a, b in list(g.edges):
        L = LineString([a, b]); 
        if L.distance(r.fp) > 1.75: continue
        v = np.subtract(b, a)/math.dist(a, b); k = math.degrees(math.atan2(v[1], v[0])) % 180
        far = L.intersection(r.fp.buffer(1.72)); dirs.setdefault(round(k/8), []).append((getattr(far, 'length', 0), a, b, far))
    tk = {k for k, q in dirs.items() if any(t in (a, b) for _, a, b, _ in q)}
    for k, q in dirs.items():
        if k in tk or max(x[0] for x in q) < 1.6: continue
        _, a, b, far = max(q, key=lambda x: x[0]); m = R._r(far.interpolate(.5, normalized=True).coords[0])
        if m not in g: g.remove_edge(a, b); [g.add_edge(p, c, length=math.dist(p, c)) for p, c in ((a, m), (m, b)) if p != c]
        out.append(m)
    g.graph['out'][rid] = out; return out
VIA_OK = ('Warehouse', 'Parts store', 'Water plant', 'Recycling plant', 'Chiller room', 'Crop hall', 'Harvest room', 'Repair shop', 'Plant room', 'Small store', 'Stores', 'Deep store', 'Long store', 'Machinery room', 'Tank room', 'Pump room', 'Locker room', 'Washroom', 'Cleaners room', 'Air plant', 'Storm shelter', 'Workshop')
def via(z, rid, have):
    """ways to another corridor through one neighbouring service room: [(length, room id, node, points of the crossing)], shortest first"""
    g = R.net(z); d = DK[z]; r = next(q for q in d.rooms if q.id == rid); out = []; core = unary_union([b for _, _, b in d.shaft]) if d.shaft else Polygon()
    for q in d.rooms:
        if q.type not in VIA_OK or q.fp.distance(r.fp) > .5 or q.fp.buffer(.5).intersection(r.fp).area < .5: continue
        for a, b in list(g.edges):
            L = LineString([a, b]); far = L.intersection(q.fp.buffer(1.72))
            if L.distance(q.fp) > 1.75 or getattr(far, 'length', 0) < 1.6: continue
            m = far.interpolate(.5, normalized=True).coords[0]
            if any(math.dist(m, h) < 9 for h in have) : continue
            best = None; both = unary_union([q.fp, r.fp, q.fp.buffer(.5).intersection(r.fp.buffer(.5))]).buffer(-.05)
            for i in range(1, 16):
                e = far.interpolate(i/16, normalized=True); n = np.array(nearest_points(q.fp, e)[0].coords[0]); v = n-np.array(e.coords[0]); v /= np.linalg.norm(v)
                far_ = LineString([n, n+v*30]).intersection(r.fp)
                if far_.is_empty: continue
                k = LineString([e, far_.centroid]); in_q = LineString([n+v*.1, far_.centroid])
                if in_q.buffer(.7, cap_style=2).difference(both).area > .4: continue
                if best is None or k.length < best[0]: best = (k.length, q.id, tuple(e.coords[0]), [tuple(e.coords[0]), tuple(far_.centroid.coords[0])], (a, b))
            if best: out.append(best)
    return sorted(out, key=lambda q: q[0])
def add_node(z, p, e):
    g = R.net(z); m = R._r(p); a, b = e
    if m not in g and g.has_edge(a, b): g.remove_edge(a, b); [g.add_edge(u, c, length=math.dist(u, c)) for u, c in ((a, m), (m, b)) if u != c]
    return m
def route_best(z, src, rooms, more={}, n=3):
    return min((route_air(z, src, rooms, more=more, seed=i) for i in range(n)), key=lambda q: (max(q['worst'], .995), q['cost']))
@functools.lru_cache(None)
def width(q):
    """least clear width in 25 mm steps of a duct 250 high that keeps the basis friction and velocity, m"""
    if q <= .5: return 0.
    if q > Q_CAP: return MAIN_W*q/Q_CAP
    return next(w for w in np.arange(.1, 1.2751, .025).round(3) if (lambda v, p: v <= B.DUCT_V['main'] and p <= B.DUCT_DP)(*duct_dp(q/1000, w, .25)))
def lane2(ret, exh): a, b = width(5*math.ceil(ret/5)), width(5*math.ceil(exh/5)); return (a+b+(.05 if a and b else 0)-.0249)/MAIN_W
def apart(z, OUT):
    """two air rooms that open to the same corridor node get their own nodes, up to 2.5 m apart, so no room is counted for both"""
    g = R.net(z); mv = g.graph.setdefault('apart', {}); seen = set()
    for s in sorted(OUT):
        for i, n in enumerate(OUT[s]):
            if n in seen:
                if (s, n) not in mv: b = max((v for v in g[n] if v not in seen), key=lambda v: g[n][v]['length'], default=None); assert b is not None, (z, s, n); L = math.dist(n, b); mv[(s, n)] = add_node(z, tuple(np.add(n, np.subtract(b, n)*min(2.5, L/2)/L)), (n, b))
                n = OUT[s][i] = mv[(s, n)]
            seen.add(n)
    return OUT
def route_air(z, src, rooms, steps=3000, more={}, seed=0):
    """forest of ducts from the air handling rooms that keeps every edge inside its lane: shortest routes first, then moves of single branches that lower the overload -> dict"""
    OUT = apart(z, {s: outlets(z, s)+[n for n in more.get(s, [])] for s in src}); g = R.net(z); tap = g.graph['tap']; at = collections.defaultdict(list); rnd = random.Random(z*7+1+seed*101); root = {n: s for s in src for n in OUT[s]}
    for r in rooms: r.id in tap and at[tap[r.id]].append(r)
    dist, P = nx.multi_source_dijkstra(g, set(root), weight=lambda a, b, e: e['length']+(30 if bulk_cross(z, a, b) else 0)); par = {n: (p[-2] if len(p) > 1 else None) for n, p in P.items()}
    def load_(rr):
        if not rr: return 0.
        ex = sum(r.exh for r in rr); re = sum(r.ret for r in rr); return max(sup_need(rr)/Q_CAP, lane2(re, ex))
    kids = collections.defaultdict(set); [kids[p].add(n) for n, p in par.items() if p is not None]
    def sub(n): o = list(at[n]); [o.extend(sub(m)) for m in kids[n]]; return o
    def subn(n): o = [n]; [o.extend(subn(m)) for m in kids[n]]; return o
    have = {n: sub(n) for n in par}; k = {n: load_(have[n]) for n in par}; up = lambda n: ([n]+up(par[n]) if n is not None and par[n] is not None else [])
    xb = functools.lru_cache(None)(lambda a, b: 2.5 if bulk_cross(z, a, b) else 0.); ec = lambda n, kk: 60*max(0., kk-.985)+(xb(n, par[n]) if kk else 0.)+g[n][par[n]]['length']*(.12*kk**.6 if kk else 0)/10 if par[n] is not None else 0.
    def bal():
        q = collections.Counter(); [q.__setitem__(root[n], q[root[n]]+sum(r.s for r in have[n])) for n in root]; m = sum(q.values())/len(src); return 1.5*max(0, max(q[s] for s in src)/m-1.12)*len(src) if m else 0
    def far(): 
        w = 0
        for n in at:
            if n in par and any(r.id != '23SV06' for r in at[n]): w = max(w, sum(g[m][par[m]]['length'] for m in up(n)))
        return w/60
    E_ = {n: ec(n, k[n]) for n in par}; tot = sum(E_.values()); cost = tot+bal()+far(); best = (cost, dict(par)); loose = [e for e in g.edges if e[0] in par and e[1] in par and par[e[0]] != e[1] and par[e[1]] != e[0]]; T0 = TT; fr = far()
    for it in range(steps):
        if not loose: break
        ei = rnd.randrange(len(loose)); a, b = loose[ei]; a, b = (a, b) if rnd.random() < .5 else (b, a)
        if par[b] is None: continue
        if a in subn(b): continue
        old = par[b]; ch = set(up(b)); mv = have[b]; before = {n: (have[n], k[n]) for n in ch}
        kids[old].discard(b); par[b] = a; kids[a].add(b); ch |= set(up(b)); roots_ = [n for n in root]
        for n in ch-set(before): before[n] = (have[n], k[n])
        ids = {id(r) for r in mv}; anc_new = set(up(b))-{b}; r0 = {n: have[n] for n in roots_}
        for n in ch:
            if n == b: continue
            h = [r for r in have[n] if id(r) not in ids]; have[n] = h+mv if n in anc_new else h; k[n] = load_(have[n])
        for n in roots_: h = [r for r in have[n] if id(r) not in ids]; have[n] = h
        top = up(b)[-1]; have[par[top]] = have[par[top]]+mv
        eo = {n: E_[n] for n in ch}; [E_.__setitem__(n, ec(n, k[n])) for n in ch]; t2_ = tot+sum(E_[n]-eo[n] for n in ch); c2 = t2_+bal()+(fr if it % 6 else far()); T_ = T0*(1-it/steps)**2+1e-4
        if c2 <= cost or rnd.random() < math.exp((cost-c2)/T_):
            cost = c2; tot = t2_; loose[ei] = (old, b); fr = far()
            if c2 < best[0]-1e-9: best = (c2, dict(par))
        else:
            kids[a].discard(b); par[b] = old; kids[old].add(b); [have.__setitem__(n, r0[n]) for n in r0]
            for n, (h, kk) in before.items(): have[n], k[n] = h, kk
            E_.update(eo)
        if it > 900 and it % 100 == 0 and max(k[n] for n in par if par[n] is not None) <= .985: break
    par = best[1]; kids.clear(); [kids[p].add(n) for n, p in par.items() if p is not None]; have = {n: sub(n) for n in par}; k = {n: load_(have[n]) for n in par}
    edges = {(par[n], n): have[n] for n in par if par[n] is not None and have[n]}
    return dict(cost=best[0], over=sum(max(0, k[n]-1) for n in par if par[n] is not None), edges=edges, root=root, outlets=OUT, worst=max([k[n] for n in par if par[n] is not None] or [0]), flow={s: sum(sum(r.s for r in have[n]) for n in OUT[s]) for s in src}, served={s: [r.id for n in OUT[s] for r in have[n]] for s in src}, par=par)
def seg_pipe(T, src_node, at, key, hot=False):
    pass
BASIS_USED = 'GRAVITY P_IN P_OUT P_RELIEF P_DESIGN CREW PEAK_ABOARD PITCH FINISH SLAB ROOM_H HALL_H SKIN T_DB RH T_SUPPLY OA_PERSON OA_AREA O2_PERSON CO2_PERSON CO2_MAX DUCT_V DUCT_DP WALL_U GLASS_U SUN PERSON_S PERSON_L CHW HHW WATER_PERSON HOT_PERSON PIPE_V DRAIN_SLOPE FIRE_WALL WALK_MAX DEAD_END DOOR_CLEAR LUX_OTHER TYPES FIXTURES'.split()      # what this calculation takes from basis.py: a change of anything else there does not start it again
def basis_text(): return repr([(k, repr(getattr(B, k, None))) for k in BASIS_USED]).encode()
def plan_text():
    """what the calculation needs of the plan, so that new furniture or meshes do not start it again"""
    return repr([deck_text(z) for z in sorted(DK)]).encode()
def deck_text(z): d = DK[z]; return (d.z, round(d.hall.area, 1), [(n, [round(v, 1) for v in b.bounds]) for n, _, b in d.shaft], sorted((r.id, r.type, [round(v, 1) for v in r.fp.bounds], round(r.fp.area, 1), len(r.wins), *([r.h] if abs(r.h-3.4) > .01 else [])) for r in d.rooms))
VER = b'11'                                                 # raise by one when room data, balance or routing change
def keep(job):
    """one deck, read from .mechd_*.pkl if nothing it depends on has changed"""
    z, nm = job[:2]; t = (repr(sorted(OWN)).encode() if z in (0, -4) else b'')+VER+open(os.path.join(HERE, 'route.py'), 'rb').read()+basis_text()+repr([deck_text(q) for q in (z, 88 if z == 80 else z, -52 if z == -48 else z)]).encode(); f = f'{HERE}/.mechd_{DK[z].no}{nm}.pkl'; key = hashlib.sha1(t).hexdigest()
    if os.path.exists(f):
        k, v = pickle.load(open(f, 'rb'))
        if k == key: return v
    v = _deck(*job); pickle.dump((key, v), open(f, 'wb')); return v
def build(fresh=False):
    load(); own_side(); key = hashlib.sha1(b''.join(open(os.path.join(HERE, f), 'rb').read() for f in ('mech_model.py', 'route.py'))+basis_text()+plan_text()).hexdigest()[:12]; f = f'{HERE}/.mech_{key}.pkl'
    if os.path.exists(f) and not fresh:
        M = pickle.load(open(f, 'rb'))
        for z, g0 in M.nets.items(): g = R.net(z); g.clear(); g.update(g0); g.graph.update(g0.graph)
        put_back(M.air); return M
    import glob; [os.remove(q) for q in glob.glob(f'{HERE}/.mech_*.pkl')]
    M = _build(); put_back(M.air); M.nets = {z: R.net(z).copy() for z in DK}; pickle.dump(M, open(f, 'wb')); return M
class Sys: pass
def balance(rr):
    """return of every room so that the duct system closes: rooms short of supply for their exhaust draw the rest from the corridor, all others give it"""
    need = sum(max(0., r.exh-r.s) for r in rr); give = [r for r in rr if r.s > r.exh]; tot = sum(r.s-r.exh for r in give)
    for r in rr: r.tin = max(0., r.exh-r.s); r.tout = 0.; r.ret = 0.
    for r in give: r.tout = need*(r.s-r.exh)/tot; r.ret = r.s-r.exh-r.tout
    return need, tot
def _build():
    M = Sys(); M.rooms = {}; M.air = []; zones = []
    for z in sorted(DK, reverse=True):
        d = DK[z]; 
        for nm in ('fwd', 'aft'):
            rs = [r for r in d.rooms if (R.AREA_OF(r) == 'fwd') == (nm == 'fwd')]
            if rs: zones.append([z, nm, rs])
    # the odd ones: bridge from deck 3, bow rooms of deck 36 from deck 35, riser room and walkway of the spine from deck 23, hangar deck from the platform over the ready room
    Z = {(z, nm): rs for z, nm, rs in zones}; plan = []
    c36 = bow36()
    for (z, nm), rs in Z.items():
        if z == 88 or (z, nm) == (0, 'aft'): continue
        src = [r.id for r in rs if r.type == AHR]; add = {}
        if (z, nm) == (80, 'fwd'): add = {r.id: '03TV01' for r in Z[(88, 'fwd')]}
        if z == -48: add = {r.id: '35DROP' for r in Z[(-52, 'fwd')] if r.id in c36}
        if z == -52: rs = [r for r in rs if r.id not in c36]
        if (z, nm) == (0, 'fwd'): add = {'23SV06': '23SV06'}
        plan.append((z, nm, src, rs, add))
    allr = {r.id: r for d in DK.values() for r in d.rooms}
    if 1:
        g = R.net(-48); d0 = min(g.nodes, key=lambda n: math.dist(n, (0, 250.1))); g.graph['tap']['35DROP'] = d0
    import multiprocessing as mp; plan.sort(key=lambda q: q[0] not in (0, -4))
    with mp.get_context('fork').Pool(4) as pool: out = pool.map(keep, [(z, nm, src, [r.id for r in rs], add) for z, nm, src, rs, add in plan], chunksize=1)
    for (z, nm, *_), (rooms, air, g0) in zip(plan, out):
        [M.rooms.__setitem__(r.id, r) for r in rooms]; M.air.append(air); g = R.net(z)
        if (z, 'x') in [(q[0], 'x') for q in M.air[:-1]]: g.graph['tap'].update(g0.graph['tap']); [(g.remove_edges_from([e for e in list(g.edges) if (e[0][1] < -200) == (nm == 'aft') and (e[1][1] < -200) == (nm == 'aft')]), g.add_edges_from([(a, b, d) for a, b, d in g0.edges(data=True) if (a[1] < -200) == (nm == 'aft') and (b[1] < -200) == (nm == 'aft')]))]
        else: g.clear(); g.update(g0); g.graph.update(g0.graph)
    M.air.sort(key=lambda q: (-q[0], q[1] == 'aft')); M.rooms = dict(sorted(M.rooms.items())); return M
def _deck(z, nm, src, rs, add):
    doors(z, True)
    if z == -4: cut_pond()
    if 1:
        allr = {r.id: r for d in DK.values() for r in d.rooms}; rs = [allr[i] for i in rs]; rr = rs+[allr[i] for i in add]; people = sum(B.TYPES[r.type]['people'] for r in rr); D = min(1., B.PEAK_ABOARD/max(people, 1))
        def table(x):
            L = [room_data(r, D, x) for r in rr]; loc = []
            if (z, nm) == (0, 'fwd'): q = next(r for r in L if r.id == '23SV06'); q.s += 5*math.ceil(SPINE_Q/5); q.qmax = q.s; q.qmin = q.s
            need, tot = balance(L)
            for r in L: q = N(r); q.id = add.get(r.id, r.id); loc.append(q)
            return L, need, loc
        x = .9; L, need, loc = table(x); res = None; extra = []
        if src:
            if z in (0, -4):                                                    # the big decks: enough air rooms for the flow, placed where the way to the rooms is shortest and does not pass a bulkhead
                g = R.net(z); tp = g.graph['tap']; wf = lambda a, b, e: e['length']+(60 if bulk_cross(z, a, b) else 0); cand = [r for r in rs if r.type in ('Warehouse', 'Parts store', 'Stores') and 55 <= r.fp.area <= 240 and r.id not in KEEP and r.id in tp and r.id not in src]; dm = [(tp[r.id], max(r.s, r.exh)) for r in loc if r.id in tp]
                ds = {i: nx.single_source_dijkstra_path_length(g, tp[i], weight=wf) for i in src+[r.id for r in cand]}; tot_ = sum(r.s for r in loc)
                while len(src)+len(extra) < math.ceil(tot_/2300):
                    now = {n: min(ds[i].get(n, 1e4) for i in src+extra) for n, _ in dm}; b_ = min((r for r in cand if r.id not in extra), key=lambda r: sum(q*min(now[n], ds[r.id].get(n, 1e4))**1.5 for n, q in dm)); extra.append(b_.id)
                src0, src = src, src+extra; print('deck', DK[z].no, 'supply %.0f' % tot_, 'air rooms', src, flush=True)
            res = route_best(z, src, loc); use = {s_: [] for s_ in src}
            for vi in (1, 2):
                if res['worst'] <= 1.: break
                taken = set(); u2 = {}
                for s_ in src:
                    h = list(outlets(z, s_)); u2[s_] = []
                    for L_, rid, p, line_, e in via(z, s_, h):
                        if len(u2[s_]) == vi or any(math.dist(p, q) < 9 for q in h) or L_ > 26 or any(rid == u[0] for u in u2[s_]): continue
                        e = min(R.net(z).edges, key=lambda e: LineString(e).distance(Point(p))); m = add_node(z, p, e)
                        if m in taken: continue
                        taken.add(m); h.append(p); u2[s_].append((rid, line_, m))
                if sum(map(len, u2.values())) <= sum(map(len, use.values())): continue
                use = u2; res = route_best(z, src, loc, more={s_: [u[2] for u in use[s_]] for s_ in src})
            more = {s_: [u[2] for u in use[s_]] for s_ in src}
            if res['worst'] > 1. and DK[z].no in EXTRA: extra = list(EXTRA[DK[z].no]); res = route_best(z, src+extra, loc, more=more)
            if z in (0, -4): extra = []
            while res['worst'] > 1. and len(extra) < (3 if DK[z].no == 12 else 8 if z in (0, -4) else 1):                     # a further unit in a store room
                hot = [n for (a, b), v in res['edges'].items() if sup_need(v) > Q_CAP for n in (a, b)]; cand = [r for r in rs if r.type in ('Small store', 'Stores', 'Deep store', 'Long store', 'Corner lounge', 'Warehouse', 'Parts store') and 45 <= r.fp.area <= (175 if z > 0 else 240) and r.id not in extra+src and r.id not in KEEP]; tr = []
                if z in (0, -4): cand = sorted(cand, key=lambda r: min(math.dist(r.c.coords[0], h) for h in hot))[:9]
                for r in cand:
                    q = route_air(z, src+extra+[r.id], loc, steps=2500, more=more); tr.append((round(q['over'], 2), abs(r.fp.area-60), r.id))
                tr.sort(); print('  extra', DK[z].no, len(extra), round(res['worst'], 2), round(res['over'], 2), tr[:3], flush=True); best = min((route_best(z, src+extra+[c[2]], loc, more=more) for c in tr[:1 if z in (0, -4) else 2]), key=lambda q: (q['worst'], q['cost'])); extra = [s_ for s_ in best['flow'] if s_ not in src]; res = best
            while res['worst'] > 1. and x > .05: x = round(x-.05, 2); L, need, loc = table(x); res = route_best(z, src+extra, loc, more=more); print('   x', x, round(res['worst'], 2))
            low = [s_ for s_ in src+extra if res['flow'][s_] < 150] if z in (0, -4) else []                # an air room with next to nothing to do stays empty
            if low:
                r2 = route_best(z, [s_ for s_ in src+extra if s_ not in low], loc, more={k_: v_ for k_, v_ in more.items() if k_ not in low}, n=6)
                if r2['worst'] <= 1.: res = r2; src = [s_ for s_ in src if s_ not in low]; src0 = [s_ for s_ in src0 if s_ not in low]; extra = [s_ for s_ in extra if s_ not in low]; print('left empty', low)
            res['via'] = {s_: [u for u in use.get(s_, []) if u[2] in {a for a, b in res['edges']}] for s_ in src}
            print('deck', DK[z].no, nm, 'x', x, 'worst %.2f' % res['worst'], {k: round(v) for k, v in res['flow'].items()}, {k: [u[0] for u in v] for k, v in res['via'].items() if v}, 'extra', extra, 'D %.2f' % D, flush=True)
        doors(z, False)
        if src and z in (0, -4) and any(r.id in OLD_DOOR for r in DK[z].rooms): to_own_side(z, res, src, loc)
        if src and z in (0, -4): extra = [i for i in src+extra if i not in src0]; src = src0
        return [finish_room(r) for r in L], (z, nm, src+extra, [r.id for r in L], add, res, D, need, x), R.net(z)
if __name__ == '__main__':
    import mech_model; mech_model.build()
