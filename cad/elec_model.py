"""The electrical system as data: load centres, loads, circuits, panels, feeders, transformers, substations, UPS, generators; voltage drop, short circuit, load flow.
elec.py draws it, telecom.py reads its load centres. Everything is calculated from basis.py, the room polygons and the loads_*.csv files of the other trades.
    M = elec_model.model()      a dict, kept in schedules/.elec.pkl until an input changes"""
import re, os, sys, math, csv, glob, json, pickle, hashlib, functools, collections, numpy as np
import sheet as _K, halls as HL; from elec_refuges import refuge_list      # source/halls.py: sizes of the big halls
from geom import *; import basis as B, route as R, elec_light as L, elec_cells as CE; import sheet as K; from sheet import DK, HERE, load
SCH = f'{HERE}/schedules'; SQ3 = math.sqrt(3)
# ---------------------------------------------------------------- conductors: 75 degC copper (NEC table 310.16 pattern), impedance in steel conduit (chapter 9, table 9), ohm per km
WIRE = [('12', 25, 6.6, .223, 3.31), ('10', 35, 3.9, .207, 5.26), ('8', 50, 2.56, .213, 8.37), ('6', 65, 1.61, .210, 13.3), ('4', 85, 1.02, .197, 21.2), ('3', 100, .82, .194, 26.7), ('2', 115, .62, .187, 33.6), ('1', 130, .49, .187, 42.4), ('1/0', 150, .39, .180, 53.5), ('2/0', 175, .33, .177, 67.4), ('3/0', 200, .253, .171, 85.), ('4/0', 230, .203, .167, 107.), ('250', 255, .171, .171, 127.), ('300', 285, .144, .167, 152.), ('350', 310, .125, .164, 177.), ('400', 335, .108, .161, 203.), ('500', 380, .089, .157, 253.), ('600', 420, .075, .157, 304.)]
WI = {w[0]: i for i, w in enumerate(WIRE)}; name = lambda w, n=1: f'busway {n} A' if w == 'bus' else (f'{n} x ' if n > 1 else '')+(f'{w} AWG' if '/' in w or int(w) < 100 else f'{w} kcmil')
EGC = [(20, '12'), (60, '10'), (100, '8'), (200, '6'), (300, '4'), (400, '3'), (500, '2'), (600, '1'), (800, '1/0'), (1000, '2/0'), (1200, '3/0'), (1600, '4/0'), (2000, '250'), (2500, '350'), (3000, '400'), (4000, '500')]
BRK = [15, 20, 25, 30, 35, 40, 45, 50, 60, 70, 80, 90, 100, 110, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 600, 700, 800, 1000, 1200, 1600, 2000, 2500, 3000, 4000, 5000]
BUS = [100, 125, 225, 400, 600, 800, 1200, 1600, 2000, 2500, 3000, 4000, 5000]; AIC = {480: [14, 18, 25, 35, 42, 65, 100], 208: [10, 14, 22, 42, 65], 13800: [25, 31.5, 40]}
KVA = [15, 30, 45, 75, 112.5, 150, 225, 300, 500]; USS_KVA = [750, 1000, 1500, 2000, 2500, 3000, 3750]; ZT = {15: 3.0, 30: 3.5, 45: 3.7, 75: 4.2, 112.5: 4.5, 150: 4.5, 225: 5.0, 300: 5.0, 500: 5.5}; ZS, XR_S, XR_T = 5.75, 8., 2.
BUSWAY = {800: (.069, .040, 120), 1000: (.054, .033, 140), 1200: (.045, .028, 165), 1600: (.033, .021, 215), 2000: (.026, .017, 265), 2500: (.021, .013, 335), 3000: (.0175, .011, 390), 4000: (.013, .008, 510), 5000: (.0105, .007, 620)}      # copper sandwich busway: ohm per km R and X, depth in mm (width 115)
TRIP = 5.  # a fault at the far end must give at least this many times the breaker rating: branch breakers are the low magnetic type, 3 to 5 x
VD_BRANCH, VD_FEED, VD_RING, VD_TOTAL = 3., 3., 3.6, 5.   # % at most: branch circuit, all feeders together, both together (NEC 210.19 and 215.2 notes)
FLA = {40: (52, 290), 50: (65, 363), 60: (77, 435), 75: (96, 543), 100: (124, 725), 125: (156, 908), 150: (180, 1085), 200: (240, 1450), 250: (302, 1825), 300: (361, 2200)}      # hp: (full load A, locked rotor A) at 460 V, NEC tables 430.250 and 430.251(B)
hp_of = lambda kw: next((h for h in FLA if h >= kw/.746*.97), 300); SOFT = 3.      # soft starter for fire pumps holds the current to this many times full load
up = lambda v, L_: next((q for q in L_ if q >= v-1e-9), L_[-1])
def egc(b): return next((w for a, w in EGC if b <= a), '500')
def z_wire(w, n, L_): _, _, r, x, _ = WIRE[WI[w]]; return complex(r, x)*L_/1000/n
def amps(kw, v, ph, pf): return kw*1000/(v*pf*(SQ3 if ph == 3 else 1))
# ---------------------------------------------------------------- demand factors and power factors (mine: basis.py has none)
PF = dict(light=.95, socket=.95, equip=.92, it=.98, motor=.86, tx=.95)
DF_EQ = {'Crop hall': .9, 'Simulator room': .5, 'Repair shop': .4, 'Galley': .65, 'First aid': .5, 'Suit store': .4, 'Laboratory': .6, 'Laundry': .6, 'Workshop': .4, 'Hangar workshop': .4, 'Computer room': .9, 'Operations room': .9, 'Bridge': .9, 'Reactor control': .9, 'Flight control': .9, 'Medbay': .5, 'Hydroponics': .9, 'Hangar bay A': .5, 'Hangar bay B': .5, 'Telecom room': .9, 'Data riser': .9}
DF_MOTOR, DF_LIFT, DIV = .80, .5, .9     # running motors; lifts; coincidence between deck switchboards at a substation
IT = {'Computer room', 'Operations room', 'Bridge', 'Reactor control', 'Flight control', 'Telecom room', 'Data riser', 'Simulator room'}
OWN = {'Power room', 'Electrical room', 'Power riser', 'Switchgear room', 'Battery room'}   # their W/m2 in the basis is heat from this equipment itself, not a load
PLANT = {'Air handling room', 'Pump room', 'Plant room', 'Machinery room', 'Air plant', 'Wet riser', 'Aft riser', 'Tank room', 'Water plant', 'Recycling plant', 'Chiller room'}   # basis W/m2 used only while no loads_*.csv lists equipment in the room
CLS = {'life safety': 1, 'critical': 2, 'essential': 3, 'normal': 4}; CNAME = {1: 'Life safety', 2: 'Critical', 3: 'Essential', 4: 'Normal'}
# ---------------------------------------------------------------- rooms this trade uses for the big equipment
load()
def at(z, typ, x, y): """id of the room of this type nearest to a place: rooms are never named by a fixed number"""; return min((r for r in DK[z].rooms if r.type == typ), key=lambda r: math.dist(r.c.coords[0], (x, y))).id
_sd = lambda z, typ, x, y: {'A': at(z, typ, x, y), 'B': at(z, typ, -x, y)}
MSG = _sd(68, 'Plant room', 6.9, -297.6); FREE = {}; EPU = _sd(-4, 'Machinery room', 78.3, 304.5)
SUB = {'U': {'A': at(68, 'Power room', -6.4, 207.5), 'B': at(68, 'Power room', -6.3, 227.3)}, 'L': {'A': at(40, 'Power room', 18.8, 227.3), 'B': at(40, 'Power room', -9.4, 255.4)}, 'R': MSG, 'M': _sd(-4, 'Switchgear room', 37., 190.), 'C': _sd(-4, 'Switchgear room', 49., 171.)}; TSG = SUB['M']; GROUPS = 'ULMCR'      # U decks 1 to 6, L decks 7 to 13, M decks 23 to 38, C crop lights, R reactor housing
UPS = {'U': {'A': at(68, 'Power room', 6.4, 207.5), 'B': at(68, 'Power room', 6.1, 227.6)}, 'L': {'A': at(44, 'Power room', 6.1, 282.4), 'B': at(44, 'Power room', -9.4, 255.4)}, 'R': _sd(68, 'Plant room', 8., -341.), 'M': _sd(-4, 'Battery room', 75., 170.)}
REMOTE_R = {z: at(z, 'Plant room', -8., -412.1) for z in (80, 76, 72, 68)}; MINE = {*MSG.values(), *REMOTE_R.values(), *UPS['R'].values()}; HANGAR_BOARD = at(-60, 'Hangar workshop', 0., 234.)
for _q in (list(FREE.values()), [r for g in 'ULMC' for d in (SUB, UPS) if g in d for r in d[g].values()], [*MSG.values(), *REMOTE_R.values()], list(EPU.values()), [*MSG.values(), *UPS['R'].values()]): assert len(set(_q)) == len(_q), 'two uses for one room'
RISER = {'A': (-3.85, 217.3), 'B': (-3.85, 257.6), 'R': (-5.4, -271.9), 'C': (lambda r: r.c.coords[0])(next(r for r in DK[-48].rooms if r.type == 'Power riser'))}      # C: decks 24 to 36
RISER_Y = {'A': .10, 'B': 1.35, 'duct': 2.40, 'CA': .80, 'CB': 3.10, 'CU': 1.55}                         # where things begin in a riser closet, from the end away from the door: clear of the deck beams, which cross the closet at 0.68, 2.28 and 3.88
def riser_spot(k, what, l):
    """(x, y) of the middle of a busway, duct or ladder in riser closet k, l long along the wall: as on the enlarged plans of the closets"""
    b = min((r for d in DK.values() for r in d.rooms if r.type in ('Power riser', 'Aft riser')), key=lambda r: r.fp.distance(Point(RISER[k]))+r.fp.centroid.distance(Point(RISER[k]))).fp.bounds
    return ((b[0]+.1175 if what == 'B' else b[0]+.12 if what == 'duct' else b[2]-.10 if what[0] == 'C' else b[2]-.1175), b[1]+RISER_Y[what]+l/2)
Z = lambda rid: 92-4*int(rid[:2]); room = lambda rid: next(r for r in DK[Z(rid)].rooms if r.id == rid)
REACH = 120.     # m from a load centre to the far corner of a room; beyond this 120 V circuits get too thick, so a board goes out on the ring
@functools.lru_cache(None)
def centres():
    """load centres: [dict(code, z, main, rooms, elec={A: room, B: room}, tele=telecom room, group)]. One at the electrical room(s) of each deck and, on the long decks, more out along the ring (code letters D, E, F...)"""
    load(); out = []
    for z in sorted(DK, reverse=True):
        d = DK[z]
        for part in ('fwd', 'aft'):
            rs = [r for r in d.rooms if R.AREA_OF(r) == part and not (z == 0 and part == 'aft')]; E_ = [r for r in rs if r.type == 'Electrical room']; T_ = [r for r in rs if r.type == 'Telecom room']
            if not E_: continue
            pa = lambda p: min(E_, key=lambda r: math.dist(r.c.coords[0], p)); ea, eb = (pa(RISER['A']), pa(RISER['B'])) if part == 'fwd' and z > 0 else (E_[0], E_[-1]) if z not in (0, -4) else (min(E_, key=lambda r: abs(r.c.x)),)*2; base = f'{d.no:02d}'+('R' if part == 'aft' else ''); sites = [ea.id]; rr = functools.lru_cache(None)(lambda s, i, z=z: L.reach(z, s, room(i))); far = lambda r, S: min(min(rr(s, r.id) for s in S), rr(eb.id, r.id))
            cand = ([r for r in rs if r.type in ('Stores', 'Long store', 'Small store')] if z in (0, -4) else []) if part == 'fwd' else [r for r in rs if r.id == REMOTE_R[z]]
            first = [r for r in E_ if r.id not in (ea.id, eb.id)] if part == 'fwd' and z in (0, -4, -48, -52) else []      # real electrical rooms further out come before boards in stores
            while cand or first:
                bad = [r for r in rs if far(r, sites) > REACH]
                if not bad and not first: break
                n = min(first or cand, key=lambda c: (sum(far(r, sites+[c.id]) > REACH for r in rs), sum(far(r, sites+[c.id]) for r in rs)))
                if n in first: first.remove(n)
                elif n.id in sites: break
                sites.append(n.id)
            own = {r.id: min(sites, key=lambda s: min(rr(s, r.id), rr(eb.id, r.id) if s == ea.id else 1e9)) for r in rs}
            for i, s in enumerate(sites): out.append(dict(code=base+('' if i == 0 else 'CDEFGHJKLMNPQSTUVWXYZ'[i]), z=z, main=i == 0, parent=None if i == 0 else base, rooms=[r for r in own if own[r] == s], elec={'A': ea.id, 'B': eb.id} if i == 0 else {'A': s, 'B': s}, tele=T_[0].id, group='R' if part == 'aft' else 'U' if z >= 68 else 'L' if z > 0 else 'M', part=part))
    by = {c['code']: c for c in out}; by['03']['rooms'] += [r.id for r in DK[88].rooms]; out.append(dict(code='38', z=-60, main=False, parent='36', rooms=[r.id for r in DK[-60].rooms], elec={'A': HANGAR_BOARD, 'B': HANGAR_BOARD}, tele=at(-52, 'Telecom room', 0., 190.), group='M', part='fwd')); by['06R']['rooms'] += [r.id for r in DK[0].rooms if r.fp.centroid.y < 100]
    n = sum(len(c['rooms']) for c in out); assert n == sum(len(d.rooms) for d in DK.values()) == len({r for c in out for r in c['rooms']}), 'a room without a load centre'; return out
def centre_of(): return {r: c['code'] for c in centres() for r in c['rooms']}
def vert(z0, z1): return abs(z0-z1)
def reach3(src, r, p=None):
    """cable length in m from the door of a source room to a point in room r, over other decks if need be, ups and downs at the ends not included"""
    zs = Z(src); z = r.deck.z
    if z == zs: return L.reach(z, src, r, p)
    s = room(src); a, b = L.frame(r); o = R.door_point(r); inside = abs(np.dot(np.subtract(p, o), a))+abs(np.dot(np.subtract(p, o), b)) if p is not None else max(abs(np.dot(np.subtract(q, o), a))+abs(np.dot(np.subtract(q, o), b)) for q in r.fp.exterior.coords)
    v = RISER['R'] if s.fp.centroid.y < 0 else RISER['A'] if min(zs, z) > -40 else RISER['C']; g0, g1 = L.near(zs, v), L.near(z, v); h0 = L.dist(zs, L.tap(zs, src), g0)+L.stub(zs, s)+math.dist(g0, v)+vert(zs, z)
    if z == -60: f = lambda q: abs(q[0]-v[0])+abs(q[1]-v[1])+6; return h0+(f(p) if p is not None else max(f(q) for q in r.fp.exterior.coords))
    return h0+math.dist(g1, v)+L.dist(z, g1, L.tap(z, r.id))+L.stub(z, r)+inside
AFT_WAY = (0., -420.)                                                                                # ways of the engine plants: a 2 h duct beside stairs L from the reactor housing down to decks 15, 23, 30 and 35. The stair itself takes only its own lights
def via_(z, p, zs):
    """the riser a cable takes from a board on deck height zs to a place on another deck"""
    return AFT_WAY if p[1] < -350 and z < 64 else RISER['R'] if p[1] < -60 else RISER['A'] if min(zs, z) > -40 else RISER['C']
def reach_pt(src, z, p):
    zs = Z(src); s = room(src); g = L.near(z, p)
    if z == zs: return L.dist(z, L.tap(z, src), g)+L.stub(z, s)+math.dist(g, p)
    v = AFT_WAY if p[1] < -350 and z < 64 else RISER['R'] if s.fp.centroid.y < 0 else RISER['A'] if min(zs, z) > -40 else RISER['C']; g0, g1 = L.near(zs, v), L.near(z, v); return L.dist(zs, L.tap(zs, src), g0)+L.stub(zs, s)+math.dist(g0, v)+math.dist(g1, v)+vert(zs, z)+L.dist(z, g1, g)+math.dist(g, p)
HALL2 = ('PRH-', 'OXR-', 'SHT-', 'CIS-', 'JMP-', 'ENS-', 'ENP-26-', 'RCH-', 'SNP-', 'PSG-', 'RBT-', 'LDH-', 'LDB-', 'LDO-', 'RSB-')      # lights and sockets of the halls V08 to V16 and of the floor of the reactor hall; sodium pumps on the roof
JFAN = [('JAU-32-1', 'Air unit of the jump drive hall', 3.5, 'B'), ('EAU-32-S1', 'Air unit of an energy hall', 1.75, 'A'), ('EAU-32-P1', 'Air unit of an energy hall', 1.75, 'B')]      # one fan a hall stays on the net of the ship (set M); taken from here as long as loads_M.csv does not have them
def at_hall(t, dk=''):
    """middle of the place of a machine in the halls V08 to V13, (x, y, height)"""
    if t[:4] in ('GR-A', 'GR-B') and t[3:5] in CE.GR: return (*CE.GR[t[3:5]][:2], -32.)
    if t.startswith('SHP'): return (-75., -381.4, -24.)
    if t[:5] == 'SU-29': n_ = int(t[6]); return ((60. if n_ < 5 else -60.), (-309. if n_ % 2 else -379.), -24.)
    if t[:4] == 'LPB-': return (47. if t[-1] == 'S' else -47., -350., 30.)
    if t[:4] == 'LPM-': n_ = int(t[4]); return ((47., 47., -47., -47.)[n_-1], (-341., -360.)[(n_-1) % 2], 30.)      # lead pumps under the ceiling, set M, 31 December
    if t[:4] == 'LXB-': return LXB_AT[int(t[-1])-1]      # emergency blowers of the lead exchangers, 3D CAD set 212e3b8
    if t[:4] == 'SGP-': return SGP_AT[t[4:]]      # set M, 31 December
    if t[:4] == 'LXF-': n_ = int(t[-1]); return ((62., -62., 62., -62., 34.)[n_-1], (-312., -312., -376., -376., -342.)[n_-1], -24. if n_ < 5 else -32.)      # units for lead dust, M-263; places not read from set M
    if t[:6] == 'HCWP-29'[:6]: return ((60., 60., -60., -60.)[int(t[-1])-1], -381., -24.)      # cold bay, place of set M not read yet
    if t.startswith('NC') and '-32-' in t: n_ = int(t[-1]); return ((1 if n_ < 3 else -1)*(42.6 if 'P-' in t else 38.6 if n_ % 2 else 40.7), -381.8 if 'P-' not in t else -382.6 if n_ % 2 else -381., -24.)      # set M, 31 December
    e = -1 if '-P' in t or t[:5] == 'LP-32' and t[-1] in '456' or t in ('SU-32-4', 'OP-32-2') else 1
    for k, p in (('JAU', (34., -259.6, -36.)), ('EAU', (e*154., -106., -36.)), ('HXF', (e*73.7, -262., 24.)), ('OXF-21', (-21., -297., 8.)), ('OXF-32', (25., -298.6, -36.)), ('LKF-17', (e*40.5, -297.3, 24.)), ('LKF-32', (e*40.5, -297.3, -36.)), ('TUF', (20.4, -390., 39.)), ('CVF', (19.6, -390., -48.)), ('LP', (e*48.8, -268., -36.)), ('OP', (e*21.8, -294.4, -36.)), ('SU-15', (19.2, -389., 32.)), ('SU-32', (e*46., -298., -36.)), ('SU-35', (40., -383., -48.)), ('DV-32', (60., -300., -36.)), ('DV-30', (60., -400., -24.)), ('DV-15', (0., -400., 32.)), ('DV-35', (0., -400., -48.)), ('CP-32-3', (39.2, -262., -24.)), ('CP-32', ((-1 if t == 'CP-32-2' else 1)*39.2, -284., -24.)), ('GA', (0., -310., 72.))):      # valve panels: 16 and 38 m aft of y -300 in the heat halls, controls_prop.SAFE; the length of the way counts only the distance from there
        if t.startswith(k): return p
    d = int(float(dk or 32)); return (0., -400., 92.-4*d) if d in (15, 30, 35) else (0., -297., 92.-4*d)
def hall_m(src, p):
    """m of cable from a board of deck 6 aft to a place in the halls V08 to V13. Down the aft riser to deck 23, through the reactor gallery and the hot bay to the propellant halls; from the corridor of deck 23 up or down to the oxygen rooms; down the way beside stairs L to tunnel and cistern"""
    x, y, z = p; s = room(src)
    if z in (-23., -23.2): return abs(abs(s.c.x)-14.)+abs(s.c.y+304.25)+95.+20.+(41. if y > -350. else 79.)+4.+abs(x)-37.+12.      # emergency blowers and their water pumps: the way drawn in elec_devices.special
    if abs(x) > 140. and y > -160.: return reach_pt(src, 0, RISER['R'])+90.+(83.-30.)+59.+(369.-150.)+abs(y+150.)+abs(z)+15.      # energy halls: hot bay, pylon, along the nacelle drive
    if z > 60: return reach_pt(src, Z(src), (x, y))+10.+abs(z-Z(src))
    if y > -385. and z == -32.: return reach_pt(src, 0, RISER['R'])+32.+32.+abs(x)+abs(y+304.)+20.      # floor of the reactor hall: corridor of deck 23, down the forward wall
    if y < -302.: return abs(s.c.x)+abs(s.c.y+420.)+abs(Z(src)-z)+abs(x)+abs(y+420.)+20.
    a = reach_pt(src, 0, RISER['R'])
    return a+(math.dist(RISER['R'], (8., -300.)) if abs(x) < 42 else 30.+34.+25.+abs(abs(x)-60.)+27.)+(abs(abs(x)-8.) if abs(x) < 42 else 0.)+abs(y+300.)+abs(z)+15.
def to_at(src, p):
    """m from the door of a room to a place (x, y, height), which may be in a hall away from every corridor"""
    s = room(src); zs = Z(src); z = min(DK, key=lambda z: abs(z-p[2])); g = L.near(z, p[:2]) if DK[z].paths else None
    if g is not None and abs(z-p[2]) < 2 and math.dist(g, p[:2]) < 6 and not (z == 0 and g[1] < -350): return reach_pt(src, z, p[:2])
    return abs(s.c.x-p[0])+abs(s.c.y-p[1])+abs(zs-p[2])+20.
FACP_LOBBY, FACP_AT = (17, 21, 32), (10., -269.)          # decks and place of the fire alarm panels FACP-17, -21 and -32 of set F: fed like the other panels, from the life safety board A of the nearest load centre
def home(C, z, p):
    """the load centres that may feed a point of a corridor, a stair or a hall"""
    if p[1] < -60 and z < 68: return [c for c in C if c['code'] == '06R']
    return [c for c in C if c['z'] == z and (c['part'] == 'aft') == (p[1] < 0 and z > 0)] or ([c for c in C if c['z'] == -4 and not c['main']] if -40 < z < 0 else [c for c in C if c['code'] == ('03' if z == 88 else '13' if 0 < z-30 < 10 else '23' if z > 0 else '38')])      # decks 25 and 29: the nearest outer centre of deck 24; the ladder in front of the main Electrical room is full
# ---------------------------------------------------------------- big loads after 31 December
OP = dict(tag='OP-32', shaft=1452., at80=1056., motor=1700., rpm=1790, coup=1., eff=.965, drive=.97, tx=.985, pf=.95, aux=1.1, run_h=4., rooms={'A': '06RS06', 'B': '06RP03'}, at={'A': (24.6, -295., -33.), 'B': (-24.6, -295., -33.)})      # oxygen feed pumps of the rear engines, numbers of set P (P-229, P_rear_points.csv): kW at the shaft of the pump at full push and at 80 %, motor, straight shaft with a double seal, so no loss in a coupling (set P); motor, drive and transformer: assumed. Power factor of the drive with an active or 24-pulse rectifier, assumed
OP_KW = OP['motor']/OP['eff']/OP['drive']/OP['tx']       # kW one pump takes from the 13.8 kV when its motor gives all it can: this is what the net is sized for
op_kw = lambda shaft: shaft/OP['coup']/OP['eff']/OP['drive']/OP['tx']
LXB_AT = [(k*x, y, -23.) for k in (1, -1) for x, y in ((54., -343.), (60., -343.), (61.5, -360.5), (77.5, -359.))]
SGP_AT = {'SA': (66., -343., -23.2), 'SB': (69.5, -343., -23.2), 'PA': (-66., -343., -23.2), 'PB': (-69.5, -343., -23.2)}
LATE31 = [(f'LPB-6-{s}', f'Lead pumps {w}: brakes, power holds them open, and pumps of the seal gas, standby: kW waits for set M', '', 3., 1, a) for s, w, a in (('S', 'starboard', 'A'), ('P', 'port', 'B'))]+[('RCC-N', 'Charger of the reactor cooling group N, 60 kW', '06RP06', 60., 1, 'B'), ('RCC-S', 'Charger of the reactor cooling group S, 60 kW', '06RS03', 60., 1, 'A')]+[(f'NCF-36-{i+1}', 'Nitrogen fan under the cistern, M-269, 20 kW every day, 33 after a dump'+(', standby' if i else ''), '', 45., 1, 'AB'[i]) for i in range(2)]+[(f'GLP-36-{i+1}', 'Glycol pump of the nitrogen loop, M-269'+(', standby' if i else ''), '', 7., 4, 'AB'[i]) for i in range(2)]+[(f'LPR-29-{k}', 'Lead pump at a tenth of its flow for the reactor cooler, standby (only after a stop when the plates are lost)', '', 15., 1, s) for k, s in (('S', 'A'), ('P', 'B'))]+[(f'FSB-24-{s}', f'Charger of the start battery for fuel cell unit {s}, E-721', '', 10., 1, s) for s in 'AB']+[(f'THR-{i+1}', 'Thruster pod for the flat turn, E-722: heaters every day, valves and igniters in the turn', r, 1., 1, s) for i, (r, s) in enumerate((('23ES13', 'A'), ('23ES13', 'A'), ('23EP13', 'B'), ('23EP13', 'B'), ('06RC23', 'A'), ('06RC23', 'A'), ('06RC23', 'B'), ('06RC23', 'B')))]+[(f'SRV-36-{i+1}', 'Relief valve of the shield tank DN300: heater of pipe, valve and mouth, E-722', '06RC09' if i % 2 == 0 else '06RC08', 1., 1, 'AB'[i % 2]) for i in range(8)]+[(f'THP-32-{k}', 'Pumps of the thrusters, oxygen and hydrogen, set P, standby (only to start and to stop the turn)', '', 26., 1, s) for k, s in (('S', 'A'), ('P', 'B'))]+[(f'BK-32-{s}{i}', f'Boiler of the life {w}, fuel cell unit {u}, on the start battery, standby (only while the unit runs)', '', 2., 1, u) for s, u in (('S', 'A'), ('P', 'B')) for i, w in ((1, 'drum, oxygen'), (2, 'drum, oxygen, spare'), (3, 'tank, hydrogen'), (4, 'tank, hydrogen, spare'))]+[(f'LXB-29-{i+1}', f'Emergency blower of the lead exchanger shells, {w}, standby: one a bay runs, 35 kg/s fore, 30 aft', '', 90., 1, 'AB'[i % 2]) for i, w in enumerate(f'{a} {b}, {n}' for a in ('starboard', 'port') for b in ('fore', 'aft') for n in ('first', 'second'))]+[(f'SGP-{q}', f'Water pump of the emergency blowers, closed loop to the fore half of the shield tank, {w}, 8 kW, set M, standby', '', 8., 1, q[1]) for q, w in (('SA', 'starboard'), ('SB', 'starboard'), ('PA', 'port'), ('PB', 'port'))]+[(f'HCWP-29-{i+1}', f"Condenser water pump of the cold bay, {('starboard', 'port')[i//2]}"+(', standby' if i % 2 else ''), '', (17., 22.7)[i//2], 4, 'AABB'[i]) for i in range(4)]+[('SHP-29-1', 'Heat pump of the shield tank, port cold bay, only while the arc furnace is off', '', 136., 4, 'B'), ('SHPP-29-1', 'Shield water pump of the heat pump', '', 2.5, 4, 'B')]+[(f'LXF-29-{i+1}', 'Extract with filter for lead dust, '+w, '', 4., 4, 'AB'[i % 2]) for i, w in enumerate(('hall starboard, fore', 'hall port, fore', 'hall starboard, aft', 'hall port, aft', 'reactor hall'))]+[('RP-23-1', 'Refill pump, list of set P', '', 4., 3, 'A'), ('RP-23-2', 'Refill pump, list of set P, standby', '', 4., 3, 'B')]+[(f'SXF-29-CST{k}', 'Smoke fan of the dock of the cold store, standby (runs only in a fire)', '24EM02', 18.268, 3, 'AB'[i]) for i, k in enumerate('CD')]+[(f'LPM-{i+1}J', 'Small motor of a lead pump, a tenth of the flow, standby (only for a start)', '', 15., 4, 'AABB'[i]) for i in range(4)]+[(f'NH3P-A-{i+1}', 'Ammonia pump of the aft radiators, M-261, outside'+(', standby' if i % 2 else ''), '', 37., 3, 'AABB'[i]) for i in range(4)]      # chargers of the two groups of E-716; pumps of sheet M-254, taken from here as long as loads_M.csv does not have them
import elec_devdata as DEV; LATE31 += DEV.late()      # airlocks, sensor bays, hangar mouths and the other devices of the list of 31 December
AUX_KW = 480.      # 500 before: 20 a side taken off on 31 December for the nitrogen fan and the glycol pump under the cistern, M-269, the start batteries, the heaters of the thruster pods and of the eight relief valves of the shield tank
#      # kW a side, allowance for the auxiliaries of the reactor. The first of them has a name now: 11.5 kW a side of heating and magnets at the dump valves of the lead (3D CAD set), so the rest is smaller by that
ENG_KW = 350.      # kW a side, allowance of the engine plants not yet on a list. Was 400: 50 a side taken off on 31 December for the heating of the sodium channels, units for lead dust, the stronger ammonia pumps of M-261 and the boxes of their valves, refill pumps, drives of the dishes, passage lamps, robot, pod chargers (rule of the Captain: no new load without a load taken off)
POD_KW = .5; HD29 = {1: (44.5, 264.6), 2: (-44.5, 264.6), 3: (38.5, 173.6), 4: (-38.5, 173.6)}      # kW of the charger of one escape pod, assumed, four a room; powered doors of the cold store and of the fore stores
def late(out, t_):
    """the oxygen pumps hang on 13.8 kV: only their helpers stay on 480 V, whatever the list of set P says"""
    out[:] = [q for q in out if not (q['tag'].startswith('NH3P-A-') and q['kw'] < 37.) and not q['tag'].startswith(TWICE_M)]; t_ = {q['tag'] for q in out}      # three pumps of 25 kW until M-261: the list of set M has four of 40 kW now, they are taken from there
    for q in out:
        if q['tag'].startswith('SGP-'): q.update(room='', cls=1, standby=True, name=q['name']+', standby (only while the emergency blowers run: counted in full on E-714, E-720, E-721)')      # as this set had them before set M listed them
        if q['tag'].startswith(('JPO-32', 'JPH-32')): q.update(motor=True, standby=True, side=q['side'] if q['tag'].endswith('1') else 'BA'['AB'.index(q['side'])], name=q['name']+', standby (only to start and to stop the turn: counted in full on E-721)')      # set P, P-244: one oxygen and one hydrogen pump a side run, for 24 h
        if q['tag'].startswith('BK-32-'): q.update(standby=True, name=q['name']+', standby (only while the unit runs: counted on E-721)')
        if q['tag'].startswith('WFP-'): q.update(standby=True, name=q['name']+', standby (runs only in a fire, with its smoke fan)')      # set F: as the smoke fans SXF of set M; the two of one fire are in the fire case of E-713
        if q['tag'].startswith(COLDBAY): q['room'] = ''; q['deck'] = '29'      # the list of set M gives the room of their panel; they stand in the cold bays
        if q['tag'].startswith('OP-32'): q.update(kw=OP['aux'], v=480, ph=3, cls=3, side='A' if q['tag'].endswith('1') else 'B', name=f"Helpers of the oxygen pump {q['tag']}: oil, heater of the motor at rest, cooling of its drive. The motor of {OP['motor']:,.0f} kW is on 13.8 kV, E-715")
    return [dict(tag=t, name=n, room=r, deck=str(int(r[:2])) if r else '23', kw=k, v=480, ph=3, cls=c, side=s, motor=not r or t[:3] in ('SXF', 'THR', 'SRV', 'ALP', 'HSH', 'CHH'), src='E', at=None, standby='standby' in n) for t, n, r, k, c, s in LATE31 if t not in t_ and not (t.startswith('THP-32') and any(x.startswith('JPO-32') for x in t_))]+[dict(tag=f'POD-{r.id}'+('/2' if j else ''), name='Chargers, hatch drives and lamps of four escape pods'+(', second feed from the other side, standby' if j else ''), room=r.id, deck=str(d.no), kw=4*POD_KW, v=208, ph=3, cls=1, side='AB'[(r.fp.centroid.x < 0) ^ j], motor=False, src='E', at=None, standby=bool(j)) for d in DK.values() for r in d.rooms if r.type == 'Escape pods' for j in (0, 1)]+[dict(tag=f'XV-24-{i+1}', name=f'{g} gas to the fuel cells, valve at the end of the outside line: 24 V magnet holds it open, spring shuts it; charger of the battery of its unit', room=r, deck='24', kw=.03, v=120, ph=1, cls=1, side=sd, motor=False, src='E', at=None, standby=False) for i, (g, r, sd) in enumerate((('Hydrogen', '24ES07', 'A'), ('Hydrogen', '24EP07', 'B'), ('Oxygen', '24ES07', 'A'), ('Oxygen', '24EP07', 'B'))) if f'XV-24-{i+1}' not in t_]+[dict(tag=f'HD-29-{i}', name='Powered pressure door 3.18 x 3.60 of the halls on deck 29', room=min((r for r in DK[-4].rooms if r.type == 'Electrical room'), key=lambda r: math.dist((r.c.x, r.c.y) if hasattr(r.c, 'x') else (r.fp.centroid.x, r.fp.centroid.y), (x, y))).id, deck='24', kw=1.5, v=208, ph=3, cls=1, side='AB'[x < 0], motor=True, src='E', at=(x, y, -23.), standby=False) for i, (x, y) in HD29.items()]
# ---------------------------------------------------------------- loads of the other trades
COLDBAY = ('SHP',)
VALVES = ('FV-', 'XV-')
FC_WAIT = ('CH-24-2', 'CH-24-3')      # chillers that do not start again while only fuel cells run: they wait for a generator set, so that both units keep 5 % of their cooling limit. One on each side
PUSH_CH = 'CH-24-4'      # chiller that goes off by wire with steps 0 and 1 when a generator set is lost during a push
def fc_wait(s): return sum(l.kw*l.df for l in model()['big'] if l.tag in FC_WAIT and l.board[-1] == s)*DIV
TWICE_M = ('SGB-', 'NCF-34')      # machines that the list of set M names a second time under a new tag: the eight emergency blowers of the lead shells are LXB-29-1 to 8 here and in set C (motors of 90 kW; 83 and 52 kW running), the two nitrogen fans under the cistern NCF-36-1, -2 (45 kW motors). One feeder each, under the older tag: open point
GONE = ('GR-06R', 'GOP-RP', 'GOP-RS', 'JHWP-32')      # panels and oil pumps of the generator rooms on deck 6, which are gone; for lists of other sets that still have them. JHWP: water pumps of the helium compressors of the jump drive, they hang with these on TX-JD, elec_jump
def others(quiet=False):
    """rows of loads_*.csv, and an estimate for every trade that has not written one yet"""
    out = []; have = set()
    for f in sorted(glob.glob(f'{SCH}/loads_*.csv')):
        k = os.path.basename(f)[6:-4]
        if k == 'E': continue
        have.add(k[0])
        for q in csv.DictReader(open(f)):
            if not q.get('tag') or (q.get('side') or '').strip() == 'JD' or q['tag'].startswith(GONE) or (q.get('volts') or '').strip().lower() == 'by set e': continue      # volts 'by set E': the list names a load that set E feeds itself and has already (main motors of the oxygen pumps, 13.8 kV, E-715). Side JD hangs on the transformer of the jump drive, not on the net of the ship
            es = 'normal' if q['tag'].startswith('WH-13') else (q.get('essential') or 'normal').strip().lower(); fl = lambda v, d=0.: float(v) if str(v).strip() not in ('', 'None') else d; v = int(fl(q.get('volts'), 480)); v = 480 if v in (460, 480, 440, 277) and int(fl(q.get('phases'), 3)) == 3 else v; ph = int(fl(q.get('phases'), 3)); v = 208 if ph == 3 and v < 400 else v; v = 277 if ph == 1 and v > 240 else 120 if ph == 1 else v
            out.append(dict(tag=q['tag'], name=q['name'], room=(q.get('room') or '').strip(), deck=(q.get('deck') or '').strip(), kw=fl(q['kw']), v=v, ph=ph, cls=next((c for n, c in CLS.items() if es.startswith(n[:6])), 4), side=(q.get('side') or 'A').strip().upper().replace(' ', ''), motor=(q.get('motor') or '').strip().lower().startswith('y'), src=k, at=tuple(float(q[c]) for c in 'xyz') if q.get('x') and q.get('z') else None, standby='standby' in q['name'].lower() or 'stand-by' in q['name'].lower()))
    t_ = {q['tag'] for q in out}; out += [dict(tag=t, name=n+', stays on the net of the ship', room='', deck='32', kw=k, v=480, ph=3, cls=1, side=s, motor=True, src='M', at=None, standby=False) for t, n, k, s in JFAN if t not in t_ and 'M' in have]
    out += [dict(tag=f'GR-{g}', name=f'Release panel argon and sodium alarm, cell {g}, reactor hall', room='', deck='32', kw=.3, v=120, ph=1, cls=1, side=g[0], motor=False, src='F', at=None, standby=False) for g in CE.SETS if f'GR-{g}' not in t_ and 'F' in have]      # as long as loads_F.csv does not have them
    out += late(out, t_)
    if 'M' not in have:
        quiet or print('WARNING loads_M.csv is missing: chillers, pumps and fans are estimated from basis.loads')
        for g, z0, rooms in (('U', -4, (at(-4, 'Chiller room', 49., 190.), at(-4, 'Chiller room', -49., 190.))), ('R', 68, (at(68, 'Plant room', 7., -311.), at(68, 'Plant room', -7., -311.)))):
            q = [B.loads(r) for d in DK.values() for r in d.rooms if (r.fp.centroid.y < 0) == (g == 'R')]; heat = sum(x['sensible']+x['latent'] for x in q)/1000
            for i in range(3): out.append(dict(tag=f'CH-EST-{g}{i+1}', name='Chiller (estimate)'+(' standby' if i == 2 else ''), room=rooms[i % 2], deck='', kw=heat/2/4.5, v=480, ph=3, cls=2, side='AB'[i % 2], motor=True, src='est', standby=i == 2)); out.append(dict(tag=f'P-EST-{g}{i+1}', name='Chilled water pump (estimate)'+(' standby' if i == 2 else ''), room=rooms[i % 2], deck='', kw=heat*.012, v=480, ph=3, cls=2, side='AB'[i % 2], motor=True, src='est', standby=i == 2))
        for d in DK.values():
            for part in (True, False):
                rs = [r for r in d.rooms if (r.fp.centroid.y < 0) == part]; ah = [r for r in rs if r.type == 'Air handling room']; fl_ = sum(B.loads(r)['supply'] for r in rs)/1000
                for i, r in enumerate(ah): out.append(dict(tag=f'AHU-EST-{r.id}', name='Air handling unit fans (estimate)', room=r.id, deck=str(d.no), kw=round(fl_/len(ah)*1200*2/.6/1000, 2), v=480, ph=3, cls=2, side='AB'[i % 2], motor=True, src='est', standby=False))
                for r in rs:
                    c = B.loads(r)['coil']
                    if c: out.append(dict(tag=f'FCU-EST-{r.id}', name='Fan coil unit (estimate)', room=r.id, deck=str(d.no), kw=round(max(.05, c*.00035), 3), v=120 if c*.00035 < 1 else 480, ph=1 if c*.00035 < 1 else 3, cls=B.room(r)['power'], side='A', motor=True, src='est', standby=False))
    if 'P' not in have: quiet or print('WARNING loads_P.csv is missing: plumbing equipment is not included')
    if 'F' not in have: quiet or print('WARNING loads_F.csv is missing: fire pumps are not included')
    if 'T' not in have: quiet or print('WARNING loads_T.csv is missing: racks are taken from the basis W/m2')
    return out, have
# ---------------------------------------------------------------- the model
def key():
    h = hashlib.sha1(repr([i for i, _ in refuge_list()]).encode())
    for f in [__file__, DEV.__file__, f'{SCH}/A_door_drive.csv', f'{SCH}/A_windows.csv', CE.__file__, L.__file__, B.__file__, K.G.__file__, R.__file__, f'{K.G.SRC}/deck_plan.json', f'{K.G.SRC}/layout.json', *sorted(glob.glob(f'{SCH}/loads_*.csv'))]:
        if not f.endswith('loads_E.csv'): h.update(open(f, 'rb').read())
    return h.hexdigest()[:16]
_M = {}
def model(quiet=False):
    if _M: return _M
    load(); k = key(); f = f'{SCH}/.elec.pkl'
    if os.path.exists(f):
        try:
            q = pickle.load(open(f, 'rb'))
            if q['key'] == k: _M.update(q); return _M
        except Exception: pass
    q = build(quiet); q['door'] = {d.tag: (d.brk, d.board) for d in DEV.doors()}; q['side_'] = {l.tag: l.side for l in q['loads'] if l.tag}; q['tray'] = trays(q); q['key'] = k; os.makedirs(SCH, exist_ok=True); t = f'{f}.{os.getpid()}'; pickle.dump(q, open(t, 'wb')); os.replace(t, f); L.keep(); _M.update(q); return _M
class P(dict):
    __getattr__ = dict.__getitem__
    def __setattr__(s, k, v): s[k] = v
BUS_CU = {800: (.047, .022, 100), 1000: (.038, .018, 115), 1200: (.031, .015, 130), 1350: (.027, .013, 140), 1600: (.022, .011, 165), 2000: (.018, .009, 200)}      # copper plug-in busway laid flat: ohm per km, ohm per km, width mm. Usual catalogue values
BUS_D = {225: (.24, .075, 75), 400: (.125, .045, 75), 600: (.078, .032, 85), **BUS_CU}      # deck busways: the small frames as well
def up24(rid):
    """deck 23 is fed from the trunks of deck 24, straight up through a fire-stopped sleeve between the two corridors: (node below, node above, metres left along deck 23)"""
    t = L.tap(0, rid); n = L.near(-4, t); m = L.near(0, n); return n, m, math.dist(n, m)+L.dist(0, m, t)
def outer(rid, s): x = room(rid).fp.centroid.x*(1 if s == 'A' else -1); return x >= 55                     # the end boards and halls on a side's own outer corridor hang on substation C, the others on substation M
def trunk_tap(rid, s):
    """where a board or hall leaves the trunk on deck 24, and the length of the cable from there"""
    z = Z(rid); r = room(rid)
    if z == -4: return L.tap(-4, rid), L.stub(-4, r)+8.
    if z == 0: n, m, d = up24(rid); return n, d+vert(-4, z)+L.stub(0, r)+10.
    q = RISER['C'] if z < -40 else RISER[s]; z1 = -52 if z == -60 else z; return L.near(-4, q), vert(-4, z)+(L.dist(z1, L.near(z1, q), L.tap(z1, rid)) if z != -60 else math.dist(q, r.fp.centroid.coords[0])+6.)+(L.stub(z1, r) if z != -60 else 0.)+20.
def trunks(S, dfeed, Q, grow):
    """the busways of deck 24: from substations M and C along the corridors to the boards and the crop halls: {tag: P(edges {(node, node): A}, frames, ...)}. Current of a piece: normal running with the crop lights, or one side lost without them, whichever is larger"""
    out = {}
    for g in 'MC':
        for s in 'AB':
            u = S[f'USS-{g}-{s}']; g0 = L.tap(-4, u.room); N = collections.Counter(); F = collections.Counter(); CR = collections.Counter(); T = [(x, trunk_tap(Q[x.board].room, s), x.normal*DIV, x.full*DIV) for x in dfeed.values() if x.uss == u.tag]+[(l, (L.tap(-4, l.room), 0), l.kw*l.df/l.pf, 0.) for l in grow if l.board == u.tag]; k = 1000/(480*SQ3)
            W0 = L.near(-4, (68. if s == 'A' else -68., 190.))      # substation C leaves by the outer corridor, so that its busway never lies beside that of substation M
            for x, (n, _), a, b in T: p = L.path_between(-4, g0, n) if g == 'M' else L.path_between(-4, g0, W0)+L.path_between(-4, W0, n)[1:]; x.way = [tuple(sorted(e)) for e in zip(p, p[1:])]; [N.update({e: a*k}) or F.update({e: b*k}) or CR.update({e: a*k*(b == 0)}) for e in x.way]
            E = {e: max(N[e], F[e]) for e in N}; fr = {e: next((f for f in BUS_CU if f >= max(N[e]+B.SPARE*(N[e]-CR[e]), F[e])), 9999) for e in E}; top = max(sum(a*(1 if b == 0 else 1+B.SPARE) for *_, a, b in T), sum(b for *_, b in T))*k; src = next((f for f in BUS_CU if f >= top), 1600)      # the crop lights do not grow: their number follows from the floor
            for f in fr: fr[f] = 1600 if fr[f] == 9999 else fr[f]
            bz = lambda e: complex(*BUS_CU[fr[e]][:2])*math.dist(*e)/1000
            for x, *_ in T: x.bus_z = sum(map(bz, x.way), complex(*BUS_CU[src][:2])*.02); x.bus_vd = sum(100*SQ3*E[e]*(bz(e).real*.93+bz(e).imag*.37) for e in x.way)/480+100*SQ3*top*BUS_CU[src][0]*.02/480
            out[f'BW-{g}-{s}'] = P(tag=f'BW-{g}-{s}', uss=u.tag, side=s, z=-4, edges=E, normal=dict(N), lost=dict(F), frames=fr, frame=max([src, *fr.values()]), amps=max(max(E.values()), sum(a for *_, a, _ in T)*k, sum(b for *_, b in T)*k), need=max(top, *[max(N[e]+B.SPARE*(N[e]-CR[e]), F[e]) for e in E]), length=sum(math.dist(*e) for e in E)+20., boards=sorted(x.board for x, *_ in T if 'uss' in x), halls=sorted(l.tag for l in grow if l.board == u.tag), kw=sum(l.kw for l in grow if l.board == u.tag), vd=max(x.bus_vd for x, *_ in T))
    return out
def ups_trunk(u, Q):
    """UPS M: one trunk cable on each side with a fused tap box at each board, in place of a cable of its own for every board"""
    u.trunk = {}
    for s in 'AB':
        g0 = L.tap(-4, u.rooms[s]); A = collections.Counter(); w_ = {}
        for t in u.boards: p = L.path_between(-4, g0, trunk_tap(Q[t].room, s)[0]); w_[t] = [tuple(sorted(e)) for e in zip(p, p[1:])]; [A.update({e: Q[t].kva*DIV*1000/(480*SQ3)}) for e in w_[t]]
        for up_ in range(9):
            W_ = {}
            for e, a in A.items():
                n = 1 if a*1.25 <= 380 else 2; i = min(next(i for i, w in enumerate(WIRE) if w[1]*n >= max(a*1.25, 60))+up_, WI['500']); W_[e] = (WIRE[i][0], n)
            vd = {t: sum(100*SQ3*A[e]*(z_wire(*W_[e], math.dist(*e)).real*.95+z_wire(*W_[e], math.dist(*e)).imag*.3) for e in w_[t])/480 for t in u.boards}
            if max(vd.values()) <= 2.2: break
        u.trunk[s] = P(edges=dict(A), wires=W_, way=w_, vd=vd, length=sum(math.dist(*e) for e in A), top=max(A.values()))
def ups_riser(g, s): return RISER['R'] if g == 'R' else RISER['B'] if g == 'L' and s == 'B' else RISER['A']      # the lower tower has a riser for each side
def ups_up(p, s='A'):
    """the big UPS boards of deck 5 aft: their feeders go straight up from the UPS rooms on deck 6 into the corridor of deck 5, not by the riser"""
    return L.near(p.z, L.tap(68, UPS['R'][s])) if p.code in ('05R', '05RD') and p.kind == 'UB' and not p.get('loc') else None
def panel(P_, tag, **k): P_[tag] = P(tag=tag, circuits=[], loads=[], subs=[], **k); return P_[tag]
HOSTS = {'Stores': 0, 'Long store': 0, 'Small store': 0, 'Deep store': 0, 'Parts store': 0, 'Warehouse': 0, 'Cleaners room': 0, 'Workshop': 2, 'Washroom': 3, 'Locker room': 3, 'Plant room': 0, 'Machinery room': 0, 'Laundry': 3, 'Air handling room': 3}      # whose corridor wall a board closet goes into first; m of extra cable it may cost to spare any other room
NOHOST = {'Storm shelter', 'Vault', 'Cold room', 'Crop hall', 'Escape pods', 'Tank room', 'Reactor control', 'Bridge', 'Electrical room', 'Telecom room', 'Power room', 'Battery room', 'Switchgear room', 'Power riser', 'Data riser', 'Wet riser', 'Aft riser', 'Quarantine room', 'Medbay', 'First aid', 'Pump room', 'Freight lobby'}
CLOSET = {'N': (1.90, .55), 'C': (2.30, .55), 'U': (1.90, .55)}; NEAR_, CAP_ = 15., 32.      # board closet in the corridor wall, width and depth; rooms this near stay on the boards of the electrical room; poles for one closet
@functools.lru_cache(None)
def niche(rid, w):
    """a clear piece of corridor wall of a room, w long and off the door: (middle, direction along the wall, direction into the room) or None"""
    r = room(rid); hall = r.deck.hall.buffer(.45); I = list(r.fp.exterior.coords); best = None; dp = Point(R.door_point(r)); keep = (r.door[1]/2 if r.door else 0)+.25
    for a, b in zip(I, I[1:]):
        g = LineString([a, b]).intersection(hall)
        if g.geom_type != 'LineString' or g.length < w+.2: continue
        g = g.difference(dp.buffer(keep+.05))
        for q in getattr(g, 'geoms', [g]):
            if q.length < w+.2: continue
            c = np.array(q.interpolate(min(max(q.project(dp), w/2+.1), q.length-w/2-.1)).coords[0]); t = np.subtract(b, a)/math.dist(a, b); n = np.array((-t[1], t[0])); n = n if r.fp.contains(Point(c+n*.4)) else -n; body = Polygon([c-t*w/2+n*.02, c+t*w/2+n*.02, c+t*w/2+n*.55, c-t*w/2+n*.55])
            if r.fp.buffer(.03).contains(body) and (best is None or Point(c).distance(dp) < best[0]): best = (Point(c).distance(dp), tuple(c), tuple(t), tuple(n))
    return best and best[1:]
HALL_DF = {'DR-DISH': .1, 'LP-': .1, 'OP-': .5, 'RCC-': .05, 'FSB-': .05, 'THR-': .4, 'SRV-': 1., 'NCF-': 20/45, 'POD-': .25, 'HD-29': .05, 'SU-': .1, 'CVF': 0., 'XV-': 0., 'SHP': 0., 'FV-': 0., 'EV-35': 0., 'WP-35': 0., 'NB-35': 0.}      # demand factors of machines that run seldom: chill-down pumps only before the engines start, sump pumps, fans of a permit, valves on the move. EV-35, WP-35, NB-35: heaters, water pumps and nitrogen fans of the oxygen gas makers, class propulsion of set P, on only during a push like the pumps OP-32: in the push case of E-713 in full, elec_balance.base
COOLERS = ('HHC-29-', 'OHC-29-', 'HWP-29-', 'OWP-29-')      # cooling machines that keep the propellant liquid, and their pumps: on transformers of their own in the heat halls
LATE = ('SPB-26-', 'SXF-26-', 'TNK-22-', 'SXF-22-', 'SBP-', 'EHB-', 'DPC-', 'GR-A', 'GR-B')       # loads that came after the closets were placed: they go to the nearest closet, and move none
CLOSET_SIDE = {'06R-1': 'B', '06R-2': 'A', '06R-3': 'B', '06R-4': 'A'}       # sides as laid out in routes/E.json
def small(l): return l.kind == 'motor' and l.ph == 1 and l.kw < .5 and not l.standby                    # fan coils and other small fans share circuits, each with its own switch
def locals_(C, loads, side):
    """board closets: groups of rooms, each with its boards in the corridor wall in the middle of the group. Loads move there from the boards of the electrical room. N closets carry class 3 and 4 of one side, C closets class 2, with a transfer switch between both sides"""
    out = []; used = set(); on = collections.defaultdict(list); [on[l.code].append(l) for l in loads if l.room and l.kind not in ('em',) and not l.get('tapped') and not l.board.startswith('USS')]
    wt = lambda l: l['items']/8 if l.kind == 'socket' else l.kw/l.pf*1000/1440 if small(l) else l.kw/l.pf*1000/3300 if l.kind == 'light' else l.ph
    for c in C:
        z, k = c['z'], c['code']; tele = c['tele']
        if not (deck_bus(c) or c['part'] == 'aft' and z > 0 or z in (0, -4) and len(c['rooms']) >= 26 or len(c['rooms']) >= 40): continue            # the decks with little load keep their circuits on the ladders
        for pas in ('N', 'C', 'A', 'B', 'U'):                                                           # then the machines that keep their side, and the UPS circuits
            typ = 'N' if pas in 'AB' else pas; ok = (lambda l: l.cls >= 3 and l.board[:2] in ('HB', 'DB')) if pas == 'N' else (lambda l: l.cls >= 3 and l.board in (f'HB-{k}-{pas}', f'DB-{k}-{pas}')) if pas in 'AB' else (lambda l: l.board[:2] in (('CB', 'DC') if pas == 'C' else ('UB', 'DU')) and l.kw < 9); W = collections.Counter(); [W.update({l.room: wt(l)}) for l in on[k] if ok(l) and Z(l.room) == z and not (l.tag or '').startswith(LATE) and l.get('place') != 'aft halls']; els = set(c['elec'].values()); d0 = lambda r: min(L.dist(z, L.tap(z, e), L.tap(z, r)) for e in els)
            far = [r for r in W if d0(r) > NEAR_ and r not in els]; tot = sum(W[r] for r in far)
            if tot < (8 if pas in 'ABU' else 10) or pas in 'NC' and sum(W.values()) < (24 if typ == 'N' else 14): continue
            cand = [r for r in c['rooms'] if Z(r) == z and r not in used and r not in els and room(r).type not in NOHOST and niche(r, CLOSET[typ][0])]
            if not cand: continue
            D = {(h, r): L.dist(z, L.tap(z, h), L.tap(z, r)) for h in cand for r in far}; extra = {h: HOSTS.get(room(h).type, 8)*sum(W.values())/12 for h in cand}
            for n in range(max(1, math.ceil(tot/(20. if c['part'] == 'aft' or pas == 'U' or z == -4 else CAP_))), 12):
                H = [min(cand, key=lambda h: sum(W[r]*D[h, r] for r in far)+extra[h])]                    # first middle, then the farthest ones, then moved until nothing improves
                while len(H) < n: H.append(max((h for h in cand if h not in H), key=lambda h: min(L.dist(z, L.tap(z, h), L.tap(z, q)) for q in H)-HOSTS.get(room(h).type, 8), default=H[0]))
                H = list(dict.fromkeys(H))
                for _ in range(12):
                    G = {h: [r for r in far if min(H, key=lambda q: D[q, r]) == h] for h in H}; N_ = []
                    for h in H:
                        if G[h]: N_.append(min((q for q in cand if q not in N_), key=lambda q: sum(W[r]*D[q, r] for r in G[h])+extra[q]))
                    if set(N_) == set(H): break
                    H = N_
                G = {h: [r for r in far if min(H, key=lambda q: D[q, r]) == h] for h in H}
                if max(sum(W[r] for r in g) for g in G.values()) <= CAP_*1.25 or len(H) < n: break
            kd = lambda l: l.kw*l.df; sides = collections.Counter({s: sum(kd(l) for l in loads if l.code == k and l.cls >= 3 and l.side == s and not (l.room in far and ok(l))) for s in 'AB'}); i = sum(1 for q in out if q.code == k and q.typ == typ)
            for h, g in sorted(G.items(), key=lambda q: -sum(W[r] for r in q[1])):
                if sum(W[r] for r in g) < 5: continue
                i += 1; used.add(h); s = pas if pas in 'AB' else CLOSET_SIDE[f'{k}-{i}'] if typ == 'N' and f'{k}-{i}' in CLOSET_SIDE else min('AB', key=lambda q: sides[q]) if typ == 'N' else 'AB'; ident = f'{k}-{i}' if typ == 'N' else f'{k}-{typ}{i}'; sides[s] += sum(kd(l) for l in on[k] if l.room in g and ok(l)); out.append(P(id=ident, tag=f'EC-{ident}', typ=typ, code=k, z=z, room=h, side=s, rooms=sorted(g), at=niche(h, CLOSET[typ][0])))
                for l in on[k]:
                    if l.room not in g or not ok(l) or Z(l.room) != z: continue
                    if typ == 'N':
                        if l.side != s and l.kind == 'motor' and not small(l): continue                    # a machine with a twin on the other side keeps its side
                        l.side = s; side[l.room] = s; l.board = f"{'HL' if l.v > 240 else 'DL'}-{ident}"
                    else: l.board = f"{('CB' if l.v > 240 else 'DC') if typ == 'C' else 'UB' if l.v > 240 else 'DU'}-{ident}"
                    l.L = reach3(h, room(l.room)); l.lc = ident
    return out
def stacked(rid): r = room(rid); return r.deck.z >= 68 and r.fp.centroid.y < 0 and min(r.fp.distance(room(m).fp) for m in MSG.values()) < 1.5      # plant rooms right above or beside the main substations of the reactor housing: cables go straight up through them
TAP_KW = 15.      # motors from this size on have a tap box of their own on the deck busway
def deck_bus(c): return c['main'] and (0 < c['z'] <= 64 or c['part'] == 'aft' and c['z'] > 0)      # decks with a busway A and B along the corridors
def build(quiet=False):
    fab_, hex_ = FAB, HEX; C = centres(); cc = centre_of(); by = {c['code']: c for c in C}; oth, have = others(quiet); in_room = collections.defaultdict(list); [in_room[q['room']].append(q) for q in oth if not (q['src'] == 'est')]; T_racks = 'T' in have; notes = []; loads = []; grow = []
    def add(**k): loads.append(P({**dict(items=1, pts=None, tag=None, standby=False, motor=False, df=1.), **k})); return loads[-1]
    # sides: at the main centre rooms go to the nearer electrical room; where both sides share a room they are split by halves of the load
    side = {}
    for c in C:
        rs = [room(r) for r in c['rooms']]; a, b = c['elec']['A'], c['elec']['B']; z = c['z']
        if a != b: [side.__setitem__(r.id, 'A' if L.reach(z, a, r)-(L.reach(z, b, r) if r.deck.z == z else 0) < 0 else 'B') for r in rs]
        else:
            m = np.mean([r.c.coords[0] for r in rs], 0); q = sorted(rs, key=lambda r: math.atan2(*np.subtract(r.c.coords[0], m))); w = [r.fp.area*(B.room(r)['equip']*(B.room(r)['power'] > 2)+8) for r in q]; t = 0
            for r, x in zip(q, w): side[r.id] = 'A' if t < sum(w)/2 else 'B'; t += x
    where = {}                                                    # which board a load goes to
    nsd = {}; turn_ = collections.Counter()                         # which UPS unit feeds the data boards of a centre in normal operation: neighbours take turns, so a rack always finds one of each near by
    for c in C:
        if c['main'] or c['group'] == 'M': nsd[c['code']] = 'AB'[turn_[c['group']] % 2]; turn_[c['group']] += 1
    [nsd.setdefault(c['code'], nsd.get(c['parent'])) for c in C]; nsd['05RD'] = 'BA'['AB'.index(nsd['05R'])]; opp = lambda s: 'BA'['AB'.index(s)]; UPM = {'FCP-24-1A': 'A', 'FCP-24-1B': 'B', 'FCP-24-2A': 'B', 'FCP-24-2B': 'A', 'NH3P-E-1A': 'A', 'NH3P-E-1B': 'B', 'NH3P-E-2A': 'B', 'NH3P-E-2B': 'A'}; EC_ = {s: cc[EPU[s]] for s in 'AB'}      # pumps of fuel cell unit 1 on the auxiliary board at EPU-A, of unit 2 at EPU-B, each standby pump on the other one
    def board(code, v, cls, s, ls=False): return f'LS-{code}-{s}' if ls else (f'UB-{code}' if v > 240 else f'DU-{code}') if cls == 1 else (f'CB-{code}' if v > 240 else f'DC-{code}') if cls == 2 else (f'HB-{code}-{s}' if v > 240 else f'DB-{code}-{s}')
    for c in C:
        for rid in c['rooms']:
            r = room(rid); q = B.room(r); z = r.deck.z; cl = q['power']; s = side[rid]; li = L.room_lights(z, rid); w = L.LUM[li['type']][2]; n_em = len(li['em']); n = len(li['pts'])-n_em; src = c['elec'][s if cl > 2 else 'A']; far = reach3(src, r)
            if n: add(kind='light', room=rid, z=z, code=c['code'], desc='Lights', kw=n*w/1000, v=277, ph=1, pf=PF['light'], cls=cl, side=s, items=n, L=far, board=board(c['code'], 277, cl, s), df=.9)
            if n_em: add(kind='em', room=rid, z=z, code=c['code'], desc='Emergency lights', kw=n_em*w/1000, v=277, ph=1, pf=PF['light'], cls=1, side=opp(s), items=n_em, L=reach3(c['elec'][opp(s)], r), board=board(c['code'], 277, 1, opp(s), True))      # emergency lights hang on the other side than the normal lights of the room
            so = L.sockets(z, rid); add(kind='socket', room=rid, z=z, code=c['code'], desc='Sockets', kw=len(so)*B.SOCKET_VA/1000*PF['socket'], v=120, ph=1, pf=PF['socket'], cls=cl, side=s, items=len(so), L=far, board=board(c['code'], 120, cl, s))
            kw = q['equip']*r.fp.area/1000; skip = r.type in OWN or rid in MINE or rid in FREE.values() or rid in EPU.values() or (r.type in ('Telecom room', 'Data riser') and T_racks) or (r.type in PLANT and in_room.get(rid)) or (q['equip'] <= 20 and r.area != 'Hangar')
            if r.type == 'Crop hall': kw *= 1. if r.h > 3 else 2/3; l = add(kind='equip', room=rid, z=z, code=c['code'], desc='Grow lights', tag=f'GL-{rid}', kw=kw, v=480, ph=3, pf=.95, cls=4, side='A' if r.c.x > 0 else 'B', L=None, board=(lambda q: f"USS-{'C' if abs(L.tap(z, rid)[0]) >= 60 or abs(L.tap(z, rid)[0]) >= 36 and L.tap(z, rid)[1] > 215 or L.tap(z, rid)[1] > 240 and 20 < abs(r.c.x) < 28 else 'M'}-{q}")('A' if r.c.x > 0 else 'B'), df=DF_EQ['Crop hall'], src='E'); grow.append(l); skip = True      # each hall has its own feeder: the lights are switched and shed at the substation
            if not skip and kw > 0:
                it = r.type in IT; kw = max(kw-sum(q_['kw'] for q_ in in_room.get(rid, []) if q_['src'] == 'T'), 0.) if it else kw; m = max(1, math.ceil(kw/40)); m = max(m, 2) if it and kw > 8 else m; p = kw/m
                for i in range(m):
                    v, ph = (120, 1) if p <= 1.5 else (208, 3) if p <= 4 else (480, 3); l = add(kind='equip', room=rid, z=z, code=c['code'], desc=('Equipment' if not it else 'Data equipment')+(f' {i+1}/{m}' if m > 1 else ''), tag=f'EQ-{rid}'+(f'-{i+1}' if m > 1 else ''), kw=p, v=v, ph=ph, pf=PF['it' if it else 'equip'], cls=cl, side=s, L=far, board=board(c['code'], v, cl, s), df=DF_EQ.get(r.type, .7))
                    if it and cl == 1 and m > 1 and nsd[c['code']] != 'AB'[i % 2]: k = min((x for x in C if nsd[x['code']] == 'AB'[i % 2] and x['part'] == c['part']), key=lambda x: reach3(x['elec']['B'], r)); l.code = k['code']; l.L = reach3(k['elec']['B'], r); l.board = f"{'DU' if v < 240 else 'UB'}-{k['code']}"      # the halves of a computer room hang on two UPS units
    near_ = min((l for l in grow if l.board == 'USS-M-B' and l.kw > 30), key=lambda l: (abs(L.tap(-4, l.room)[0]), -l.kw)); near_.board = 'USS-M-A'; near_.side = 'A'      # one hall of port, the nearest to the middle, on side A: busway BW-M-B would pass its 25 % spare
    big = [*grow]; g23 = by['23']; H = {q: room(g23['elec'][q]) for q in 'AB'}; gs = min('AB', key=lambda q: abs(H[q].fp.centroid.y-HL.GARDEN['y1']))      # the big halls are not designed electrically: allowances the lead has set, from the boards of deck 23
    for tg, kw, cl, ds, sd, df, mo in (('GDN-23-1', 180., 4, 'Garden hall: plant lights and sockets, allowance', gs, .9, False), ('GDN-23-2', 70., 3, 'Garden hall: pumps, fans, general light, allowance', gs, .9, False), ('HLL-23-1', 75., 4, 'Cargo hold: lights and sockets A, allowance', 'A', .9, False), ('HLL-23-2', 75., 4, 'Cargo hold: lights and sockets B, allowance', 'B', .9, False), ('HLD-23-CR1', 90., 3, 'Cargo hold: travelling crane 1, allowance', 'A', .5, True), ('HLD-23-CR2', 90., 3, 'Cargo hold: travelling crane 2, allowance', 'B', .5, True)):
        gr = H[sd]; y = HL.HOLD['way_y']; gd = tg[0] == 'G'; sd = {'GDN-23-1': 'B', 'GDN-23-2': 'B'}.get(tg, sd)      # the garden begins 15 m from the Switchgear rooms: its feeders go straight up through the floor of deck 23
        l = add(kind='motor' if mo else 'equip', room=SUB['M'][sd] if gd else gr.id, z=-4 if gd else 0, code='24' if gd else '23', desc=ds, tag=tg, kw=kw, v=480, ph=3, pf=PF['motor'] if mo else .95, cls=cl, side=sd, L=60. if gd else abs(gr.fp.centroid.y-y)+45., board=f'USS-M-{sd}' if gd else f'HB-23-{sd}', df=df, motor=mo, src='allow', fixed=gd); gd and big.append(l)
    zc_ = by['24']['elec']; ch = sum(n*k for n, k in CHARGE.values()); lk = round(FREIGHT['kg']*.5*B.GRAVITY*FREIGHT['v']/.70/1000+5, 0)                # vehicle hold on deck 29, right under the Switchgear rooms: feeders straight down through the floor of deck 24
    for tg, kw, cl, ds, sd, df, mo, rid, Lx in ((f'VHL-29-1', VEH_KW/2, 4, 'Vehicle hold: lights and sockets A, allowance', 'A', .9, False, 'C', 75.), ('VHL-29-2', VEH_KW/2, 4, 'Vehicle hold: lights and sockets B, allowance', 'B', .9, False, 'C', 75.), ('VEH-29-CH1', ch/2, 4, 'Vehicle hold: vehicle charging A, allowance', 'A', CHARGE_DF, False, 'C', 60.), ('VEH-29-CH2', ch/2, 4, 'Vehicle hold: vehicle charging B, allowance', 'B', CHARGE_DF, False, 'C', 150.), ('FL-29-1', lk, 3, f"Freight lift, {FREIGHT['kg']:,} kg, {FREIGHT['v']} m/s, allowance", 'A', .5, True, 'C', 165.), *HALL_FEED):
        l = add(kind='motor' if mo else 'equip', room=SUB['C'][sd], z=-4, code='24', desc=ds, tag=tg, kw=kw, v=480, ph=3, pf=PF['motor'] if mo else .95, cls=cl, side=sd, L=Lx, board=f'USS-C-{sd}', df=df, motor=mo, src='allow', fixed=True); big.append(l)
    for i in range(4):      # hall fire pumps in the galleries of the water tanks, as on F-213: 1 and 2 starboard on side A, 3 and 4 port on side B; the two of one side carry the largest hall. One fire at a time: the two duty pumps together are the largest fire and the one counted in the sums; the spray boosters of the engine plant and the engine halls are smaller
        sd = 'AB'[i//2]; l = add(kind='motor', room=SUB['M'][sd], z=-4, code='24', desc=f"Hall fire pump, {'port' if i > 1 else 'starboard'} tank gallery"+(' (standby)' if i < 2 else ''), tag=f'FP-22-{i+1}', kw=HALL_FP['kw'], v=480, ph=3, pf=PF['motor'], cls=1, side=sd, L=reach_pt(SUB['M'][sd], 4, (HALL_FP['x']*(1-i//2*2), HALL_FP['y']))+15., board=f'USS-M-{sd}', df=0. if i < 2 else DF_MOTOR, standby=i < 2, motor=True, src='allow', fixed=True, place='deck 22'); big.append(l)
    for t_, sd, kw, cl, ds, p_, bd, df in NEW_HALLS:
        c = by[bd[3:5]+('R' if bd[3:6] == '06R' else '')]; q_ = c['elec'][sd]; add(kind='equip', room=q_, z=c['z'], code=c['code'], desc=ds+', allowance', tag=t_, kw=kw, v=277 if bd[:2] == 'LS' else 480, ph=1 if bd[:2] == 'LS' else 3, pf=.9, cls=cl, side=sd, L=hall_m(q_, p_) if t_.startswith(HALL2) else reach_pt(q_, p_[2], p_[:2])+15., board=bd, df=df, src='allow', place='aft halls' if t_.startswith(HALL2) else None)
        if t_.startswith(('ENP-15-AX', 'SNP-')): l = loads[-1]; l.update(board=f'USS-R-{sd}', fixed=True, L=hall_m(SUB['R'][sd], p_) if t_[0] == 'S' else reach_pt(SUB['R'][sd], p_[2], p_[:2])+15.); big.append(l)      # a cable of its own from the substation: with it the busway BW-R would have under 15 % spare
    rf_ = collections.defaultdict(list)                           # refuges of the big halls: light, telephone, fan and scrubber of their own air
    for i, q_ in refuge_list(): x_, y_, z_ = q_['p']; zd = min(DK, key=lambda z: (abs(z-z_), z)); zd = zd if y_ > 0 or zd >= 64 else 0; c = min(home(C, -9 if zd == -4 else zd, (x_, y_)), key=lambda c: (abs(c['z']-z_), math.dist((x_, y_), room(c['elec']['A']).c.coords[0]))); rf_[c['code'], 'AB'[i % 2]].append((i+1, x_, y_, z_))
    for (k, sd), q in sorted(rf_.items()):
        q.sort(key=lambda e: (e[2] < 100, e[1] > 0, e[2])); a0 = by[k]['elec'][sd]; o = room(a0).c
        for j in range(0, len(q), 8): g = q[j:j+8]; ds = [abs(e[1]-o.x)+abs(e[2]-o.y)+abs(e[3]-by[k]['z'])+15. for e in g]; add(kind='equip', room=None, z=by[k]['z'], code=k, desc='Refuge'+('s ' if len(g) > 1 else ' ')+', '.join(f'R{e[0]}' for e in g)+': cooler of the salt, charger, lamps, telephone', tag=f'RFG-{k}-{sd}{j//8+1}', kw=REFUGE_KW*len(g), v=277, ph=1, pf=.9, cls=1, side=sd, items=len(g), via=via_(-9, g[0][1:3], by[k]['z']), L=max(ds), Lm=sum(ds)/len(ds), board=f'LS-{k}-{sd}', df=1., src='allow')
    pd_, pm_ = collections.defaultdict(list), collections.defaultdict(list); dr_ = {d.tag: d for d in DEV.doors()}      # power doors in the pressure bulkheads, list A_door_drive: motors that open them and wind the spring; magnets that hold them. Doors only on the older list keep the allowance
    for n in ('A_pressure_doors', 'A_hall_doors'):
        for q in csv.DictReader(open(f'{SCH}/{n}.csv', encoding='utf-8-sig')) if os.path.exists(f'{SCH}/{n}.csv') else []:
            if q['Door'] in dr_ or not (n[2] == 'p' or q['Door'] in GATES): continue
            z = 92-4*int(q['Deck']); p = (float(q['x']), float(q['y'])); pd_[min(home(C, z, p), key=lambda c: reach_pt(c['elec']['A'], z, p))['code']].append((z, p, PDOOR_KW))
    for d in dr_.values():
        z = min(DK, key=lambda v: (abs(v-d.z), v)); z = z if d.y > 0 or z >= 64 else 0; c = min(home(C, -9 if z == -4 else z, (d.x, d.y)), key=lambda c: (abs(c['z']-d.z), math.dist((d.x, d.y), room(c['elec']['A']).c.coords[0]))); d.code = c['code']; pm_[c['code'], d.zone].append(d)
        if d.kw and d.kw < 1.4: pd_[c['code']].append((c['z'], (d.x, d.y), d.kw))      # the four doors HD-29 have rows of their own
    for k, q in sorted(pd_.items()):
        for j in range(0, len(q), 10): g = q[j:j+10]; add(kind='equip', room=None, z=by[k]['z'], code=k, desc=f'{len(g)} power pressure doors: motors that open them', tag=f'PDP-{k}'+(f'-{j//10+1}' if len(q) > 10 else ''), kw=sum(v[2] for v in g), v=208, ph=3, pf=PF['motor'], cls=3, side='A', items=1, L=max(reach_pt(by[k]['elec']['A'], z, p) for z, p, _ in g), board=board(k, 208, 3, 'A'), df=.2, src='allow')
    for i, ((k, zn), g) in enumerate(sorted(pm_.items())): sd = 'AB'[i % 2]; o_ = room(by[k]['elec'][sd]).c; ds = [abs(d.x-o_.x)+abs(d.y-o_.y)+abs(d.z-by[k]['z'])+15. for d in g]; t_ = f'PDM-{k}-{zn}'.replace(' ', '-'); [setattr(d, 'brk', t_) or setattr(d, 'board', f'LS-{k}-{sd}') for d in g]; add(kind='equip', room=None, z=by[k]['z'], code=k, desc=f'Magnets and boxes of {len(g)} pressure doors, zone {zn}', tag=t_, kw=sum(map(DEV.box_kw, g)), v=277, ph=1, pf=.9, cls=1, side=sd, items=len(g), via=via_(-9, (g[0].x, g[0].y), by[k]['z']), L=max(ds), Lm=sum(ds)/len(ds), board=f'LS-{k}-{sd}', df=1., src='allow')
    cool = []; twin = {(base_tag(q['tag']), q['room']) for q in oth if q['motor'] and q['side'] == 'A'}
    twin_side = lambda k: 'A' if room_c(by[k]) != by[k]['elec']['A'] else 'B'      # the side away from the critical board
    for q in oth:
        rid = q['room']
        if q['tag'].startswith('SBP-'):      # spray booster of the upper engine plant: the plant is not on a deck with load centres, two feeders from the substations of the reactor housing. Not in the sums: the hall fire pumps are the larger fire
            sd = q['side']; l = add(kind='motor', room=SUB['R'][sd], z=Z(SUB['R'][sd]), code='06R', desc=q['name'], tag=q['tag'], kw=q['kw'], v=480, ph=3, pf=PF['motor'], cls=1, side=sd, L=reach_pt(SUB['R'][sd], _p['up'][0], (0., -420.))+15., board=f'USS-R-{sd}', df=0., standby=q['standby'], motor=True, src=q['src'], fixed=True, place='deck 15'); big.append(l); continue
        if q['tag'].startswith('EHB-'):      # spray boosters of the engine halls, one in each hall: from the life safety boards of deck 6 aft, which have both supplies. Not in the sums, as the spray boosters above
            sd, E_ = q['side'], HL.ENGINE; e_ = by['06R']['elec'][sd]; add(kind='motor', room=e_, z=by['06R']['z'], code='06R', desc=q['name'], tag=q['tag'], kw=q['kw'], v=480, ph=3, pf=PF['motor'], cls=1, side=sd, L=reach_pt(e_, E_['z0'], ((E_['x0']+E_['x1'])/2*(1 if sd == 'A' else -1), E_['y1']-5.))+15., board=f'LM-06R-{sd}', df=0., motor=True, src=q['src'], place='deck 30'); continue
        if q['tag'] == 'SHP-29-1':      # heat pump of the shield tank: over 75 kW, so from the substation of the reactor housing. Runs only while the arc furnace and the hangar pumps stand, on their share: no new load in the sums. A day without it warms the tank by 0.08 K
            sd = 'B'; l = add(kind='motor', room=SUB['R'][sd], z=Z(SUB['R'][sd]), code='06R', desc=q['name'], tag=q['tag'], kw=q['kw'], v=480, ph=3, pf=PF['motor'], cls=4, side=sd, L=hall_m(SUB['R'][sd], at_hall(q['tag'])), board=f'USS-R-{sd}', df=0., motor=True, src=q['src'], fixed=True, place='aft halls'); big.append(l); continue
        if q['tag'].startswith(COOLERS): cool.append(q); continue
        if q['tag'].startswith((*AUX, *BAY)): continue      # helpers of the generator sets: on the transformers of the heat halls, in HEX
        hall_ = not rid and q['src'] != 'est' and not q['tag'].startswith('NH3P-')      # apart from the ammonia pumps on deck 23 a machine without a room stands in one of the halls V08 to V13 or in an engine plant: all are fed from the boards of deck 6 aft
        if hall_: rid = by['06R']['elec'][q['side'] if q['side'] in ('A', 'B') else 'A']
        if rid not in cc:
            m = [r for r in cc if r.startswith(rid)] if rid else []; d = f"{int(float(q['deck'])):02d}" if q['deck'].replace('.', '').isdigit() else None; c0 = next((c for c in C if d and c['main'] and c['code'].startswith(d)), None)
            if m: rid = m[0]
            elif c0: rid = c0['elec']['A']; notes.append(f"{q['tag']} has no known room ({q['room'] or 'blank'}); fed from deck {d}")
            else: notes.append(f"{q['tag']} has neither a known room nor a deck; fed from {MSG['A']}"); rid = MSG['A']
        r = room(rid); code = cc[rid]; c = by[code]; cl = q['cls']; s = q['side'] if q['side'] in 'AB' and len(q['side']) == 1 else ('AB'[len(q['tag']) % 2] if cl > 2 else 'A'); s = side[rid] if q['src'] == 'est' and cl > 2 else s; dual = q['side'] not in ('A', 'B')
        if q['kw'] <= 0: continue
        pair = cl == 2 and q['motor'] and q['side'] == 'B' and (base_tag(q['tag']), q['room']) in twin and not q['tag'].startswith(('FCU', 'BV-')); bcls = 3 if pair else 2 if dual and q['motor'] and q['kw'] > 1 else cl; s = twin_side(code) if pair else s      # the second of two critical motors keeps off the critical board of the first: it hangs on deck board B
        valve_ = hall_ and cl == 1 and q['motor'] and q['v'] >= 240 and q['tag'].startswith(VALVES); s = 'AB'[int(re.sub(r'\D', '', q['tag']) or 0) % 2] if valve_ else s      # motor valves of the fire mains and of the refill in the halls: boards of their own, LMV, one in each half of the electrical rooms, each with both supplies; valves along a main hang on A and B in turn, so the loss of one room half leaves every second valve of each main
        l = add(kind='motor' if q['motor'] else 'rack' if q['src'] == 'T' else 'equip', room=rid, z=r.deck.z, code=code, desc=q['name'], tag=q['tag'], kw=q['kw'], v=q['v'], ph=q['ph'], pf=PF['motor'] if q['motor'] else PF['it'] if q['src'] == 'T' else PF['equip'], cls=cl, side=s, L=reach3(c['elec'][s], r), board=UPM[q['tag']] and f"AX-24-{UPM[q['tag']]}" if q['tag'] in UPM else f'LMV-{code}-{s}' if valve_ else f'LM-{code}-{s}' if cl == 1 and q['motor'] and q['v'] >= 240 else board(code, q['v'], bcls, s), df=0. if q['standby'] else DF_MOTOR if q['motor'] else .9, standby=q['standby'], motor=q['motor'], src=q['src'], two=q['src'] == 'T')      # two: a rack takes half from each of its two circuits, each can carry the whole
        if (hall_ or q['tag'].startswith(('RCC', 'NCF', 'FSB', 'THR-', 'SRV-', 'POD-', 'HD-29', 'DR-DISH'))) and not q['standby']: l.df = next((v for k, v in HALL_DF.items() if q['tag'].startswith(k)), l.df)
        dv_ = next((v for k, v in DEV.DF.items() if q['tag'].startswith(k)), None)
        if dv_ is not None: l.df = dv_
        if hall_: l.L = hall_m(rid, at_hall(q['tag'], q['deck'])); l.place = 'aft halls'
        if q['tag'] in UPM: l.side = UPM[q['tag']]; l.L = reach3(EPU[l.side], r); l.code = EC_[l.side]; continue
        if q['src'] == 'T' and (s != nsd[code] or q.get('at')):
            far = (lambda x: reach3(x['elec']['B'], r)) if not q.get('at') else lambda x: to_at(x['elec']['B'], q['at'])
            k = min((x for x in C if nsd[x['code']] == s and not (x['part'] == 'aft') ^ (c['part'] == 'aft')), key=far); l.code = k['code']; l.L = far(k); l.board = f"DU-{k['code']}" if q['v'] < 240 else f"UB-{k['code']}"      # the second circuit of a rack comes from the nearest data board that hangs on the other UPS unit
        if q['tag'].startswith('BV-'):                                                                 # neighbouring groups of bulkhead valves hang on data boards of different UPS units
            n_ = sum(x.tag is not None and x.tag.startswith(q['tag'][:6]) for x in loads if x.get('tag')); ks = [x for x in C if x['z'] == c['z'] and nsd[x['code']] == 'AB'[n_ % 2]] or [c]; k = min(ks, key=lambda x: reach3(x['elec']['B'], r)); l.code = k['code']; l.L = 60.; l.board = f"DU-{k['code']}"; continue
        bk = (c if c['main'] else by[c['parent']]) if r.deck.z > 0 else c; tap = q['v'] == 480 and q['kw'] >= TAP_KW and not own_pipe(l) and bcls in (3, 4) and deck_bus(bk) and not stacked(rid) and not hall_
        if tap or q['v'] == 480 and q['kw'] >= 75 and r.deck.z == 0 and rid in c['elec'].values(): l.board = f"HB-{bk['code']}-{s}"; l.tapped = tap; l.L = L.stub(r.deck.z, r)+10. if tap else 12.; l.code = bk['code']      # big motors on a deck with busways hang on a tap box
        elif q['v'] == 480 and (q['kw'] >= 75 or q['motor'] and q['kw'] >= 5 and r.type == 'Chiller room'): l.board = f"USS-{c['group']}-{s}"; l.L, l.fixed = (l.L, True) if hall_ else (None, False); big.append(l)      # machines in the halls keep their real way
    for z in DK:                                                                                       # corridors, stairs, signs, cleaning sockets, spine
        Ls, runs = L.corridor(z); grp = collections.defaultdict(list)
        def cen(p):
            return min(home(C, z, p), key=lambda c: reach_pt(c['elec']['A'], z, p))
        ab = collections.Counter()
        def alt(*k): ab[k] += 1; return 'LS'+'AB'[ab[k] % 2]
        for i, (p, t, ty, s, run) in enumerate(Ls): k = cen(p)['code']; grp[k, alt(k, run) if s == 'LS' else s, 'corr'].append((p, L.LUM[ty][2], i))      # neighbours along a corridor, in a stair and at the exits hang on different life safety boards
        for i, (p, n) in enumerate(L.stairs(z)): k = cen(p)['code']; grp[k, alt(k, n), 'stair'].append((p, L.LUM['W1'][2], i))
        for i, (p, n) in enumerate(L.exits(z)): k = cen(p)['code']; grp[k, alt(k, 'x'), 'exit'].append((p, L.LUM['X1'][2], i))
        for i, (p, n) in enumerate(L.corridor_sockets(z)): c = cen(p); grp[c['code'], 'AB'[i % 2], 'csock'].append((p, B.SOCKET_VA*PF['socket'], i))
        for (code, s, k), q in grp.items():
            c = by[code]; ls_ = s[:2] == 'LS'; s = s[-1]; q.sort(key=lambda x: reach_pt(c['elec'][s], z, x[0])); size = {'corr': 60, 'stair': 60, 'exit': 80, 'csock': 6}[k]
            for j in range(0, len(q), size):
                part = q[j:j+size]; ds = [reach_pt(c['elec'][s], z, x[0]) for x in part]; add(kind=dict(corr='clight', stair='slight', exit='exit', csock='csocket')[k], room=None, z=z, code=code, desc={'corr': 'Corridor lights', 'stair': 'Stair lights', 'exit': 'Exit signs', 'csock': 'Corridor sockets'}[k]+f' deck {DK[z].no}', kw=sum(x[1] for x in part)/1000, v=120 if k == 'csock' else 277, ph=1, pf=PF['light'], cls=1 if ls_ else 4 if k == 'csock' else 3, side=s, items=len(part), pts=[x[2] for x in part], via=None if z == c['z'] else via_(z, part[len(part)//2][0], c['z']), L=max(ds), Lm=sum(ds)/len(ds), board=board(code, 120 if k == 'csock' else 277, 4, s) if not ls_ else f'LS-{code}-{s}')
    for n, q_ in L.CORES.items():                                                                       # stair flights between decks that have no plan of their own
      x_, y_ = q_['stair'], q_['y']
      for zt, zb in ((a, b) for a, b in zip(sorted(q_['stops'], reverse=True), sorted(q_['stops'], reverse=True)[1:]) if a-b > 4):
        k = max(1, round((zt-zb)/4)-1); c = min(home(C, zt, (x_, y_)), key=lambda c: reach_pt(c['elec']['A'], zt, (x_, y_))); code = c['code']
        for s in 'AB': d0 = reach_pt(c['elec'][s], zt, (x_, y_)); add(kind='slight', room=None, z=c['z'], code=code, desc=f'{q_.get("label", "STAIRS AFT").replace("STAIRS", "Stairs")}: lights {s}, {k} levels below deck {round((92-zt)/4)}', kw=k*L.LUM['W1'][2]/1000, v=277, ph=1, pf=PF['light'], cls=1, side=s, items=k, via=(x_, y_) if zt == c['z'] else via_(zt, (x_, y_), c['z']), L=d0+k*4+8, Lm=d0+k*2+8, board=f'LS-{code}-{s}')      # one of the two lights of each level on each side
    # lifts: motor from mass, counterweight half the load, speed; and the services every main centre has
    for n, zt, zb, code, v_ in (('Fore', 88, -52, '03', 2.5), ('Aft', 80, 0, '03R', 1.6)):
        for i in (1, 2): kw = round(1000*.5*B.GRAVITY*v_/.70/1000+1.0, 1); add(kind='motor', room=by[code]['elec']['A'], z=Z(by[code]['elec']['A']), code=code, desc=f'{n} lift {i}, 1000 kg, {v_} m/s', tag=f'LIFT-{n[0]}{i}', kw=kw, v=480, ph=3, pf=PF['motor'], cls=2, side='AB'[i-1], L=30., board=f'CB-{code}' if i == 1 else f'HB-{code}-{twin_side(code)}', df=DF_LIFT, motor=True, src='E')
    for c in C:
        if c['main']: add(kind='equip', room=c['tele'], z=c['z'], code=c['code'], desc='Fire alarm and door control, supply A', tag=f"FACP-{c['code']}", kw=.8, v=277, ph=1, pf=.92, cls=1, side='A', L=L.reach(c['z'], c['elec']['A'], room(c['tele']))+2, board=f"LS-{c['code']}-A"); add(kind='equip', room=c['tele'], z=c['z'], code=c['code'], desc='Fire alarm and door control, supply B, standby: automatic change-over at the panel', tag=f"FACP-{c['code']}/2", kw=.8, v=277, ph=1, pf=.92, cls=1, side='B', L=L.reach(c['z'], c['elec']['B'], room(c['tele']))+2, board=f"LS-{c['code']}-B", df=0., standby=True)      # Captain, 31 December: every fire alarm panel has two supplies, A and B, and changes over by itself
    for n in FACP_LOBBY:                                                                                # panels of set F in the corridor lobbies at y -269 of decks that have no rooms and no board
        z = 92-4*n; c = home(C, z, FACP_AT)[0]; e = room(c['elec']['A']).fp.centroid; add(kind='equip', room=None, z=c['z'], code=c['code'], desc=f'Fire alarm and door control, corridor lobby of deck {n} at x {FACP_AT[0]:.0f}, y {FACP_AT[1]:.0f}', tag=f'FACP-{n:02d}', kw=.8, v=277, ph=1, pf=.92, cls=1, side='A', via=via_(z, FACP_AT, c['z']), L=abs(e.x-FACP_AT[0])+abs(e.y-FACP_AT[1])+abs(c['z']-z)+10, board=f"LS-{c['code']}-A"); e2 = room(c['elec']['B']).fp.centroid; add(kind='equip', room=None, z=c['z'], code=c['code'], desc=f'Fire alarm and door control, corridor lobby of deck {n} at x {FACP_AT[0]:.0f}, y {FACP_AT[1]:.0f}, supply B, standby: automatic change-over at the panel', tag=f'FACP-{n:02d}/2', kw=.8, v=277, ph=1, pf=.92, cls=1, side='B', via=via_(z, FACP_AT, c['z']), L=abs(e2.x-FACP_AT[0])+abs(e2.y-FACP_AT[1])+abs(c['z']-z)+10, board=f"LS-{c['code']}-B", df=0., standby=True)
    LC = locals_(C, loads, side); L.keep()
    # ---------------------------------------------------------- panels
    Q = {}; need = {l.board for l in loads if not l.board.startswith('USS')}; need |= {f'UB-{q.code}' for q in LC if q.typ == 'U'}
    own_feed = lambda c: c['main'] or c['group'] == 'M'      # the substation of the long decks stands on deck 24, so every board there has its own feeder
    base_ = collections.Counter(); crit = collections.Counter()        # normal side of the critical boards: the heavier ones go to the side with less essential load, so that both fuel cell units carry the same
    for l in loads: crit.update({l.code: l.kw*l.df}) if l.board[:2] in ('CB', 'DC') else base_.update({l.side: l.kw*l.df*(l.cls < 4)}) if l.board[:2] not in ('UB', 'DU', 'LS') else None
    for d_ in (fab_, hex_): [base_.update({q[2]: q[3]*q[4]/DIV}) for q in d_ if q[5] == 3]
    base_['A'] += 45.      # kW: what side A carries more in the UPS loads and losses, which are not in this sum
    CSD = {}
    for c in sorted(C, key=lambda c: (-crit[c['code']], c['code'])): CSD[c['code']] = CRIT_SIDE.get(c['code']) or min('AB', key=lambda s: base_[s]); base_[CSD[c['code']]] += crit[c['code']]
    for c in C:
        k = c['code']; e = c['elec']; csd = CSD[k]; z = c['z']; e = {**e, 'C': room_c(c)}
        for s in 'AB': panel(Q, f'HB-{k}-{s}', v=480, side=s, room=e[s], z=z, code=k, cls=3, kind='HB', parent=f"USS-{'C' if c['group'] == 'M' and outer(e[s], s) else c['group']}-{s}" if own_feed(c) else f"HB-{c['parent']}-{s}")
        for t, v, par, kd, cls in ((f'CB-{k}', 480, f'HB-{k}-{csd}', 'CB', 2), (f'UB-{k}', 480, 'UPS', 'UB', 1), *((f'{q}-{k}-{s}', 480, 'UPS' if q == 'LS' else f'HB-{k}-{s}', q, 1) for q in ('LS', 'LM', 'LMV') for s in 'AB')):
            kd = kd[:2]
            use = t in need or t == f'UB-{k}' and f'DU-{k}' in need or t == f'CB-{k}' and f'DC-{k}' in need
            if use: panel(Q, t, v=v, side='AB' if kd in ('CB', 'UB') else t[-1], room=e['C' if kd == 'CB' else 'B' if kd == 'UB' else t[-1]], z=z, code=k, cls=cls, kind=kd, parent=par if par != 'UPS' else f"UO-{c['group']}" if own_feed(c) else f"UO-R" if k == '05RD' and kd == 'UB' else f"{kd}-{c['parent']}"+('' if kd == 'UB' else t[-2:]))
        for t, par, kd, cls, s, rm in ((f'DB-{k}-A', f'HB-{k}-A', 'DB', 3, 'A', e['A']), (f'DB-{k}-B', f'HB-{k}-B', 'DB', 3, 'B', e['B']), (f'DC-{k}', f'CB-{k}', 'DC', 2, 'AB', e['C']), (f'DU-{k}', f'UB-{k}', 'DU', 1, 'AB', e['B'])):
            if t in need: panel(Q, t, v=208, side=s, room=rm, z=z, code=k, cls=cls, kind=kd, parent=par, tx=f'TX-{t[1:]}'.replace('TX-B-', 'TX-').replace(f'TX-C-{k}', f'TX-{k}-C').replace(f'TX-U-{k}', f'TX-{k}-U'))
    for c in C:                                                                                         # boards out on the ring that hang from another board of the same kind
        for kd, sf in (('UB', ''), ('LS', '-A'), ('LS', '-B')):
            t = f"{kd}-{c['code']}{sf}"
            if t in Q and not own_feed(c) and Q[t].parent not in Q and not Q[t].parent.startswith('UO'): pc = by[c['parent']]; panel(Q, Q[t].parent, v=480, side=sf[1:] or 'AB', room=pc['elec'][sf[1:] or 'B'], z=pc['z'], code=pc['code'], cls=1, kind=kd, parent=f"UO-{pc['group']}")
    for s in 'AB':
        if f'AX-24-{s}' in need: panel(Q, f'AX-24-{s}', v=480, side=s, room=EPU[s], z=-4, code=EC_[s], cls=2, kind='AX', parent=f'HB-{EC_[s]}-{s}')      # auxiliaries of the fuel cells: from the deck board, and from the fuel cells' own 480 V bus as soon as they run
    for q in LC:                                                                                       # the boards in the closets
        k = q.id; c = by[q.code]; hc = c['parent'] if c['parent'] and deck_bus(by[c['parent']]) and c['z'] > 0 else q.code; par = lambda s: f'UB-{q.code}' if q.typ == 'U' else f"HB-24{dict(A='G', B='G')[s]}-{s}" if q.code == '24' and q.typ == 'N' else f'HB-{hc}-{s}'; hv, lv = (f'{a}-{k}' for a in {'N': ('HL', 'DL'), 'C': ('CB', 'DC'), 'U': ('UB', 'DU')}[q.typ]); csd = q.side if q.typ == 'N' else CSD[q.code]
        panel(Q, hv, v=480, side=q.side, room=q.room, z=q.z, code=q.code, cls={'N': 3, 'C': 2, 'U': 1}[q.typ], kind=hv[:2], parent=par(csd), loc=k)
        if lv in need: panel(Q, lv, v=208, side=q.side, room=q.room, z=q.z, code=q.code, cls={'N': 3, 'C': 2, 'U': 1}[q.typ], kind=lv[:2], parent=hv, tx=f'TX-{k}', loc=k)
    for t in [t for t in Q if Q[t].kind in ('CB', 'DC') and not Q[t].get('loc') and t not in need and not (Q[t].kind == 'CB' and 'DC'+t[2:] in need)]: del Q[t]
    for l in loads:
        if l.board in Q: Q[l.board].loads.append(l)
    order = ['DB', 'DL', 'DC', 'DU', 'CB', 'LM', 'AX', 'HL', 'UB', 'LS', 'HB']; rank = lambda t: (order.index(Q[t].kind), 0 if Q[t].get('loc') else 1, 0 if by[Q[t].code]['main'] is False else 1, t)
    def mk(q): return P(loads=q, kind=q[0].kind, ph=q[0].ph, v=q[0].v, kw=sum(l.kw for l in q), va=sum(l.kw/l.pf*(2 if l.get('two') else 1) for l in q)*1000, pf=q[0].pf, demand=sum(l.kw*l.df for l in q), items=sum(l['items'] for l in q), L=max(l.L for l in q)+4.5, Lm=sum(l.get('Lm', l.L)*l.kw for l in q)/sum(l.kw for l in q)+4.5, desc=_desc(q), tag=q[0].tag if len(q) == 1 else None, sub=None, motor=q[0].motor and len(q) == 1, standby=q[0].standby)
    def circuits(p):
        """loads joined into circuits: lights and sockets of neighbouring rooms together, everything else on its own"""
        out = []; V1 = 277 if p.v == 480 else 120; tour = {r.id: math.atan2(r.c.y-232 if p.code[2:3] != 'R' else r.c.y+340, r.c.x) for r in DK[p.z].rooms}; pos = lambda l: (l.z != p.z, tour.get(l.room, 9), l.room or '')
        for kinds, lim, cap in ((('light',), V1*20*.8*.75, 99), (('em',), V1*20*.8*.75, 99), (('socket',), 1440.1, 8), (('small',), 1440.1, 8)):
            q = sorted([l for l in p.loads if (l.kind in kinds and not small(l)) or (kinds == ('small',) and small(l))], key=pos); cur = []
            for l in q:
                va = l.kw/l.pf*1000; n = l['items']
                if l.kind == 'socket' and n > cap:                                                      # a big room has circuits of its own
                    m = math.ceil(n/cap); [out.append((P({**l, 'items': n//m+(i < n % m), 'kw': l.kw*(n//m+(i < n % m))/n}),)) for i in range(m)]; continue
                if cur and (sum(x.kw/x.pf for x in cur)*1000+va > lim or sum(x['items'] for x in cur)+n > cap or len(cur) >= 12 or cur[0].z != l.z): out.append(tuple(cur)); cur = []
                cur.append(l)
            if cur: out.append(tuple(cur))
        far = collections.defaultdict(list)                                                            # lights of corridors, stairs and exits of a deck without boards of its own: one circuit on each side, and one for all flights of a stair
        for l in p.loads:
            if l.kind in ('clight', 'slight', 'exit'): st = l.kind == 'slight' and l.desc.startswith('Stairs '); far[('s', l.desc.split(':')[0]) if st else ('d', l.z) if l.z != p.z else ('', id(l)) if l.kind != 'exit' else ('x', l.z)].append(l)
            elif l.kind == 'csocket': out.append((l,))
        for k in sorted(far, key=str):
            cur = []
            for l in sorted(far[k], key=lambda l: (l.kind, l.desc)):
                if cur and (sum(x.kw/x.pf for x in cur)+l.kw/l.pf)*1000 > V1*20*.8*.5: out.append(tuple(cur)); cur = []
                cur.append(l)
            out.append(tuple(cur))
        out += [(l,) for l in sorted(p.loads, key=lambda l: (l.ph != 3, l.kind, l.tag or '')) if l.kind in ('equip', 'motor', 'rack') and not small(l)]
        return [mk(q) for q in out]
    for t in sorted(Q, key=rank): Q[t].circuits = circuits(Q[t])
    # split boards that need more than 84 poles, 25 % of them spare
    for t in list(Q):
        p = Q[t]; own = sum(c.ph for c in p.circuits)
        if p.kind in ('DB', 'DC', 'DU', 'DL') and own*1.25 > 84:
            n = math.ceil(own*1.25/84); size = own/n; parts = [[] for _ in range(n)]; a = 0
            for c in p.circuits: parts[min(n-1, int(a/size))].append(c); a += c.ph
            for i, q in enumerate(parts): Q[f'{t}{i+1}' if t[-1] in 'AB' else f'{t}-{i+1}'] = P({**p, 'tag': f'{t}{i+1}' if t[-1] in 'AB' else f'{t}-{i+1}', 'circuits': q, 'tx': p.tx+str(i+1)})
            del Q[t]
    # ---------------------------------------------------------- demand from the bottom up, transformers, feeders
    TX = {}; FEED = []
    def demand(p):
        """kW and kvar the panel draws in normal operation, by class: Counter, plus kvar"""
        d = collections.Counter(); var = 0; so = sum(c.va for c in p.circuits if c.kind in ('socket', 'csocket')); f = 1. if so <= 10000 else (10000+.5*(so-10000))/so
        for c in p.circuits:
            if c.sub: k = c.dm; var += c.dv
            else: k = collections.Counter(); [k.update({l.cls: l.kw*(f if l.kind in ('socket', 'csocket') else l.df)}) for l in c.loads]; var += sum(k.values())*math.tan(math.acos(c.pf))
            d.update(k)
        return d, var
    run_ = lambda p: sum(c.kw/c.pf for c in p.circuits)*.8 if p.kind in ('LM', 'AX') else 0.      # a board of standby motors is sized as if they ran
    def feeder_len(a_room, b_room, s='A'):
        if s == 'B' and a_room != b_room and Z(b_room) != -60: return far_way(Z(a_room), L.tap(Z(a_room), a_room), L.tap(Z(b_room), b_room))[0]+L.stub(Z(a_room), room(a_room))+L.stub(Z(b_room), room(b_room))+7.
        return 6. if a_room == b_room else reach3(a_room, room(b_room), (6.6, 224.))+6 if Z(b_room) == -60 else L.dist(Z(a_room), L.tap(Z(a_room), a_room), L.tap(Z(b_room), b_room))+L.stub(Z(a_room), room(a_room))+L.stub(Z(b_room), room(b_room))+7.
    for t in sorted(Q, key=rank):
        p = Q[t]; p.dm, p.dv = demand(p); kw = sum(p.dm.values()); p.kva = math.hypot(kw, p.dv); p.conn = sum(c.kw for c in p.circuits)
        if p.v == 208:
            T = up(p.kva*(1+B.SPARE), KVA); TX[p.tx] = P(tag=p.tx, kva=T, z=ZT[T], room=p.room, code=p.code, panel=t, load=p.kva, loss=T*(.002+.012*(p.kva/T)**2)); par = p.parent; dm = collections.Counter(p.dm); m = max(dm, key=dm.get) if dm else 4; dm[m] += TX[p.tx].loss; Q[par].circuits.append(P(loads=(), kind='tx', ph=3, v=480, kw=sum(dm.values()), va=p.kva*1000, pf=kw/p.kva if p.kva else 1, demand=sum(dm.values()), items=1, L=6., Lm=6., desc=f'{p.tx}, {T:g} kVA, to {t}', tag=p.tx, sub=t, dm=dm, dv=p.dv, motor=False, standby=False, rating=T))
        elif p.parent in Q: Q[p.parent].circuits.append(P(loads=(), kind='feeder', ph=3, v=480, kw=kw, va=max(p.kva, run_(p))*1000, pf=kw/max(p.kva, 1e-9) if kw else .86, demand=kw, items=1, L=feeder_len(Q[p.parent].room, p.room, 'B' if p.side == 'B' and not p.get('loc') and p.kind != 'LM' else 'A'), Lm=0, desc=f'Feeder to {t}', tag=t, sub=t, dm=p.dm, dv=p.dv, motor=False, standby=False)); Q[p.parent].circuits[-1].Lm = Q[p.parent].circuits[-1].L
    # the other side of a board fed from both: an alternate feeder with the same size, no load in normal operation
    for t, p in list(Q.items()):
        if p.kind in ('CB', 'LM'): b = p.parent[:-1]+'BA'['AB'.index(p.parent[-1])]; Q[b].circuits.append(P(loads=(), kind='alt', ph=3, v=480, kw=0., va=max(p.kva, run_(p))*1000, pf=.9, demand=0., items=1, L=feeder_len(Q[b].room, p.room), Lm=feeder_len(Q[b].room, p.room), desc=f'Other supply to {t}', tag=t, sub=t, dm=collections.Counter(), dv=0., motor=False, standby=False))
    BC = {f"HB-{c['code']}-{s}" for c in C if deck_bus(c) for s in 'AB'}                                  # boards whose deck has a busway: what hangs on it takes no poles in the board
    for t in BC:
        for c in Q[t].circuits:
            if c.sub and c.kind in ('feeder', 'alt') and (Q[c.sub].get('loc') or Q[c.sub].kind == 'HB'): c.tap = True; c.L = c.Lm = L.stub(Q[t].z, room(Q[c.sub].room))+10.
            elif c.loads and c.loads[0].get('tapped'): c.tap = True
    def balance(p):
        """one-phase circuits spread over the phases by their demand; circuits are divided until the phases differ by 15 % at most, if that can be done"""
        base = sum(c.va/3 for c in p.circuits if c.ph == 3 and c.kind != 'alt' and not c.standby); w = lambda c: 0. if c.standby else sum(l.kw/l.pf*l.df for l in c.loads)*1000; tol = .12
        def spread(C1):
            ph = [base]*3; G = [[], [], []]
            for c in sorted(C1, key=lambda c: (-w(c), c.desc)): k = min(range(3), key=lambda k: (round(ph[k], 3), len(G[k]))); G[k].append(c); ph[k] += w(c)
            for _ in range(200):
                hi, lo = max(range(3), key=lambda k: ph[k]), min(range(3), key=lambda k: ph[k]); gap = ph[hi]-ph[lo]; best = None
                for a in G[hi]:
                    for b in [None, *G[lo]]:
                        v = abs(gap-2*(w(a)-(w(b) if b else 0)))
                        if v < gap*.98-1e-6 and (best is None or v < best[0]): best = (v, a, b)
                if not best: break
                _, a, b = best; G[hi].remove(a); G[lo].append(a); ph[hi] -= w(a); ph[lo] += w(a)
                if b: G[lo].remove(b); G[hi].append(b); ph[hi] += w(b); ph[lo] -= w(b)
            m = sum(ph)/3; return G, ph, (max(abs(x-m) for x in ph)/m if m else 0.)
        for _ in range(60):
            C1 = [c for c in p.circuits if c.ph == 1]; G, ph, un = spread(C1)
            if un <= tol: break
            m0 = sum(ph)/3; q = [c for k in range(3) if ph[k] > m0*1.02 for c in G[k] if w(c) > 0 and not (c.kind in ('clight', 'slight', 'exit') and any(l.get('via') for l in c.loads)) and (len(c.loads) > 1 or c.loads and c.loads[0]['items'] > 1)]
            if not q: break
            c = max(q, key=w); ls = sorted(c.loads, key=lambda l: -l.kw)
            if len(ls) > 1: a, b = [], []; [(a if sum(x.kw for x in a) <= sum(x.kw for x in b) else b).append(l) for l in ls]
            else:
                l = ls[0]; n = l['items']; h = n//2; a, b = ([P({**l, 'items': m_, 'kw': l.kw*m_/n, 'pts': l.pts and l.pts[i:j], 'org': l.get('org') or l})] for m_, i, j in ((h, 0, h), (n-h, h, n)))
            i = p.circuits.index(c); p.circuits[i:i+1] = [mk(tuple(a)), mk(tuple(b))]
        for k in range(3): [c.__setitem__('phx', k) for c in G[k]]
        p.phase = ph; p.unbal = un
    [balance(p) for p in Q.values()]
    # breakers, wires, poles, phases, buses
    for t, p in Q.items():
        lossless = lambda c: c.va/(c.v*(SQ3 if c.ph == 3 else 1))
        for c in p.circuits:
            c.amps = lossless(c)
            if c.kind in ('light', 'em', 'exit', 'clight', 'slight', 'socket', 'csocket'): c.brk = 20
            elif c.kind == 'tx': c.amps = c.rating*1000/(480*SQ3); c.brk = up(c.amps*1.25, BRK)
            elif c.kind in ('feeder', 'alt'):
                mo_ = sorted((l.kw*1000/l.pf/(480*SQ3) for l in Q[c.sub].loads if l.motor and l.ph == 3 and l.v == 480), reverse=True) if Q[c.sub].kind in ('LM', 'AX') else []; c.brk = up(max(c.amps*(1+B.SPARE), mo_[0]*1.75+sum(mo_[1:])*.5 if mo_ else 0), [q for q in BRK if q >= (40 if Q[c.sub].get('loc') else 60)])      # the largest motor may start while the others run
            elif c.motor: c.brk = up(max(15, c.amps*1.75), BRK)
            else: c.brk = up(max(20, c.amps*1.25), BRK)
            need_a = c.brk if not c.motor else max(c.amps*1.25, 15); n = 1 if need_a <= 420 else math.ceil(need_a/380); c.n = n; c.wire = next(w[0] for w in WIRE if (w[1] if w[0] not in ('12', '10') else {'12': 20 if not c.motor else 25, '10': 30 if not c.motor else 35}[w[0]])*n >= need_a-1e-6); c.minwire = c.wire
    # split of three-phase and one-phase circuits over the poles
    for t, p in Q.items():
        inb = [c for c in p.circuits if not c.get('tap')]; used = sum(c.ph for c in inb); n3 = sum(c.ph == 3 for c in inb); most = max(sum(c.ph == 1 and c.phx == k for c in inb) for k in range(3)); size = next(q for q in [18, 30, 42, 54, 66, 84, 126, 168, 210, 252, 294, 336, 378, 420] if q >= max(used*(1+B.SPARE), 12, 3*(n3+most))); p.poles = size; p.sections = math.ceil(size/84); p.used = used; free = [i for i in range(size)]
        for c in [c for c in inb if c.ph == 3]: i = next(i for i in free if i+4 in free and i+2 in free and (i//2) % 3 == 0); c.pole = [i+1, i+3, i+5]; [free.remove(q) for q in (i, i+2, i+4)]
        for c in sorted([c for c in inb if c.ph == 1], key=lambda c: -c.va): i = next(i for i in free if (i//2) % 3 == c.phx); c.pole = [i+1]; free.remove(i)
        for i, c in enumerate(c for c in p.circuits if c.get('tap')): c.pole = [301+i]                       # tap boxes on the deck busway are numbered from 301
        amp = p.kva*1000/(p.v*SQ3); p.amps = amp; p.main = up(max(amp*(1+B.SPARE), 60), BRK); p.bus = up(p.main, BUS); p.circuits.sort(key=lambda c: c.pole[0]); [c.__setitem__('no', c.pole[0]) for c in p.circuits]; [(l.__setitem__('ckt', (t, c.no)), l.get('org') is not None and l.org.setdefault('ckt', (t, c.no))) for c in p.circuits for l in c.loads if 'items' in l]
    # ---------------------------------------------------------- UPS: class 1 of a group on two units, each big enough for all of it; the battery of both together lasts 90 min
    U = {}; G_ = {'U': 'upper tower and bridge', 'L': 'lower tower', 'M': 'main decks and hangar', 'R': 'reactor housing'}
    for g in 'ULMR':
        fed = [p for p in Q.values() if p.parent == f'UO-{g}']; kw = sum(sum(p.dm.values()) for p in fed); var = sum(p.dv for p in fed); kva = math.hypot(kw, var); unit = up(kva*(1+B.SPARE), [50, 75, 100, 150, 200, 250, 300, 400, 500, 625, 750, 1000]); eff = .96; kwh = kw*1.5/eff/.90/.80; cab = math.ceil(kwh/2/110)
        for p in fed: p.normal = p.side if p.kind == 'LS' else nsd[p.code]
        for _ in range(4):                                                                              # data boards change places until both units carry about the same
            k_ = {s: sum(sum(p.dm.values()) for p in fed if p.normal == s) for s in 'AB'}; h_ = max('AB', key=k_.get); gap = k_[h_]-k_[opp(h_)]; q_ = [p for p in fed if p.kind == 'UB' and p.normal == h_ and sum(p.dm.values()) < gap and not any(l.src == 'T' for t in Q for c in Q[t].circuits for l in c.loads if 'src' in l and t.split('-')[0] in ('UB', 'DU') and Q[t].code == p.code)]
            if not q_: break
            max(q_, key=lambda p: -abs(sum(p.dm.values())-gap/2)).normal = opp(h_)
        str_ = {s: sum(sum(p.dm.values()) for p in fed if p.normal == s) for s in 'AB'}; cab = max(cab, math.ceil(max(str_.values())*1.5/eff/.90/.80/110))
        U[g] = P(string=str_, smins={s: cab*110*.90*.80*eff/str_[s]*60 for s in 'AB'}, group=g, name=G_[g], kw=kw, kva=kva, var=var, unit=unit, kwh=kwh, cabinets=cab, installed=cab*2*110, mins=cab*2*110*.90*.80*eff/kw*60, eff=eff, rooms=UPS[g], boards=[p.tag for p in fed], recharge=cab*2*110*.9/12/.94, loss=kw*(1/eff-1))
    # ---------------------------------------------------------- busways and unit substations
    S = {}; W = {}
    for g in GROUPS:
        for s in 'AB': S[f'USS-{g}-{s}'] = P(tag=f'USS-{g}-{s}', group=g, side=s, room=SUB[g][s], z=Z(SUB[g][s]), feeds=[])
    def riser_point(g, s, z=0): return RISER['R'] if g == 'R' else RISER['C'] if z < -40 else RISER['A'] if g == 'U' or s == 'A' else RISER['B']
    dfeed = {}
    for t, p in Q.items():
        if p.kind == 'HB' and p.parent.startswith('USS'):
            u = S[p.parent]; g, s = u.group, u.side; z = p.z; q = riser_point(g, s, z); gd = L.near(z, q); top = Z(SUB[g][s]); a = L.near(top, q); h0 = L.dist(top, L.tap(top, u.room), a)+L.stub(top, room(u.room))+math.dist(a, q)+6; h1 = L.dist(z, gd, L.tap(z, p.room))+L.stub(z, room(p.room))+math.dist(gd, q)+6
            if g in 'MC': h0 = 0.; top = z; h1 = trunk_tap(p.room, s)[1]
            dfeed[t] = P(direct=g == 'L' and p.code == '13', board=t, uss=p.parent, run=h0, rise=vert(top, z), tail=h1, kw=sum(p.dm.values()), var=p.dv)
    for l in big:
        if l.get('fixed'): continue
        if Z(l.room) == -4 and l.board.startswith('USS-M') and l.get('src') == 'M' and not adjoin(S[l.board].room, l.room) and room(l.room).c.x*(1 if l.board[-1] == 'A' else -1) > 0: l.under = True; l.L = sum(abs(a-b) for a, b in zip(room(S[l.board].room).c.coords[0], room(l.room).c.coords[0]))+24.; continue      # chillers further out: through the void under deck 24
        if l.board.startswith('USS-R') and stacked(l.room): l.under = True; l.L = sum(abs(a-b) for a, b in zip(room(S[l.board].room).c.coords[0], room(l.room).c.coords[0]))+vert(68, Z(l.room))+14.; continue
        if l in grow: l.L = L.stub(l.z, room(l.room))+10.; continue
        u = S[l.board]; zz = l.z; q = riser_point(u.group, u.side, zz); g1 = L.near(zz, q); same = zz == u.z; l.L = 24. if adjoin(u.room, l.room) else L.reach(zz, u.room, room(l.room))+8 if same else L.dist(u.z, L.tap(u.z, u.room), L.near(u.z, q))+vert(u.z, zz)+L.dist(zz, g1, L.tap(zz, l.room))+25
    full = {}
    for g in GROUPS:
        hb = {s: [t for t in dfeed if dfeed[t].uss == f'USS-{g}-{s}'] for s in 'AB'}; bg = {s: [l for l in big if l.board == f'USS-{g}-{s}'] for s in 'AB'}; un = U.get(g)
        for s in 'AB':
            u = S[f'USS-{g}-{s}']; o = 'BA'['AB'.index(s)]; norm = collections.Counter(); var = 0; ess = collections.Counter(); evar = 0
            for t in hb[s]: norm.update(Q[t].dm); var += Q[t].dv
            for l in bg[s]: norm[l.cls] += l.kw*l.df; var += l.kw*l.df*math.tan(math.acos(l.pf))
            half = sum(sum(Q[b].dm.values()) for b in un.boards if Q[b].normal == s) if un else 0.; norm[1] += half/(un.eff if un else 1); var += half*.1                     # UPS input at power factor .99
            u.normal = norm; u.var = var; u.kw = sum(norm.values())*DIV; u.kva = math.hypot(u.kw, var*DIV)
        for s in 'AB':
            u = S[f'USS-{g}-{s}']; o = S[f"USS-{g}-{'BA'['AB'.index(s)]}"]; e = collections.Counter(u.normal)+collections.Counter(o.normal); mine = hb[s]; [e.subtract(Q[t].dm) for t in hb[o.side]]; [e.update(Q[t[:-1]+o.side].dm) for t in mine]; ov = o.var-sum(Q[t].dv for t in hb[o.side])+sum(Q[t[:-1]+o.side].dv for t in mine); e = collections.Counter({k: max(0., v) for k, v in e.items()}); tot = sum(e.values()); ex = tot-e[4]; r = (u.var+ov)/tot if tot else 0; u.lost = ex*DIV; u.lost_kva = math.hypot(u.lost, ex*r*DIV); u.shed = e[4]*DIV; u.rating = up(max(u.lost_kva*1.1, (u.kva)*(1+B.SPARE)), USS_KVA); u.fla = u.rating*1000/(480*SQ3); u.main = up(u.fla, [1200, 1600, 2000, 2500, 3000, 4000, 5000]); u.loss = u.rating*(.0025+.0095*(u.kva/u.rating)**2); u.loss_max = u.rating*(.0025+.0095*(u.lost_kva/u.rating)**2)
    # riser busway: one run per side and group; carries both sides' essential load after the change-over
    for g in GROUPS:
        for s in 'AB':
            T = [dfeed[t] for t in dfeed if dfeed[t].uss == f'USS-{g}-{s}']; kva = 0; o = 'BA'['AB'.index(s)]
            for x in T:
                e = collections.Counter(Q[x.board].dm)+collections.Counter(Q[x.board[:-1]+o].dm); ex = sum(e.values())-e[4]; x.full = math.hypot(ex, (Q[x.board].dv+Q[x.board[:-1]+o].dv)*ex/max(sum(e.values()), 1e-9)); x.normal = math.hypot(x.kw, x.var); x.amps = x.full*1000/(480*SQ3); x.brk = up(max(x.amps*(1+B.SPARE), x.normal*1000/(480*SQ3)*(1+B.SPARE), 100), [100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500, 600, 800, 1000, 1200, 1600]); x.n = 1 if x.brk <= 420 else 2 if x.brk <= 760 else 3 if x.brk <= 1140 else math.ceil(x.brk/380); x.wire = next(w[0] for w in WIRE if w[1]*x.n >= x.brk)
            if g in 'MC': continue
            T = [x for x in T if not x.direct]; z0 = Z(SUB[g][s]); upk = sum(x.full for x in T if Z(Q[x.board].room) > z0)*DIV; dn = sum(x.full for x in T if Z(Q[x.board].room) <= z0)*DIV; nw = sum(x.normal for x in T)*DIV; f = lambda k: up(k*1000/(480*SQ3), list(BUSWAY)); W[f'BW-{g}-{s}'] = P(tag=f'BW-{g}-{s}', uss=f'USS-{g}-{s}', up=upk, down=dn, feed=upk+dn, now=nw, frame=f(max((upk+dn)*1.15, nw*(1+B.SPARE))), taps=sorted([x.board for x in T], key=lambda t: -Q[t].z), top=max(Q[x.board].z for x in T), bottom=min(Q[x.board].z for x in T), base=z0)
    CW = trunks(S, dfeed, Q, grow); ups_trunk(U['M'], Q); BD = {}
    for t, p in Q.items():                                                                              # a board that may have to carry the other half
        if p.kind == 'HB': o = Q[t[:-1]+'BA'['AB'.index(t[-1])]]; e = collections.Counter(p.dm)+collections.Counter(o.dm); ex = sum(e.values())-e[4]; p.full = max(p.kva, math.hypot(ex, (p.dv+o.dv)*ex/max(sum(e.values()), 1e-9))); p.main = up(max(p.kva, p.full, 64)*(1+B.SPARE)*1000/(480*SQ3), [q for q in BRK if q >= 100]); p.bus = up(p.main, BUS)
        else: p.full = p.kva
    for t, x in dfeed.items(): Q[t].main = x.brk = max(Q[t].main, x.brk); Q[t].bus = up(x.brk, BUS); x.n = 1 if x.brk <= 420 else 2 if x.brk <= 760 else 3 if x.brk <= 1140 else math.ceil(x.brk/380); x.wire = next(w[0] for w in WIRE if w[1]*x.n >= x.brk)
    for p in Q.values():                                                                                # feeders to boards on the ring are sized for the change-over as well
        for c in p.circuits:
            if c.kind in ('feeder',) and Q[c.sub].kind == 'HB': c.brk = max(c.brk, Q[c.sub].main); c.amps = Q[c.sub].full*1000/(480*SQ3); c.n = 1 if c.brk <= 420 else math.ceil(c.brk/380); c.wire = c.minwire = next(w[0] for w in WIRE if w[1]*c.n >= c.brk)
            if c.kind in ('feeder', 'alt') and Q[c.sub].kind != 'HB': Q[c.sub].main = c.brk; Q[c.sub].bus = up(c.brk, BUS)
            if c.kind == 'tx': q = Q[c.sub]; q.main = up(TX[c.tag].kva*1000/(208*SQ3)*1.0, BRK); q.bus = up(q.main, BUS)
    for t in sorted(BC):                                                                                # the deck busways: from the tap box at the riser (or the substation on its own deck) past the electrical room to every closet and big motor
        x = dfeed[t]; p = Q[t]; u = S[x.uss]; z = p.z; g0 = L.tap(z, u.room) if u.z == z else L.near(z, riser_point(u.group, u.side, z)); fr = next(f for f in BUS_D if f >= x.brk); r_, x_, w_ = BUS_D[fr]; tp = [c for c in p.circuits if c.get('tap')]; to = {'': L.tap(z, p.room)}; to.update({c.no: L.tap(z, Q[c.sub].room if c.sub else c.loads[0].room) for c in tp})
        own = {'': max(0., p.kva-sum(c.va for c in tp if c.kind != 'alt')/1000), **{c.no: c.va/1000 for c in tp}}; way = {k: [tuple(sorted(e)) for e in zip(q, q[1:])] for k, n in to.items() for q in [L.path_between(z, g0, n)]}; I = collections.Counter(); f_ = max(1., x.full/max(x.normal, 1e-9))*1000/(480*SQ3); [I.update({e: own[k]*f_}) for k, w in way.items() for e in w]
        zz = lambda w: complex(r_, x_)*sum(math.dist(*e) for e in w)/1000; vv = lambda w: 100*SQ3*sum(I[e]*math.dist(*e)/1000*(r_*.9+x_*.44) for e in w)/480; x.bd = f"BD-{t[3:]}"; x.zf_bus = zz(way[''])+complex(r_, x_)*(L.stub(z, room(p.room))+4)/1000; x.vf_bus = vv(way['']); x.wire, x.n = 'bus', fr
        if u.z == z: x.run = 0.
        BD[x.bd] = P(tag=x.bd, board=t, uss=x.uss, side=t[-1], z=z, frame=fr, w=w_, brk=x.brk, amps=x.amps, edges={e: I[e] for e in I}, length=sum(math.dist(*e) for e in I), taps={c.no: P(node=to[c.no], load=c.tag or c.sub, brk=c.brk, kva=c.va/1000, alt=c.kind == 'alt') for c in tp}, own_deck=u.z == z)
        for c in tp: c.zx = zz(way[c.no]); c.vx = vv(way[c.no])
    # ---------------------------------------------------------- medium voltage
    tot = collections.Counter(); var = 0
    for u in S.values(): tot.update({k: v*DIV for k, v in u.normal.items()}); var += u.var*DIV
    fab = {s: P(k3=sum(q[3]*q[4] for q in FAB if q[2] == s and q[5] == 3), k4=sum(q[3]*q[4] for q in FAB if q[2] == s and q[5] == 4), tan=.62) for s in 'AB'}; furn = FURNACE['kw']; f3, f4 = (sum(q[k] for q in fab.values()) for k in ('k3', 'k4')); tot[3] += f3; tot[4] += f4+furn; hx = {s: P(k3=sum(q[3]*q[4] for q in HEX if q[2] == s and q[5] == 3), k4=sum(q[3]*q[4] for q in HEX if q[2] == s and q[5] == 4)) for s in 'AB'}; tot[3] += hx['A'].k3+hx['B'].k3; tot[4] += hx['A'].k4+hx['B'].k4; var += sum(q.k3+q.k4 for q in hx.values())*.62; var += (f3+f4)*.62+furn*math.tan(math.acos(FURNACE['pf']))      # the fabrication hall has its own transformers on the 13.8 kV of the bow
    loss = sum(u.loss for u in S.values()); aux, eng = AUX_KW-(11.+.5)*DIV, round(ENG_KW-sum(q[2]*q[7] for q in NEW_HALLS if q[0].startswith('ENP-') and q[3] == 3)/2*DIV); tot[2] += 2*aux; tot[3] += loss+2*eng; var += 2*(aux+eng)*.6; total = sum(tot.values()); ess = total-tot[4]; kva = math.hypot(total, var); g_ = sum(l.kw*l.df for l in grow)*DIV+furn+sum(q[3]*q[4] for q in FAB if q[5] == 4 and '-LT' not in q[0] and '-SO' not in q[0])+sum(l.kw*l.df for l in loads if (l.tag or '').startswith('VEH-29-CH'))*DIV; need_ = max(total/3*1.1, (total-g_)/2*1.05, ess/2*1.1); unit = int(CE.KW); gen_kva = unit/.8      # any two carry everything except the crop lights, the furnace, the big machines of the fabrication hall and the vehicle charging, any three carry everything
    epu_need = tot[1]+tot[2]+tot[3]; epu = up(1.03*max(epu_need/2, *(sum(v*DIV for g in GROUPS for k, v in S[f'USS-{g}-{s}'].normal.items() if k != 4)+loss/2+aux+eng+fab[s].k3+hx[s].k3 for s in 'AB')), [1000, 1500, 2000, 2400, 2600, 2800, 3000, 3200, 3400, 3600, 4000, 4400, 4800, 5200, 5600]); MV = P(gen_need=need_, total=total, by=tot, var=var, kva=kva, ess=ess, gen_kw=unit, gen_kva=gen_kva, gen_amps=gen_kva*1000/(B.V_GEN*SQ3), xd=.15, aux=aux, eng=eng, epu=epu, epu_need=epu_need, loss=loss, fab=fab, furn=furn, shed0=g_, hx=hx, cool={s: P(rows=[q for q in cool if cool_side(q) == s], kw=sum(q['kw'] for q in cool if cool_side(q) == s), run=sum(cool_run(q, cool) for q in cool if cool_side(q) == s)) for s in 'AB'})
    mvL = {}
    for k_ in CE.SETS: mvL[f'SSTG-{k_}'] = CE.length(k_)
    TZ = 0; spine = lambda s: (8.+68+4, math.dist(SHAFT_A, L.near(0, SHAFT_A))+plen(0, mv_path('spine', 'A')), 14.) if s == 'A' else (L.dist(68, L.tap(68, MSG[s]), L.near(68, RISER['R']))+68+8, SPINE_Y-RISER['R'][1]+plen(0, mv_path('spine', 'B')), 24.+2*(2.-BAY_Z)+6.2)      # all 13.8 kV of the bow runs on deck 23 and drops through the floor into the Switchgear rooms: the lane of deck 24 is full of busway
    for s in 'AB': a = spine(s); mvL[f'spine {s}'] = sum(a); MV[f'spine_{s}'] = a
    foot = lambda s: plen(0, mv_path('riser', s))+14
    for s in 'AB': zl = Z(SUB['L'][s]); mvL[f'L {s}'] = foot(s)+vert(TZ, zl)+L.dist(zl, L.near(zl, RISER[s]), L.tap(zl, SUB['L'][s]))+8
    zu = Z(SUB['U']['A']); mvL['U A'] = foot('A')+vert(TZ, zu)+L.dist(zu, L.near(zu, RISER['A']), L.tap(zu, SUB['U']['A']))+8; mvL['U B'] = foot('B')+vert(TZ, 64)+L.dist(64, L.near(64, RISER['B']), L.near(64, RISER['A']))+4+L.dist(zu, L.near(zu, RISER['A']), L.tap(zu, SUB['U']['B']))+8
    for s in 'AB': mvL[f'M {s}'] = 15.; mvL[f'C {s}'] = 30.; mvL[f'EPU-{s}'] = plen(0, mv_path('EPU', s))+28
    mvL['aft tie'] = 16.;      # straight through the wall between the two rooms
    mvL['fore tie'] = L.dist(TZ, over(TSG['A']), over(TSG['B']))+28;
    for s in 'AB': mvL[f'FAB {s}'] = L.dist(TZ, over(TSG[s]), L.near(TZ, FAB_WAY))+14+math.dist(FAB_WAY, (12., 182.))+4+(35. if s == 'B' else 0.)      # through the passage to the pit; the furnace stands 35 m further
    for s in 'AB': mvL[f'HX {s}'] = (80. if s == 'A' else L.dist(68, L.tap(68, MSG[s]), L.near(68, RISER['R']))+76.)+math.dist(SHAFT_A if s == 'A' else RISER['R'], (HX_AT[s][0], HX_AT[s][1]))+12.      # down the aft riser to deck 23, through the reactor hall gallery and the door of the hot bay
    for s in 'AB': r_ = OP['rooms'][s]; mvL[f'OP {s}'] = L.dist(68, L.tap(68, MSG[s]), L.tap(68, r_))+L.stub(68, room(r_))+14.      # on deck 6 from the switchgear to the room of the drive
    hk = 1.18*max(hx['A'].k3+hx['B'].k3, *(q.k3+q.k4+MV.cool[s].run*1.05 for s, q in hx.items())); fk = {s: math.hypot(fab[s].k3+fab[s].k4, (fab[s].k3+fab[s].k4)*.62) for s in 'AB'}; fur = furn/FURNACE['pf']; MV.L = mvL; MV.cable = {}
    MW_ = [('2/0', 195, .35, .15, 16.), ('4/0', 260, .22, .14, 25.), ('350', 345, .13, .13, 35.), ('500', 420, .095, .125, 50.), ('2 x 350', 690, .065, .065, 70.), ('2 x 500', 840, .0475, .0625, 99.), ('3 x 500', 1260, .032, .042, 99.)]; load_ = lambda gs: max(sum(S[f'USS-{g}-A'].lost_kva for g in gs), *(sum(S[f'USS-{g}-{s}'].kva for g in gs) for s in 'AB')); fwd = max(load_('ULMC')+f3*1.18, *(sum(S[f'USS-{g}-{s}'].kva for g in 'ULMC')+fk[s]+(fur if s == 'B' else 0) for s in 'AB'))   # 15 kV shielded EPR copper, 3 x 1C in tray: A, ohm per km, ohm per km, kA for 0.2 s
    GW_ = [('500', round(CE.least('500')), .095, .125, 50.), ('750', round(CE.least('750')), .064, .118, 75.)]      # cables of the generators: A at the hottest place of their way; NFPA 70 article 445.13 asks for 115 % of the generator current
    for k_ in mvL: i = MV.gen_amps if k_.startswith('SSTG') else (fk[k_[-1]]+(fur if k_[-1] == 'B' else 0))*1000/(B.V_GEN*SQ3) if k_.startswith('FAB') else hk*1000/(B.V_GEN*SQ3) if k_.startswith('HX') else epu/.9*1000/(B.V_GEN*SQ3) if k_.startswith('EPU') else OP_KW/OP['pf']*1000/(B.V_GEN*SQ3) if k_.startswith('OP') else 2*MV.gen_amps if k_ == 'aft tie' else (load_(k_[0]) if k_[0] in 'ULMC' and k_[1] == ' ' else fwd)*1000/(B.V_GEN*SQ3); w = next(w for w in (GW_ if k_.startswith('SSTG') else MW_) if w[1] >= i*(1.15 if k_.startswith('SSTG') else 1.25)); MV.cable[k_] = P(wire=w[0], amp=w[1], r=w[2], x=w[3], ka=w[4], L=mvL[k_], i=i, vd=100*SQ3*i*mvL[k_]/1000*(w[2]*.85+w[3]*.53)/B.V_GEN)
    # ---------------------------------------------------------- short circuit: largest (both sides tied, all generators running, motors feeding back) and at the end of each circuit
    base = 10.                                                                                         # MVA
    zg = 1j*MV.xd*base/(gen_kva/1000)/4; zc = lambda k_, v=13.8: complex(MV.cable[k_].r, MV.cable[k_].x)*MV.cable[k_].L/1000/(v*v/base); src = {'msg': zg+1/sum(1/zc(f'SSTG-{k_}') for k_ in CE.SETS)}; SC = {}
    for s in 'AB': src[f'tsg{s}'] = src['msg']+zc(f'spine {s}')*.5; SC[f'TSG-{s}'] = base/(SQ3*13.8)/abs(src[f'tsg{s}'])
    SC['MSG-A'] = SC['MSG-B'] = base/(SQ3*13.8)/abs(src['msg']); zb = .48**2/base; Zat = {}
    mot = {g: sum(l.kw*l.df/l.pf for l in loads if l.motor and by[l.code]['group'] == g) for g in GROUPS}
    for n, u in S.items():
        g, s = u.group, u.side; up_ = src['msg'] if g == 'R' else src[f'tsg{s}']+(zc(f'{g} {s}') if g in 'ULMC' else 0); a = math.atan(XR_S); zt = ZS/100*base/(u.rating/1000)*complex(math.cos(a), math.sin(a)); u.zsrc = (up_+zt)*zb; im = 4*mot[g]*1000/(480*SQ3)/1000; u.isc = 480/SQ3/abs(u.zsrc)/1000+im; Zat[n] = 480/SQ3/(u.isc*1000)*u.zsrc/abs(u.zsrc); u.aic = up(u.isc*1.05, [42, 65, 85, 100]); u.mot = im
    for t, x in dfeed.items():
        w = None if x.direct else W.get(f"BW-{S[x.uss].group}-{S[x.uss].side}"); r_, x_, _ = BUSWAY[w.frame] if w else (0., 0., 0.); x.zb = z_wire('500', 2, x.run+4) if x.direct else x.get('bus_z') or complex(r_, x_)*(x.run+x.rise)/1000; x.zf = x.zf_bus if 'bd' in x else z_wire(x.wire, x.n, x.tail); Zat[t] = Zat[x.uss]+x.zb+x.zf; 
        p = Q[t]; bi = sum(y.full for y in dfeed.values() if y.uss == x.uss)*DIV*1000/(480*SQ3); pf = .9; fv = lambda: (x.bus_vd if 'bus_vd' in x else 100*SQ3*bi*.6*(x.zb.real*pf+x.zb.imag*.44)/480)+(x.vf_bus if 'bd' in x else 100*SQ3*x.amps*(x.zf.real*pf+x.zf.imag*.44)/480)
        while 'bd' not in x and fv() > (1.5 if w else max(2.4, x.bus_vd+.8)) and WI[x.wire] < WI['500']: x.wire = WIRE[WI[x.wire]+1][0]; x.zf = z_wire(x.wire, x.n, x.tail); Zat[t] = Zat[x.uss]+x.zb+x.zf
        while not w and 'bd' not in x and fv() > max(2.4, x.bus_vd+.8) and x.n < 2: x.n += 1; x.zf = z_wire(x.wire, x.n, x.tail); Zat[t] = Zat[x.uss]+x.zf
        x.vd = fv()
        for c in p.circuits:
            if c.get('tap'): c.zt = Zat[x.uss]+x.zb+c.zx; c.vt = x.vd-x.vf_bus+c.vx
        # the whole riser at .6 of its length in the mean
    def drop(c, Lm, load_a): r_ = z_wire(c.wire, c.n, Lm); k = SQ3 if c.ph == 3 else 2; pf = c.pf or .9; return 100*k*load_a*(r_.real*pf+r_.imag*math.sin(math.acos(min(pf, 1))))/c.v
    done = set(); ordr = sorted(Q, key=rank, reverse=True)
    def ups_z(g): return .12*480/SQ3/(U[g].unit*1000/(480*SQ3))      # a UPS on its bypass sees the substation; on battery its fault current is limited, so the largest current is that of the bypass
    for g in 'ULMR':
        zz = Zat[f'USS-{g}-A']; f = U[g]; f.isc = 480/SQ3/abs(zz+z_wire('500', max(1, math.ceil(f.unit*1000/(480*SQ3)*1.25/380)), 30))/1000; Zat[f'UO-{g}'] = zz+z_wire('500', max(1, math.ceil(f.unit*1000/(480*SQ3)*1.25/380)), 30)
        for t in f.boards:
            if g == 'M':
                p = Q[t]; amp = p.kva*1000/(480*SQ3); brk = up(max(60, amp*(1+B.SPARE)), BRK); w = next(i for i, w in enumerate(WIRE) if w[1] >= brk); tl = trunk_tap(p.room, 'A')[1]; v0 = max(f.trunk[s].vd[t] for s in 'AB'); f_ = lambda w: 100*SQ3*amp*(z_wire(WIRE[w][0], 1, tl).real*.95+z_wire(WIRE[w][0], 1, tl).imag*.3)/480
                while f_(w) > .6 and w < len(WIRE)-1: w += 1
                p.feed = P(brk=brk, wire=WIRE[w][0], n=1, L=tl, vd=v0+f_(w), amps=amp); p.main = brk; p.bus = up(brk, BUS); Zat[t] = Zat['UO-M']+sum((z_wire(*f.trunk['A'].wires[e], math.dist(*e)) for e in f.trunk['A'].way[t]), 0j)+z_wire(WIRE[w][0], 1, tl); p.vdf = p.feed.vd; continue
            p = Q[t]; z0 = Z(f.rooms['A']); q = RISER['R'] if g == 'R' else RISER['A']
            if t == f.boards[0]:                                                                         # one trunk cable a side to the riser and through the decks, with a fused tap box at each deck
                far = [Q[b] for b in f.boards if Q[b].z != z0 and not ups_up(Q[b])]; am = sum(b.kva for b in far)*DIV*1000/(480*SQ3); f.riser = {}
                for s in 'AB':
                    a = L.near(z0, ups_riser(g, s)); h = L.dist(z0, L.tap(z0, f.rooms[s]), a)+L.stub(z0, room(f.rooms[s]))+8; v_ = max(vert(z0, b.z) for b in far); n = 1 if am*1.25 <= 380 else 2; i = next(i for i, w in enumerate(WIRE) if w[1]*n >= max(am*1.25, 60)); k_ = lambda i: 100*SQ3*am*(z_wire(WIRE[i][0], n, h+v_*.6).real*.95+z_wire(WIRE[i][0], n, h+v_*.6).imag*.3)/480
                    while k_(i) > 1.2 and i < WI['500']: i += 1
                    f.riser[s] = P(wire=WIRE[i][0], n=n, h=h, amps=am, vd=k_(i), boards=[b.tag for b in far], v=v_)
            if p.z != z0 and not ups_up(p):
                T_ = f.riser['A']; d = max(L.dist(p.z, L.near(p.z, ups_riser(g, s)), L.tap(p.z, p.room)) for s in 'AB')+L.stub(p.z, room(p.room))+10; amp = p.kva*1000/(480*SQ3); brk = up(max(60, amp*(1+B.SPARE)), BRK); w = next(i for i, w in enumerate(WIRE) if w[1] >= brk); f_ = lambda w: 100*SQ3*amp*(z_wire(WIRE[w][0], 1, d).real*.95+z_wire(WIRE[w][0], 1, d).imag*.3)/480
                while f_(w) > .8 and w < len(WIRE)-1: w += 1
                p.feed = P(brk=brk, wire=WIRE[w][0], n=1, L=d, vd=max(q_.vd for q_ in f.riser.values())+f_(w), amps=amp); p.main = brk; p.bus = up(brk, BUS); Zat[t] = Zat[f'UO-{g}']+z_wire(T_.wire, T_.n, T_.h+vert(z0, p.z))+z_wire(WIRE[w][0], 1, d); p.vdf = p.feed.vd; continue
            q = RISER['R'] if g == 'R' else RISER['C'] if p.z < -40 else RISER['A']; a, b = L.near(z0, q), L.near(p.z, q); d = L.dist(z0, L.tap(z0, f.rooms['A']), L.tap(z0, p.room))+18 if z0 == p.z else L.dist(p.z, ups_up(p), L.tap(p.z, p.room))+vert(z0, p.z)+24 if ups_up(p) else L.dist(z0, L.tap(z0, f.rooms['A']), a)+vert(z0, p.z)+L.dist(p.z, b, L.tap(p.z, p.room))+18; amp = p.kva*1000/(480*SQ3); brk = up(max(60, amp*(1+B.SPARE)), BRK); w = next(i for i, w in enumerate(WIRE) if w[1]*(1 if brk <= 420 else 2) >= brk); n = 1 if brk <= 420 else 2
            while 100*SQ3*amp*(z_wire(WIRE[w][0], n, d).real*.95+z_wire(WIRE[w][0], n, d).imag*.3)/480 > (2.5 if ups_up(p) else 1.6) and w < len(WIRE)-1: w += 1
            p.feed = P(brk=brk, wire=WIRE[w][0], n=n, L=d, vd=100*SQ3*amp*(z_wire(WIRE[w][0], n, d).real*.95+z_wire(WIRE[w][0], n, d).imag*.3)/480, amps=amp); p.main = brk; p.bus = up(brk, BUS); Zat[t] = Zat[f'UO-{g}']+z_wire(WIRE[w][0], n, d); p.vdf = p.feed.vd
    for t, x in dfeed.items(): Q[t].vdf = x.vd; Q[t].feed = P(brk=x.brk, wire=x.wire, n=x.n, L=x.tail, vd=x.vd, amps=x.amps)
    def walk(t):
        p = Q[t]; z0 = Zat[t]; p.isc = p.v/SQ3/abs(z0)/1000; p.aic = up(p.isc*1.05, AIC[p.v])
        for c in p.circuits:
            z0, v0 = (c.zt, c.vt) if c.get('tap') else (Zat[t], p.vdf)
            if c.kind == 'tx':
                T = TX[c.tag]; a = math.atan(XR_T if T.kva < 150 else 3.); ztx = T.z/100*480**2/(T.kva*1000)*complex(math.cos(a), math.sin(a)); wf = c.wire; la = c.va/1000*1000/(480*SQ3); c.vd = drop(c, c.Lm, la); T.brk = c.brk; T.wire = c.wire; sec = up(T.kva*1000/(208*SQ3), BRK); n = 1 if sec <= 420 else math.ceil(sec/380); w2 = next(w[0] for w in WIRE if w[1]*n >= sec); T.sec, T.n2, T.w2 = sec, n, w2; Q[c.sub].main = sec; Q[c.sub].bus = up(sec, BUS); zz = (z0+z_wire(c.wire, 1, c.L)+ztx)*(208/480)**2+z_wire(w2, n, 4.); Zat[c.sub] = zz; i2 = Q[c.sub].kva*1000/(208*SQ3); vs = 100*SQ3*i2*(z_wire(w2, n, 4.).real*.95+z_wire(w2, n, 4.).imag*.3)/208; T.reg = 100*(i2*208*SQ3/1000/T.kva)*(T.z/100)*(math.cos(a)*.95+math.sin(a)*.31); T.tap = 2.5 if p.vdf+c.vd+vs+T.reg > 2.5 else 0.; Q[c.sub].vdf = p.vdf+c.vd+vs+T.reg-T.tap; Q[c.sub].feed = P(brk=c.brk, wire=c.wire, n=1, L=c.L, vd=c.vd+vs, amps=la); walk(c.sub)
            elif c.kind in ('feeder', 'alt'):
                la = max(Q[c.sub].kva, 1.)*1.25*1000/(480*SQ3); w = WI[c.wire]; lim = max(1., VD_RING-v0 if Q[c.sub].kind == 'HB' else VD_FEED-v0)
                while drop(c, c.L, la) > lim and w < len(WIRE)-1: w += 1; c.wire = WIRE[w][0]
                while drop(c, c.L, la) > lim and c.n < 6: c.n += 1
                c.vd = drop(c, c.L, la)
                if c.kind == 'feeder' : Zat[c.sub] = z0+z_wire(c.wire, c.n, c.L); Q[c.sub].vdf = v0+c.vd; Q[c.sub].feed = P(brk=c.brk, wire=c.wire, n=c.n, L=c.L, vd=c.vd, amps=la); walk(c.sub)
            else:
                w = WI[c.wire]; la = c.amps
                def least():                                                                           # a line to neutral or bonding wire fault at the far end must trip the breaker at once (TRIP; 8 x for motors)
                    zl = z_wire(c.wire, c.n, c.L); e_ = z_wire(up_egc(c), 1, c.L); return .8*(c.v if c.ph == 1 else c.v/SQ3)/abs(z0+zl+e_)
                while w < len(WIRE)-1 and (drop(c, c.Lm, la) > min(VD_BRANCH, VD_TOTAL-v0) or least() < TRIP*c.brk*(1.33 if c.motor else 1)): w += 1; c.wire = WIRE[w][0]
                c.vd = drop(c, c.Lm, la); c.imin = least(); c.egc = up_egc(c)
            c.setdefault('egc', egc(c.brk)); c.isc = p.v/SQ3/abs(z0+z_wire(c.wire, c.n, c.L))/1000; c.aic = p.aic
    def up_egc(c):                                                                                     # the bonding wire grows with the phase wires (NEC 250.122(B))
        k = WIRE[WI[c.wire]][4]/WIRE[WI[c.minwire]][4]; a = WIRE[WI[egc(c.brk)]][4]*k; return next((w[0] for w in WIRE if w[4] >= a-.05), '600') if WI[c.wire] > WI[egc(c.brk)] else c.wire
    for t in ordr:
        if Q[t].parent.startswith(('USS', 'UO')): walk(t)
    for l in big:
        l.amps = amps(l.kw, 480, 3, l.pf); l.brk = up(l.amps*(1.75 if l.motor else 1.25), BRK); l.need = l.amps*1.25 if l.motor else l.brk
        if own_pipe(l): l.hp = hp_of(l.kw); l.amps, l.lra = FLA[l.hp]; l.need = l.amps*1.25; l.brk = up(l.lra, BRK)      # fire pumps: motor current of the NEC table; the breaker has no overload trip and holds the locked rotor current for ever (NEC 695.4(B), 695.6)
        n = 1 if l.need <= 420 else math.ceil(l.need/380); l.n = n; w = next(i for i, w in enumerate(WIRE) if w[1]*n >= l.need); f = lambda w: 100*SQ3*l.amps*(z_wire(WIRE[w][0], n, l.L).real*l.pf+z_wire(WIRE[w][0], n, l.L).imag*.5)/480; 
    for l in big:
        w = next(i for i, w in enumerate(WIRE) if w[1]*l.n >= l.need)
        while 100*SQ3*l.amps*(z_wire(WIRE[w][0], l.n, l.L).real*l.pf+z_wire(WIRE[w][0], l.n, l.L).imag*.5)/480 > VD_BRANCH and w < len(WIRE)-1: w += 1
        if own_pipe(l):                                                                                  # 15 % at most at the pump controller while the motor starts (NEC 695.7)
            dv_ = lambda w: 100*SQ3*SOFT*l.amps*((S[l.board].zsrc.real+z_wire(WIRE[w][0], l.n, l.L).real)*.35+(S[l.board].zsrc.imag+z_wire(WIRE[w][0], l.n, l.L).imag)*.94)/480
            while dv_(w) > 14.5 and w < len(WIRE)-1: w += 1
            l.start = dv_(w); l.direct = l.start*l.lra/(SOFT*l.amps)
        l.wire = WIRE[w][0]; l.vd = 100*SQ3*l.amps*(z_wire(l.wire, l.n, l.L).real*l.pf+z_wire(l.wire, l.n, l.L).imag*.5)/480+l.get('bus_vd', 0.); bw = CW[l.board.replace('USS', 'BW')] if l.tag.startswith('GL-') else None; l.ckt = (bw.tag, bw.halls.index(l.tag)+1) if bw else (l.board, len(S[l.board].feeds)+1); bw or S[l.board].feeds.append(l)
    for l in big:                                                                                       # fire pumps: a second feeder of the same size from the other side, to the transfer switch listed for fire pumps in the pump controller (NEC 695.3(D), 695.12)
        if not own_pipe(l): continue
        b = l.board[:-1]+opp(l.board[-1]); u = S[b]
        if l.get('fixed'): L2 = l.L
        elif l.z == u.z: L2 = L.reach(l.z, u.room, room(l.room))+8
        else: q = riser_point(u.group, u.side, l.z); L2 = L.dist(u.z, L.tap(u.z, u.room), L.near(u.z, q))+vert(u.z, l.z)+L.dist(l.z, L.near(l.z, q), L.tap(l.z, l.room))+25
        w = next(i for i, w in enumerate(WIRE) if w[1]*l.n >= l.need); dv_ = lambda w: 100*SQ3*SOFT*l.amps*((u.zsrc.real+z_wire(WIRE[w][0], l.n, L2).real)*.35+(u.zsrc.imag+z_wire(WIRE[w][0], l.n, L2).imag)*.94)/480
        while w < len(WIRE)-1 and (dv_(w) > 14.5 or 100*SQ3*l.amps*(z_wire(WIRE[w][0], l.n, L2).real*l.pf+z_wire(WIRE[w][0], l.n, L2).imag*.5)/480 > VD_BRANCH): w += 1
        l.alt = P(board=b, brk=l.brk, n=l.n, wire=WIRE[w][0], L=L2, start=dv_(w), vd=100*SQ3*l.amps*(z_wire(WIRE[w][0], l.n, L2).real*l.pf+z_wire(WIRE[w][0], l.n, L2).imag*.5)/480)
    return dict(C=C, LC=LC, BD=BD, side=side, loads=loads, Q=Q, TX=TX, U=U, S=S, W=W, DF=dfeed, MV=MV, SC=SC, notes=notes, have=sorted(have), big=big, CW=CW, nsd=nsd, CSD=CSD, grow=sum(l.kw*l.df for l in grow)*DIV, est=[q['tag'] for q in oth if q['src'] == 'est'])
@functools.lru_cache(None)
def far_way(z, a, b):
    """side B feeders to a board out on the ring go round the other way from side A, so that one fire cannot take both: (length, nodes)"""
    g = L.net(z).copy(); P0 = L.path_between(z, a, b)
    for e in zip(P0, P0[1:]): g[e[0]][e[1]]['w'] = 6*g[e[0]][e[1]]['length']
    p = L.nx.dijkstra_path(g, a, b, weight=lambda u, v, q: q.get('w', q['length'])); return sum(g[u][v]['length'] for u, v in zip(p, p[1:])), p
AREA = {'12': 150, '10': 190, '8': 320, '6': 430, '4': 560, '3': 650, '2': 760, '1': 1000, '1/0': 1180, '2/0': 1400, '3/0': 1650, '4/0': 1950, '250': 2350, '300': 2700, '350': 3050, '400': 3400, '500': 4100, '600': 5000}   # mm2 of a jacketed cable with three phase wires, neutral and bonding wire
TRAY = (.14, .075); FULL = .75; FILL = 2*4200.                   # two ladders 140 x 75, one over the other, on each side; mm2 of cable at most in both (NEC 392.22(A) pattern: 7.0 sq in for 6 in of width)
def lad(q):
    """width of the ladders of side A and side B on one piece of corridor: 140 each, or 190 and 90 where that evens out the fill, or 190 both (200 between them, with steel covers) where nothing else keeps to 75 %"""
    bw = q[4] if len(q) > 4 else ''; f = [60e3*(.5 if sd in bw else 1.) for sd in 'AB']; worst = lambda w: max(q[0]/w[0]/f[0], q[1]/w[1]/f[1]); b = min(((.14, .14), (.19, .09), (.09, .19)), key=lambda w: (round(max(worst(w), .5), 3), abs(w[0]-w[1]))); return b if worst(b) <= FULL else (.19, .19)
def cap(q): return tuple(w*60e3*(.5 if len(q) > 4 and sd in q[4] else 1.) for w, sd in zip(lad(q), 'AB'))      # where a trunk busway takes the lower half of a side there is one ladder, not two
def fill(q): return tuple(v/c for v, c in zip(q, cap(q)))
def lad_u(q): a, b = lad(q); return .70+a/2, 1.28-b/2
FAB = [('FAB-23-LT1', 'Lights, side A', 'A', 0., .9, 4, None), ('FAB-23-LT2', 'Lights, side B', 'B', 0., .9, 4, None), ('FAB-23-SO1', 'Benches and sockets A', 'A', 20., .5, 4, (13.4, 156.2)), ('FAB-23-SO2', 'Benches, plate library, sockets B', 'B', 20., .5, 4, (-12.6, 156.4)),
       ('FAB-23-GM1', 'Gantry mill', 'A', 150., .6, 4, (31.9, 168.8)), ('FAB-23-VL1', 'Vertical lathe', 'A', 110., .5, 4, (14.4, 186.2)), ('FAB-23-PT1', 'Metal printer', 'A', 60., .6, 4, (43.6, 162.)), ('FAB-23-WR1', 'Four welding robots of 30 kW', 'A', 120., .5, 4, (34.2, 185.8)),
       ('FAB-23-RM1', 'Rolling mill, drive with energy store', 'B', 400., .5, 4, (-40., 167.)), ('FAB-23-HP1', 'Press pump 1', 'B', 160., .4, 4, (-16.6, 170.6)), ('FAB-23-HP2', 'Press pump 2', 'B', 160., .4, 4, (-16.6, 173.2)),
       ('FAB-23-CR1', 'Crane 1, 40 t', 'A', 75., .5, 3, (12.5, 172.)), ('FAB-23-CR2', 'Crane 2, 40 t', 'B', 75., .5, 3, (-30.6, 160.)), ('FAB-23-CW1', 'Coolant pumps', 'A', 30., .8, 3, (9.3, 177.)), ('FAB-23-CW2', 'Furnace cooling pumps', 'B', 45., .8, 3, (-9.1, 177.))]      # fabrication hall: (tag, name, side, kW, demand factor, class, place). The machines stand where source/build_fab_hall.py has them; the powers are allowances after their size
FAB_BAYS = (7, 14); FAB = [(t, n, s, FAB_BAYS[0]*FAB_BAYS[1]*L.LUM['H2'][2]/2000 if kw == 0 else kw, *q) for t, n, s, kw, *q in FAB]; FAB_TX = 750; FURNACE = dict(tag='FAB-23-AF1', side='B', kw=2000., pf=.95, melt=25., kwh_t=500., at=(-40., 184.6)); FAB_WAY = (0., HL.FAB['way_y'])
def bays(rect, nx, ny, h, lamp='H2'):
    """high bays in a hall: places and the light kept up on the working plane, empty hall"""
    x0, y0, x1, y1 = rect; A = (x1-x0)*(y1-y0); p = [(x0+(i+.5)*(x1-x0)/nx, y0+(j+.5)*(y1-y0)/ny, i+j) for i in range(nx) for j in range(ny)]
    if rect[1] == HL.COLD['y0']: q = HL.VEH['lift']; p = [e for e in p if not (q[0] < e[0] < q[1] and q[2] < e[1] < q[3])]      # none in the shaft of the freight lift
    return p, len(p)*L.LUM[lamp][1]*L.cu(5*(h-.6-L.WORK)*((x1-x0)+(y1-y0))/A)*L.DARK*L.LLF/A
_c, _f, _h = HL.COLD, HL.FORE, HL.HEAT; _v = _c['vault']; HR = {'dock': (-_c['dock'], _c['y0'], _c['dock'], _c['yd']), 'store': (-_c['x'], _c['yd'], _c['x'], _c['y1']), 'vault': (_v[0], _v[2], _v[1], _v[3]), 'fore': (-_f['x'], _f['y0'], _f['x'], _f['y1']), 'hot': (_h['x0'], _h['fore'][0], _h['x1'], _h['fore'][1]), 'cold': (_h['x0'], _h['aft'][0], _h['x1'], _h['aft'][1])}
HB_ = {'dock': bays(HR['dock'], 11, 2, _c['z1']-_c['z0']), 'store': bays(HR['store'], 9, 5, _c['z1']-_c['z0']), 'vault': bays(HR['vault'], 4, 3, _c['z1']-_c['vz'], 'H1'), 'fore': bays(HR['fore'], 10, 2, _f['z1']-_f['z0']), 'hot': bays(HR['hot'], 5, 6, _h['z1']-_h['z0']), 'cold': bays(HR['cold'], 5, 5, _h['z1']-_h['z0'])}      # {part of a hall: (places, lux)}
lampkw = lambda k, sd: sum(L.LUM['H1' if k == 'vault' else 'H2'][2] for p in HB_[k][0] if p[2] % 2 == 'AB'.index(sd))/1000
GEN_LOSS = .03; FC_EFF = .55; TURB = 600.; HX_GEN = 16500.; HX_EFF = .29; HX = P(q=12400., cp=1.27, dt=220., rho=850.)      # helium and xenon, 1,500 K at the turbine; heat one set gives to its sodium loop, 452 to 672 K
HX.kgs = HX.q/HX.cp/HX.dt; HX.ls = 1000*HX.kgs/HX.rho; SODIUM = CE.SIGNAL
COLD29 = [('CSL-29-1', 'Cold store and dock: lights A', 'A', lampkw('dock', 'A')+lampkw('store', 'A'), .9, 4, None), ('CSL-29-2', 'Cold store and dock: lights B', 'B', lampkw('dock', 'B')+lampkw('store', 'B'), .9, 4, None), ('SVL-29-1', 'Seed vault: lights A', 'A', lampkw('vault', 'A'), .9, 4, None), ('SVL-29-2', 'Seed vault: lights B', 'B', lampkw('vault', 'B'), .9, 4, None),
          ('CSK-29-1', 'Stacker crane A', 'A', 30., .3, 4, (-14.6, 303.)), ('CSK-29-2', 'Stacker crane B', 'B', 30., .3, 4, (14.6, 303.)), ('CSK-29-3', 'Stacker crane C', 'A', 30., .3, 4, (29., 303.)), ('CSS-29-1', 'Truck charging and sockets A', 'A', 25., .5, 4, (46., 281.)), ('CSS-29-2', 'Truck charging and sockets B', 'B', 25., .5, 4, (-46., 281.))]      # (tag, name, side, kW, demand factor, class, place). Refrigeration racks, air coolers and door heaters are in loads_M.csv: REF, EVS, EVV, EVD, DHT
FORE29 = [('FSL-29-1', 'Fore stores: lights A', 'A', lampkw('fore', 'A'), .9, 4, None), ('FSL-29-2', 'Fore stores: lights B', 'B', lampkw('fore', 'B'), .9, 4, None), ('FSK-29-1', 'Overhead crane, 8 t', 'A', 18., .4, 4, (6., 164.)), ('FSS-29-1', 'Sockets and shelf drives A', 'A', 15., .5, 4, (40., 158.)), ('FSS-29-2', 'Sockets and shelf drives B', 'B', 15., .5, 4, (-40., 158.))]
HEX = [r for k, (q, nm) in enumerate(((1, 'starboard'), (-1, 'port'))) for r in (*[(f'HHF-23-{2*k+i+1}', f'Hall fan {2*k+i+1}, 8 m, {nm}', 'AB'[i], 22., .5, 3, (q*x, _h['aft'][0]+1.5)) for i, x in enumerate((54., 71.))],
       *[(f'HXL-23-{2*k+i+1}', f'Lights {sd}, {nm}', sd, lampkw('hot', sd)+lampkw('cold', sd), .9, 4, None) for i, sd in enumerate('AB')], (f'HXS-23-{k+1}', f'Sockets, desk, shutters, {nm}', 'AB'[k], 15., .5, 3, (q*70., -309.)))]
AUX = ('GOP-23-', 'GCP-23-', 'CCP-23-', 'FCU-32-A', 'FCU-32-B', 'HAU-32-', 'NAH-')      # helpers of the generator sets in loads_M.csv: oil, condenser water, cold oil, fan coils of the cells, air of the reactor hall, trace heating
def aux_rows():
    """rows of set M for the four sets, as HEX. Sums hold three full sets out of four; trace heating runs on the one loop that stands"""
    f = f'{SCH}/loads_M.csv'; o = []
    for q in csv.DictReader(open(f)) if os.path.exists(f) else ():
        if q['tag'].startswith(AUX): st = 'standby' in q['name'].lower(); o.append((q['tag'], q['name'], q['side'].strip()[:1], float(q['kw']), 0. if st else .25 if q['tag'].startswith('NAH-') else .75, 3, None))
    return o
BAY = ('SU-29-3', 'SU-29-4', 'SU-29-5', 'SU-29-6', 'LXF-29-', 'NCH-32-', 'NCHP-32-', 'NCWP-32-', 'HCWP-29-', 'LPM-', 'LPB-')      # sump pumps, units for lead dust and machines of the cold bays: chillers of the nacelle units with their pumps, condenser water pumps. They stand in the heat exchanger halls (set M, 31 December), so the transformers there feed them and not the boards of deck 6
def bay_rows():
    q_ = [(q['tag'], q['name'], q['side'].strip()[:1], float(q['kw'])) for f in 'MP' if os.path.exists(f'{SCH}/loads_{f}.csv') for q in csv.DictReader(open(f'{SCH}/loads_{f}.csv')) if q['tag'].startswith(BAY)]; t_ = {q[0] for q in q_}; q_ += [(t, n, sd, kw) for t, n, r, kw, c, sd in LATE31 if t.startswith(BAY) and t not in t_]
    return [(t, n, sd, kw, 0. if 'standby' in n.lower() else .1 if t[:2] == 'SU' else DF_MOTOR, 4, at_hall(t)[:2]) for t, n, sd, kw in q_]
def fc_change(s, hx):
    """kW that side s has less (hx: in the heat halls, else sodium pumps on substation R) when both sides are lost and the fuel cells feed. All four sets stand then: no pump, no hall air unit runs for them. Fed are the trace heating of all loops of the side and what one set needs to start again. Each side is counted with that set, because it may be on either"""
    if not hx: return CE.SNP_KW*(.75*sum(k[0] == s for k in CE.SETS)-1)
    r = [q for q in HEX if q[0].startswith(AUX) and q[2] == s]; one = max([sum(q[3] for q in r if q[4] and k in q[0] and not q[0].startswith(('NAH-', 'HAU-'))) for k in CE.SETS]); return sum(q[3]*q[4] for q in r)-sum(q[3] for q in r if q[0].startswith('NAH-') and not q[0].endswith('/2'))-one
NAC_ = [(f'NAH-C{k}/{n}', f'Heating of the sodium channel over the hull, {nm}, circuit {n}'+(', standby' if n == 2 else ''), 'AB'[(k == 'P') ^ (n == 2)], 37., .25 if n == 1 else 0., 3, None) for k, nm in (('S', 'starboard'), ('P', 'port')) for n in (1, 2)]      # M-259: four pipes, two circuits of 90 W/m on each, one is enough; 37 kW a side; only while a loop stands
HEX += aux_rows()+bay_rows()+NAC_; HX_TX = 500; HX_AT = {'A': (40., -341.), 'B': (-40., -341.)}                                          # one transformer in each hall
HALL_FEED = [(t, sum(q[3] for q in g if (q[2], q[5]) == (sd, cl)), cl, nm, sd, sum(q[3]*q[4] for q in g if (q[2], q[5]) == (sd, cl))/sum(q[3] for q in g if (q[2], q[5]) == (sd, cl)), False, 'C', Lx) for g, Lx, l_ in ((COLD29, 150., (('CLD-29-1', 'A', 4, 'Cold store: lights, cranes, charging A, allowance'), ('CLD-29-2', 'B', 4, 'Cold store: lights, cranes, charging B, allowance'))), (FORE29, 70., (('FSF-29-1', 'A', 4, 'Fore stores: lights, crane, sockets A, allowance'), ('FSF-29-2', 'B', 4, 'Fore stores: lights, sockets B, allowance')))) for t, sd, cl, nm in l_]      # feeders from the substations C on deck 24, down through its floor
VEH_KW = 110.                                                                                      # vehicle hold: 2 x 63 x 86 m and the road between, 11,000 m2 at 10 W/m2
CHARGE = {'rover': (4, 22.), 'buggy': (5, 7.), 'crawler': (2, 50.), 'loader': (3, 11.)}; CHARGE_DF = .4      # charging points for the vehicles that stand in the starboard hall, and the share the charge control lets run at once
CRIT_SIDE = {**dict.fromkeys('04 05 23H 24J'.split(), 'A'), **dict.fromkeys('03 03R 03RD 04R 04RD 05R 05RD 06 06R 06RD 07 08 09 10 11 12 13 23 23D 23E 23F 23G 23J 24 24D 24E 24F 24G 24H 35 36 38'.split(), 'B')}      # normal side of the critical boards as laid out in routes/E.json: fixed, so that small load changes move no feeder. A code that is missing goes to the lighter side
HALL_FP = dict(kw=72., x=51., y=209.); PDOOR_KW = .37; GATES = ('HD-23-5', 'HD-23-6'); HPD = dict(tag='HPD-38-1', kw=2000., kwh=7150., asked=5476.)      # hall fire pumps, four of about 5,340 l/min at 5.6 bar, and their place in the starboard gallery (F-213); motor of a power pressure door, 1/2 hp; pumps that empty a hangar bay: energy and power of sheet C (bay sheet). They run only while the arc furnace is off, on its feeder's share
REFUGE_KW, REFUGE_H = .15, 62.      # kW: small cooler that keeps the salt frozen 120 W and charger, M-265 (80 W in a refuge for 4, counted as 120), telephone, sensors, lamp inside and outside 30 W; hours the battery of 1 kWh carries fan, lamp and sensors, 16 W. The fan runs only with people inside
_p = HL.PLANT; _t = HL.TANK; ENP_LUX = 200.; ENP_LT = round((2*_p['hx']*(_p['y1']-_p['y0']))*ENP_LUX/(150*.75*.8*.9)/1000, 0)      # kW of light in one engine plant: 200 lux, 150 lm/W, three quarters of it on the working plane, .8 x .9 for age and dirt
def long_halls():
    """nacelle drives and spine cargo bays: lights and sockets, half on each side, and the cargo tram"""
    N, W = HL.NAC, HL.SPINE; k = lambda a, lux: round(a*lux/(150*.75*.8*.9)/1000, 1); ln_, lw = k(2*N['half']*(N['y1']-N['y0']), 100), k((W['x1']-W['x0'])*(W['y1']-W['y0']), 150); o = []
    for i, (sd, nm, x) in enumerate((('A', 'starboard', 1), ('B', 'port', -1))):
        o += [(f'NAC-32-LT{2*i+j+1}', q, ln_/2+5., 4, f'Nacelle drive, {nm}: lights and sockets {q}', (x*141.9, N['door_y'], 0.), f'HB-06R-{q}', .8) for j, q in enumerate('AB')]
        o += [(f'SPB-26-LT{2*i+j+1}', q, lw/2+5., 4, f'Spine cargo bays, {nm}: lights and sockets {q}', (x*W['x0'], W['slots'][5 if j else 2], 0.), f'HB-23-{q}', .8) for j, q in enumerate('AB')]+[(f'SPB-26-TR{i+1}', 'A', 30., 4, f'Cargo tram, {nm}', (x*W['x0'], W['slots'][5], 0.), 'HB-23-A', .3)]
    return o
NEW_HALLS = [r for no, nm, z in (('15', 'Upper engine plant', _p['up'][0]), ('35', 'Lower engine plant', _p['low'][0])) for i, sd in enumerate('AB') for r in ((f'ENP-{no}-LT{i+1}', sd, ENP_LT/2, 4, f'{nm}: lights and sockets {sd}', (0., -420., z), f'HB-06R-{sd}', .9), (f'ENP-{no}-AX{i+1}', sd, 45., 3, f'{nm}: oil pumps, valves, flywheel and turbine auxiliaries {sd}', (0., -420., z), f'HB-06R-{sd}', .6))]+[
             (f'DWT-22-{i+1}', sd, 30., 3, f'Drinking-water tank, {nm}: three pumps, ultraviolet, lights', (x*_t['x0'], _t['way_y'], 4.), f'HB-23-{sd}', .6) for i, (sd, nm, x) in enumerate((('A', 'starboard', 1), ('B', 'port', -1)))]       # (tag, side, kW, class, name, end of the feeder, board, demand factor)
NEW_HALLS += long_halls()+CE.loads(DIV)
NEW_HALLS += [(f'LDH-{sd}{i}', sd, 10., 1, f'Heating of both lead dump valves of pipe {i}, circuit {sd}, always on', (0., -344., -34.), f'LM-06R-{sd}', .275) for sd in 'AB' for i in (1, 2, 3, 4)]+[(f'LDB-{r}', sd, 1., 1, f'Charger of the battery of the magnets at the {o} lead dump valves, 24 kWh', (0., -344., 60.), f'LM-06R-{sd}', .5) for sd, r, o in (('A', 'U', 'upper'), ('B', 'L', 'lower'))]+[(f'LDO-{r}{i}', sd, 11., 3, f'Oil pump that shuts the {o} dump valve of pipe {i}, one of eight at a time, only after a test', (0., -344., -34.), f'HB-06R-{sd}', 0.) for sd, r, o in (('A', 'U', 'upper'), ('B', 'L', 'lower')) for i in (1, 2, 3, 4)]      # 3D CAD set, equipment/README: heaters 2 x 10 kW a valve, real loss 5.5 kW a pipe at 750 K, so 22 of 160 kW
NEW_HALLS += [(f'PSG-23-LE{i+1}', sd, w, 1, f'Passages through the deep walls of the aft halls, {nm}: emergency lamps, E-717', (e*19.6, -388., -48.), f'LS-06R-{sd}', 1.) for i, (sd, nm, e, w) in enumerate((('A', 'starboard', 1, .14), ('B', 'port', -1, .12)))]+[('RBT-23-1', 'A', 1.0, 3, 'Reactor hall: dock of the robot on the crane rail', (30., -307.75, 0.), 'HB-06R-A', .3)]+[(f'RSB-23-{k}', sd, .7, 3, f'Valve boxes of the aft radiators, {nm} loop: 64 sections, 128 valves, chargers of their batteries', (e*8.6, -262., 0.), f'HB-06R-{sd}', 1.) for k, sd, nm, e in (('S', 'A', 'starboard', 1), ('P', 'B', 'port', -1))]      # boxes: 10 W a section, assumed. 17 lamps of 15 W; robot: Captain, 31 December, 1 kW assumed; both and the pumps of LATE31 are taken off the allowance of the engine plants, ENG_KW
NEW_HALLS += [*[(f'PRH-32-LN{i+1}', sd, 8.4, 4, f'Propellant hall, {nm}: normal lights, off at 1.0 % hydrogen', (e*60., -262., 0.), f'HB-06R-{sd}', .9) for i, (sd, nm, e) in enumerate((('A', 'starboard', 1), ('B', 'port', -1)))], *[(f'PRH-32-SO{i+1}', sd, 10., 4, f'Propellant hall, {nm}: sockets and welding outlets, live only with a permit', (e*60., -262., 0.), f'HB-06R-{sd}', .1) for i, (sd, nm, e) in enumerate((('A', 'starboard', 1), ('B', 'port', -1)))],
              *[(f'PRH-32-LE{2*i+j+1}', sd, 1.9, 1, f'Propellant hall, {nm}: emergency lights and signs {sd}', (e*60., -262., 0.), f'LS-06R-{sd}', 1.) for i, (nm, e) in enumerate((('starboard', 1), ('port', -1))) for j, sd in enumerate('AB')],
              ('OXR-21-LN1', 'A', 4.0, 4, 'Oxygen room, upper: normal lights', (0., -289., 24.), 'HB-06R-A', .9), ('OXR-32-LN2', 'B', 4.8, 4, 'Oxygen room, lower: normal lights', (0., -289., -36.), 'HB-06R-B', .9), *[(f'OXR-21-LE{i+1}', sd, 1.4, 1, f'Oxygen rooms: emergency lights and signs {sd}', (0., -289., 8.), f'LS-06R-{sd}', 1.) for i, sd in enumerate('AB')],
              ('SHT-13-LN1', 'A', 1.1, 4, 'Shield tank, tunnel and dome: normal lights', (16.5, -350., 39.), 'HB-06R-A', .9), *[(f'SHT-13-LE{i+1}', sd, .25, 1, f'Shield tank, tunnel and dome: emergency lights and signs {sd}', (16.5, -350., 39.), f'LS-06R-{sd}', 1.) for i, sd in enumerate('AB')],
              ('CIS-35-LN1', 'A', 6.0, 4, 'Cistern: normal lights, live only with a permit', (19.6, -350., -48.), 'HB-06R-A', 0.), *[(f'CIS-35-LE{i+1}', sd, 2.8, 1, f'Cistern: emergency lights and signs {sd}, live only with a permit', (19.6, -350., -48.), f'LS-06R-{sd}', 0.) for i, sd in enumerate('AB')]]
NEW_HALLS += [(f'{t}-{d}-{k}{i+1}', sd, round(w/2, 3), 1, f'{nm}: {ds} {sd}', p, f'LS-06R-{sd}', 1.) for t, d, nm, p, le, sg in (('JMP', 23, 'Jump drive hall', (0., -226., 0.), 2.6, 1.2), ('ENS', 26, 'Energy hall, starboard', (155., -125., -12.), .9, .6), ('ENP', 26, 'Energy hall, port', (-155., -125., -12.), .9, .6)) for k, w, ds in (('LE', le, 'emergency lights and signs'), ('SG', sg, 'lock, count of people, cameras, radio, control of the switch rooms')) for i, sd in enumerate('AB')]      # kW as elec_jump.SHIP without the supplies of set F, they are in loads_F.csv
def cool_side(q): return 'B' if q['tag'].split('-')[2][0] == 'P' else 'A'      # each heat hall feeds its own machines; those of the oxygen rooms stand to starboard
def cool_run(q, rows):
    """kW a cooling machine takes in service: its share of the running load of its hall; the pumps run at 90 %"""
    h = q['tag'].split('-')[2][0]; return q['kw']*(.9 if q['tag'][1:3] == 'WP' else COOL_RUN[h]/sum(o['kw'] for o in rows if o['tag'][1:3] == 'HC' and o['tag'].split('-')[2][0] == h))
COOL_RUN = {'S': 741., 'P': 594., 'U': 37., 'L': 98.}; COOL_TX = 1500; COOL_AT = {'A': (68., -382.), 'B': (-68., -382.)}      # kW the compressors of each hall take in service (sheet M-238); one transformer in the cold bay of each heat hall, beside the compressors
FREIGHT = dict(kg=20000, v=.25)                                                                    # freight lift between decks 29 and 23: a loaded crawler; the counterweight takes the platform and half the load
CRIT_B = {'13'}      # here the critical board stands with side B, or the ladders of its corridor are too full
SHAFT_A = (8., -304.2)      # 13.8 kV shaft of side A: from the floor of MSG-A on deck 6 straight down to deck 23, in the gap of 1.1 m between the shield tank and the wall OW1 of the upper oxygen room, not inside that wall; 31 m from the aft riser, where side B goes down
SPINE_Y = 157.9            # cable B leaves the cargo bay here, behind the corridor of deck 23 that runs across the ship at y 160
def far_from(z, a, b, avoid, near=10.):
    """shortest way that keeps off the edges in `avoid`: metres within `near` of them count ten times"""
    g = L.net(z); T_ = unary_union([LineString(e) for e in avoid]) if avoid else None; w = {}
    for u, v, q in g.edges(data=True): s = LineString([u, v]); w[u, v] = w[v, u] = q['length']+(9*s.intersection(T_.buffer(near)).length if T_ is not None else 0)
    return L.nx.dijkstra_path(g, a, b, weight=lambda u, v, q: w[u, v])
@functools.lru_cache(None)
def mv_path(k, s):
    """way of a 13.8 kV cable on deck 23: spine (from the aft end), riser (from the bow board), EPU, FAB"""
    A = lambda *q: [e for k_ in q for e in pairs(mv_path(k_, 'A'))] if s == 'B' else []; o = over(TSG[s])
    if k == 'spine': return L.path_between(0, L.near(0, SHAFT_A), o) if s == 'A' else far_from(0, L.near(0, (0., 160.)), o, [])
    if k == 'riser': return far_from(0, o, L.near(0, RISER[s]), A('spine', 'riser'))
    if k == 'EPU': return far_from(0, over(EPU[s]), o, A('spine', 'riser'))
    return L.path_between(0, o, L.near(0, FAB_WAY))
plen = lambda z, p: sum(L.net(z)[a][b]['length'] for a, b in zip(p, p[1:]))
def over(rid): return L.near(0, room(rid).fp.centroid.coords[0])                                    # the point of the corridors of deck 23 next above a room of deck 24
def mv_ways():
    """13.8 kV in the corridors: {(deck height, edge): 'A', 'B' or 'AB'}"""
    out = collections.defaultdict(str)
    def go(s, z, a, b):
        p = L.path_between(z, a, b)
        for e in zip(p, p[1:]):
            k = (z, tuple(sorted(e)))
            if s not in out[k]: out[k] += s
    def put(s, z, p):
        for e in pairs(p):
            if s not in out[z, e]: out[z, e] += s
    go('B', 68, L.tap(68, MSG['B']), L.near(68, RISER['R']))
    for s in 'AB': [put(s, 0, mv_path(k, s)) for k in ('spine', 'riser', 'EPU', 'FAB')]; go(s, 40, L.near(40, RISER[s]), L.tap(40, SUB['L'][s]))
    go('A', 68, L.near(68, RISER['A']), L.tap(68, SUB['U']['A'])); go('B', 64, L.near(64, RISER['B']), L.near(64, RISER['A'])); go('B', 68, L.near(68, RISER['A']), L.tap(68, SUB['U']['B'])); go('A', 0, over(TSG['A']), over(TSG['B'])); return {k: ''.join(sorted(v)) for k, v in out.items()}
def mv_near(near=10.):
    """metres of the main 13.8 kV cables of side A on the corridors of deck 23 that have side B within `near`: [(length, what)]. The feeders of the fabrication hall and the tie are not main cables"""
    bay = LineString([(SPINE_X, RISER['R'][1]), (SPINE_X, 160.), mv_path('spine', 'B')[1]]); B_ = unary_union([bay, *[LineString(e) for k in ('spine', 'riser', 'EPU') for e in pairs(mv_path(k, 'B')) if (0., 160.) not in [tuple(round(v, 1) for v in n) for n in e]]]); o = []
    for k in ('spine', 'riser', 'EPU'): g = unary_union([LineString(e) for e in pairs(mv_path(k, 'A'))]); o.append((g.intersection(B_.buffer(near)).length, k, g.distance(B_)))
    return o
SPINE_X = -4.6                                                                                     # 13.8 kV cable B runs beside the spine, 1.9 m outside its wall: in the port cargo bays under the gallery of deck 23, out of reach of people and of the tram
BAY_Y = (HL.SPINE['y0']-1.2, HL.SPINE['y1']+1.2); BAY_Z = -1.2                                       # there it changes its level, outside the end walls of the bays; its height under the gallery. Through the jump drive hall: elec_tube
def in_spine(z, e): return z == 0 and max(e[0][1], e[1][1]) < 146.5 and min(e[0][1], e[1][1]) > -268.5
def adjoin(a, b): return Z(a) == Z(b) and room(a).fp.distance(room(b).fp) < .8       # rooms with one wall between them: cables go through the wall, not by the corridor
def sleeve(r1):
    """a board room on deck 23 that stands over an Electrical room of deck 24: the feeder goes up through a fire-stopped sleeve there and not by riser A. Returns that room of deck 24, or None"""
    if Z(r1) != 0: return None
    c = room(r1).fp.centroid; q = [r for r in DK[-4].rooms if r.type == 'Electrical room' and r.fp.centroid.distance(c) < 14]
    return min(q, key=lambda r: r.fp.centroid.distance(c)).id if q else None
def room_c(c): e = c['elec']; return e['B'] if c['code'] in CRIT_B else max(e['A'], e['B'], key=lambda r: room(r).fp.area)      # where the critical board stands: in the larger of two rooms
def base_tag(t): return 'BK-32' if t.startswith('BK-32-') else t[:-1].rstrip('-')      # BP-13-2B -> BP-13-2, CRAH-05TC06-2 -> CRAH-05TC06
def own_pipe(l): return l.tag.startswith(('FP-', 'MP-', 'SBP-'))      # fire and mist pumps: each feeder in a steel conduit of its own between the ladders, no other cable with it (NEC 695.6 pattern)
OWN_DUCT = ('UB-04R', 'CB-24F-C1')                                                               # feeders in steel conduits of their own, one for each side: the ladder of their corridor would be over 80 % full
def fire_ways(M):
    """{tag: [(deck height, edges)]} of those conduits"""
    out = {}
    for l in M['big']:
        for bd_ in (l.board, l.alt.board) if own_pipe(l) and not l.get('fixed') else ():             # both feeders, each from its own side
          r0, r1 = M['S'][bd_].room, l.room; z0, z1 = Z(r0), Z(r1); v = RISER['R'] if room(r0).fp.centroid.y < 0 else RISER[bd_[-1]]
          out[f'{l.tag}-{bd_[-1]}'] = [(z0, pairs(L.path_between(z0, L.tap(z0, r0), L.tap(z0, r1))))] if z0 == z1 else [(z, pairs(L.path_between(z, L.tap(z, r), L.near(z, v)))) for z, r in ((z0, r0), (z1, r1))]
    for g, u in M['U'].items():
        if g == 'M': continue
        z = Z(u.rooms['A']); [out.__setitem__(f'UT-{g}-{s}', [(z, sorted({e for n_ in [L.near(z, ups_riser(g, s)), *(L.tap(z, M['Q'][t].room) for t in u.boards if M['Q'][t].z == z and not adjoin(u.rooms[s], M['Q'][t].room))] for e in pairs(L.path_between(z, L.tap(z, u.rooms[s]), n_))}))]) for s in 'AB']; [out.__setitem__(f'{t}-{s}', [(M['Q'][t].z, pairs(L.path_between(M['Q'][t].z, ups_up(M['Q'][t], s), L.tap(M['Q'][t].z, M['Q'][t].room))))]) for t in u.boards if ups_up(M['Q'][t]) for s in 'AB']
    for s in 'AB': out[f'UT-M-{s}'] = [(-4, sorted(M['U']['M'].trunk[s].edges))]
    for t in OWN_DUCT:
        z = M['Q'][t].z; to = L.tap(z, M['Q'][t].room)
        for g, u in M['U'].items():
            if t in u.boards: [out.__setitem__(f'{t}-{s}', [(z, pairs(L.path_between(z, L.near(z, ups_riser(g, s)), to)))]) for s in 'AB']
        for p in M['Q'].values(): [out.__setitem__(f"{t}-{p.side if p.side in ('A', 'B') else 'A'}", [(z, pairs(L.path_between(z, L.tap(z, p.room), to)))]) for c in p.circuits if c.sub == t and p.z == z]
    return out
def next_door(a, b): return a == b or adjoin(a, b) or math.dist(L.tap(Z(a), a), L.tap(Z(b), b)) < 3.
def pairs(p): return [tuple(sorted(e)) for e in zip(p, p[1:])]
def bus_edges(M):
    """where a busway takes the lower half of a side: {(deck height, edge): 'A', 'B' or 'AB'}"""
    out = collections.defaultdict(str); add = lambda z, e, s: s in out[z, e] or out.__setitem__((z, e), ''.join(sorted(out[z, e]+s)))
    for c in M['CW'].values(): [add(c.z, e, c.side) for e in c.edges]
    for b in M['BD'].values(): [add(b.z, e, b.side) for e in b.edges]
    for w in M['W'].values(): [add(w.base, e, w.tag[-1]) for e in riser_way(M, w)]
    return dict(out)
def riser_way(M, w):
    """the level piece of a riser busway, from its substation to the riser"""
    z = w.base; s = w.tag[-1]; q = RISER['R'] if w.tag[3] == 'R' else RISER['A'] if w.tag[3] == 'U' or s == 'A' else RISER['B']; return pairs(L.path_between(z, L.tap(z, SUB[w.tag[3]][s]), L.near(z, q)))
TUBES = ' Steel tubes of their own, off the ladders: both supplies of every fire alarm panel, valves FV-22 and filter pumps WFP of the hall fire mains, door magnets and heaters of the relief valves at deck 6 aft, four small lead pumps LMP, racks of deck 5 aft.'
def fill_say(M):
    """one true sentence on the fullest ladder"""
    q = [(fill(v), z, math.dist(*e)) for z, E in M['tray'].items() for e, v in E.items()]; g = lambda v: max(v) if isinstance(v, (tuple, list)) else v; o = [(g(a), z, l) for a, z, l in q if g(a) > .75]
    return 'No ladder is over 75 % full.'+TUBES if not o else f"The aim is 75 % at most. {len(o)} piece{'s' if len(o) > 1 else ''}, {sum(l for *_, l in o):.0f} m on deck {', '.join(sorted({str(DK[z].no) for _, z, _ in o}))}, reach{'es' if len(o) == 1 else ''} {100*max(o)[0]:.0f} %. NEC allows 100 %. Chargers RCC and refuges at deck 6: steel tubes of their own."+TUBES
OWN_TUBE = ('RCC-', 'RFG-06R', 'SHP-', 'RSB-', 'DR-DISH3', 'RF-DISH3', 'LDH-', 'LDB-', 'LDO-', 'FV-', 'WFP-', 'FACP-')      # valves of the hall fire mains and pumps of the wet smoke filters, set F: steel tubes from the boards of deck 6 aft, one group for each side, so that the ladders of deck 6 keep to the 75 % of the basis      # steel tubes from the board (also for the heat pump of the shield tank and the valve boxes of the aft radiators, outside the hull) to the dish under the jump hall, T-706, and mineral insulated cables to the dump valves of the lead, E-718: not on the ladders. FACP: both supplies of every fire alarm panel, each in a steel tube of its own
TUBE_AT = {'LS-06R-A': ('PDM-',), 'LS-06R-B': ('PDM-',), 'LM-06R-A': ('SRV-',), 'LM-06R-B': ('SRV-',), 'HL-06RD-5': ('LMP-',), 'DU-05R': ('RK-',)}      # groups in a steel tube or a closed steel duct of their own beside the ladder, where a riser busway leaves one ladder of 190 a side: door magnets and heaters of the relief valves SRV of deck 6 aft, pumps LMP of the closet board HL-06RD-5, racks of deck 5 aft
def trays(M):
    """cable area on every corridor edge, side A and side B: {deck height: {(node, node): [A, B, circuits A, circuits B, sides with a busway]}}. One-phase circuits share a cable three by three. Cables of three-phase motors have no neutral: 15 % less area. Boards with two supplies lay their circuits on the emptier side"""
    out = {z: {} for z in DK}; Q = M['Q']; bw = bus_edges(M); mv = mv_ways()
    def cell(z, e):
        if e not in out[z]:
            q = out[z][e] = [0., 0., 0, 0]; b = ''.join(sorted({*bw.get((z, e), ''), *('' if z == 0 and max(e[0][1], e[1][1]) < 142 else mv.get((z, e), ''))})); b and q.append(b)
        return out[z][e]
    def put(z, path, s, a, n=1):
        for e in pairs(path): q = cell(z, e); q['AB'.index(s)] += a; q[2+'AB'.index(s)] += n
    def runs(p):
        z = Z(p.room); g0 = L.tap(z, p.room); tot = collections.Counter(); num = collections.Counter()
        for c in p.circuits:
            if c.get('tap') or c.sub in OWN_DUCT or c.loads and (c.loads[0].tag or '').startswith((*OWN_TUBE, *TUBE_AT.get(p.tag, ()))): continue
            if p.kind == 'AX' and c.loads and Z(c.loads[0].room) == 0: put(0, L.path_between(0, over(p.room), L.tap(0, c.loads[0].room)), p.side, AREA[c.wire]*c.n); continue      # ammonia pumps: up through the floor at the fuel cell room, then along deck 23
            E = set(); a = AREA[c.wire]*c.n*((.85 if c.loads and all(l.motor for l in c.loads) else 1.) if c.ph == 3 else .38); up_ = []
            for rid in [Q[c.sub].room] if c.sub else [l.room for l in c.loads if l.room]:
                if p.get('loc') and c.loads and next_door(p.room, rid) or c.sub and adjoin(p.room, rid): continue                          # through the ceiling, or straight across the corridor
                if Z(rid) == z and z != -60: up_.append(L.tap(z, rid))
                elif z != -60: up_.append(L.near(z, RISER['R'] if room(p.room).fp.centroid.y < 0 else RISER['A'] if min(z, Z(rid)) > -40 else RISER['C']))
            if any(l.get('via') for l in c.loads) and z != -60: up_ += [L.near(z, l.via) for l in c.loads if l.get('via')]      # to the riser, and on from there on the other deck
            elif c.kind in ('clight', 'csocket', 'slight', 'exit') and z != -60:
                far = [n for n in L.net(z) if L._dist(z, g0)[0].get(n, 1e9) <= c.L-6.5]; up_ += [max(far, key=lambda n: L._dist(z, g0)[0][n])] if far else []
            if c.kind == 'feeder' and Q[c.sub].side == 'B' and Z(Q[c.sub].room) == z and not Q[c.sub].get('loc'): E |= set(pairs(far_way(z, g0, L.tap(z, Q[c.sub].room))[1])); up_ = []
            for n in up_: E |= set(pairs(L.path_between(z, g0, n)))
            for e in E: tot[e] += a; num[e] += 1
        return z, tot, num
    def way(r0, r1, s, a):                                                                              # feeders from the substations, the UPS and to the large motors
        if r0 == r1 or adjoin(r0, r1): return
        z0, z1 = Z(r0), Z(r1); z1 = -52 if z1 == -60 else z1; aft = room(r0).fp.centroid.y < 0; t1 = L.tap(z1, r1) if Z(r1) != -60 else L.near(-52, RISER['C'])
        if z0 == z1: put(z0, L.path_between(z0, L.tap(z0, r0), t1), s, a); return
        if z0 == -4 and z1 == 0: n, m, _ = up24(r1); put(-4, L.path_between(-4, L.tap(-4, r0), n), s, a); put(0, L.path_between(0, m, t1), s, a); return
        v = RISER['R'] if aft else RISER['C'] if min(z0, z1) < -40 else RISER[s]
        if not aft and z1 > 64 and s == 'B': v = RISER['A']
        if z0 != 88: put(z0, L.path_between(z0, L.tap(z0, r0), L.near(z0, v)), s, a)
        if z1 != 88: put(z1, L.path_between(z1, L.near(z1, v), t1), s, a)
    def tail_(rid, s, a):                                                                              # from the trunk of deck 24 to a board on another deck
        z = Z(rid); q = RISER['C'] if z < -40 else RISER[s]
        if z == 0: put(0, L.path_between(0, up24(rid)[1], L.tap(0, rid)), s, a)
        elif z not in (-4, -60): put(z, L.path_between(z, L.near(z, q), L.tap(z, rid)), s, a)
    for t, x in M['DF'].items():
        s = x.uss[-1]; p = Q[t]
        if 'bd' in x: continue
        a = AREA[x.wire]*x.n
        if x.uss[4] in 'MC': tail_(p.room, s, a)
        else: v = RISER['R'] if x.uss[4] == 'R' else RISER['A'] if x.uss[4] == 'U' or s == 'A' else RISER['B']; put(p.z, L.path_between(p.z, L.near(p.z, v), L.tap(p.z, p.room)), s, a)
    for g, u in M['U'].items():
        if g == 'M':
            [tail_(Q[t].room, s, AREA[Q[t].feed.wire]) for s in 'AB' for t in u.boards]                 # the trunk cables of the UPS lie in steel conduits of their own
            continue
        z0 = Z(u.rooms['A'])
        for t in u.boards:
            p = Q[t]
            if ups_up(p) or t in OWN_DUCT: continue
            for s in 'AB': a = AREA[p.feed.wire]*p.feed.n; p.z == z0 or put(p.z, L.path_between(p.z, ups_up(p, s) or L.near(p.z, ups_riser(g, s)), L.tap(p.z, p.room)), s, a)
    for l in M['big']:
        if not l.tag.startswith('GL-') and not l.get('under') and not l.get('fixed') and not own_pipe(l): way(M['S'][l.board].room, l.room, l.board[-1], AREA[l.wire]*l.n)
    free = []; now = {}
    def worst(s):
        m = [0.]
        for e, a in now['tot'].items(): q = list(cell(now['z'], e)); q['AB'.index(s)] += a; m.append(max(fill(q)))
        return round(max(m), 3), sum(sorted(m)[-5:])
    for t, p in Q.items():
        r_ = runs(p); s = p.side if p.side in ('A', 'B') else None
        if s: p.tray = s; z, tot, num = r_; [put(z, e, s, a, num[e]) for e, a in tot.items()]
        else: free.append((-max(r_[1].values(), default=0), t, r_))
    for _, t, (z, tot, num) in sorted(free, key=lambda q: q[:2]):
        p = Q[t]; now.update(z=z, tot=tot); p.tray = min('AB', key=worst); [put(z, e, p.tray, a, num[e]) for e, a in tot.items()]
    def cost(s):                                                                                       # what counts is the fuller side of every piece on the way, the fullest pieces most
        o = 0.
        for e, a in now['tot'].items(): q = list(cell(now['z'], e)); q['AB'.index(s)] += a; o += max(fill(q))**12
        return o
    for _ in range(6):                                                                                 # and again with all of them in place
        for _, t, (z, tot, num) in free:
            p = Q[t]; now.update(z=z, tot=tot)
            for e, a in tot.items(): q = cell(z, e); i = 'AB'.index(p.tray); q[i] -= a; q[2+i] -= num[e]
            w = {s: cost(s) for s in 'AB'}; p.tray = min('AB', key=w.get); [put(z, e, p.tray, a, num[e]) for e, a in tot.items()]
    return out
def _desc(q):
    k = q[0].kind; ids = [l.room for l in q]
    if len(q) > 1 and k in ('clight', 'slight', 'exit'):
        if q[0].desc.startswith('Stairs '): a = q[0].desc.split(' levels ')[0].rsplit(' ', 1)[0]; return f"{a} {sum(l['items'] for l in q)} levels"+(f" between decks {min(int(l.desc.split()[-1]) for l in q)} and {max(int(l.desc.split()[-1]) for l in q)}" if len({l.desc for l in q}) > 1 else '')
        n = {'clight': 'corridor', 'slight': 'stair', 'exit': 'exit'}; w = [n[k_] for k_ in ('clight', 'slight', 'exit') if any(l.kind == k_ for l in q)]; d = sorted({l.desc.split(' deck ')[-1] for l in q}); return (', '.join(w[:-1])+' and '+w[-1] if len(w) > 1 else w[0]).capitalize()+f" lights deck{'s' if len(d) > 1 else ''} {' '.join(d)}" if w != ['exit'] else f'Exit signs deck {d[0]}'
    if len(q) > 1 and k == 'motor': k = 'fan'
    if k in ('light', 'socket', 'em', 'fan') and ids[0]: s = {'light': 'Lights', 'socket': 'Sockets', 'em': 'Emergency lights', 'fan': 'Fan coils' if 'coil' in q[0].desc.lower() else 'Small fans and motors'}[k]; short = sorted(set(ids)); p = short[0][:2]; return f'{s} '+' '.join([short[0]]+[i[2:] if i[:2] == p else i for i in short[1:]])
    return (f'{q[0].tag} ' if q[0].tag else '')+q[0].desc+(f' ({ids[0]})' if ids[0] and k != 'motor' and ids[0] not in (q[0].tag or '') and (q[0].get('place') != 'aft halls' or q[0].tag[:2] == 'GA') else '')
if __name__ == '__main__':
    import time; t = time.time(); M = model(); print('%.0f s' % (time.time()-t)); Q = M['Q']
    print([(c['code'], len(c['rooms']), c['elec'], c['tele']) for c in M['C']]); print(len(Q), 'panels', len(M['TX']), 'transformers', sum(len(p.circuits) for p in Q.values()), 'circuits'); print('worst total drop', max((p.vdf+c.vd, t, c.no, c.desc, c.wire, round(c.L)) for t, p in Q.items() for c in p.circuits if c.kind not in ('tx', 'feeder', 'alt'))); print('feeders', sorted([(round(p.vdf, 2), t) for t, p in Q.items()])[-5:]); print('unbal', sorted([(round(p.unbal, 2), t, round(p.kva, 1)) for t, p in Q.items()])[-8:])
    for n, u in M['S'].items(): print(n, u.rating, 'kVA normal %.0f lost %.0f shed %.0f isc %.1f aic %s' % (u.kva, u.lost_kva, u.shed, u.isc, u.aic))
    for n, u in M['U'].items(): print('UPS', n, {k: v for k, v in u.items() if k != 'boards'})
    for n, u in M['W'].items(): print(n, u)
    print(M['MV']); print(M['SC']); print(collections.Counter(c.wire for p in Q.values() for c in p.circuits)); print('big', [(l.tag, l.kw, l.board, l.wire, round(l.L)) for l in M['big']]); print(M['notes'][:20], len(M['notes']))
    print('tray', sorted([(round(max(q[:2])), DK[z].no, q[2:]) for z, E in M['tray'].items() for e, q in E.items()])[-12:])
    for z, E in M['tray'].items(): print(DK[z].no, [round(max([q[i] for q in E.values()] or [0])) for i in (0, 1)], end=' ')
    for n in ('HB-08-A', 'DB-08-A', 'LS-08', 'CB-08'): p = Q.get(n); p and print(n, p.poles, p.used, p.main, round(p.kva), round(p.isc, 1), p.aic, [(c.no, c.desc[:40], c.brk, c.wire, round(c.va), round(c.L), round(c.vd, 2)) for c in p.circuits])
