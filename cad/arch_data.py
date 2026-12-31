"""Architectural data every A sheet reads: doors, wall types, finishes, windows, stairs, ways out. One source, so plans and schedules agree."""
import json, math, os, pickle, hashlib, functools, numpy as np, networkx as nx, basis as B, geom as G
from collections import Counter, defaultdict
from shapely.prepared import prep
from geom import *
from sheet import DK, HERE, LOBBIES, load, deck_sheets
# ---- stairs: geom reads CORES of source/corridors.py itself and turns the shaft and the door of Q. Here only their letters
MODEL = G._cores(); TURN = G.TURN
STAIRS = {n: c.get('label', 'STAIRS R').split()[1] for n, c in MODEL.items()}          # letters as on the walls of the model; it has none for the stairs at the aft lift lobby: R is ours
ROOMS = lambda: [r for z in sorted(DK, reverse=True) for r in DK[z].rooms]
people = lambda r: int(B.TYPES[r.type]['people'])
# ---- walls. Layers from one face to the other: (what, mm, kg/m3, W/mK)
PANEL = ('Faced calcium silicate panel', 20, 900, .20); STUD = ('Steel stud and air space', None, 25, None)
WALLS = {
 'W1': dict(name='Party wall between rooms', rate=0, mm=300, layers=[PANEL, ('Mineral wool', 50, 60, .037), ('Air space, 70 mm studs both sides, not touching', 160, 5, None), ('Mineral wool', 50, 60, .037), PANEL]),
 'W2': dict(name='Corridor wall and plant room wall', rate=B.FIRE_WALL['corridor'], mm=300, layers=[PANEL, ('Mineral wool between and over the stiffeners', 110, 100, .037), ('Steel plate LB1, S355', 8, 7850, 50.), ('Services space on the room side, door pocket', 142, 5, None), PANEL]),
 'W3': dict(name='Riser, stair, lift and electrical room wall', rate=B.FIRE_WALL['riser'], mm=300, layers=[PANEL, ('High temperature wool', 80, 128, .040), ('Steel plate, S355', 8, 7850, 50.), ('High temperature wool', 80, 128, .040), ('Services space, stiffeners reach 30 into it. No door pocket', 92, 5, None), PANEL]),
 'W4': dict(name='Storm shelter wall', rate=B.FIRE_WALL['corridor'], mm=300, layers=[PANEL, ('Mineral wool', 60, 100, .037), ('Steel plate LB1, S355', 8, 7850, 50.), ('Borated polyethylene, stiffeners inside', 188, 1000, .40), ('Lining', 24, 700, .15)]),
 'PB1': dict(name='Pressure bulkhead, deck to deck', rate=B.FIRE_WALL['riser'], mm=400, layers=[PANEL, ('Pressure plate HP25, S690QL', 25, 7850, 50.), ('Frames F1 at 1.60 m, 320 deep, filled with 200 of high temperature wool', 320, 80, .055), ('Allowance for building', 15, None, None), PANEL]),
 'W5': dict(name='Thin partition inside a room', rate=0, mm=80, layers=[('Panel', 12, 900, .20), ('Mineral wool in studs', 56, 40, .037), ('Panel', 12, 900, .20)]),
 'H1F': dict(name='Hull wall of a 2 h room', rate=B.FIRE_WALL['riser'], mm=600, layers=[('Debris shield, aluminium', 6, 2700, 160.), ('Gap with blanket insulation, open to space', 94, 40, .010), ('Pressure plate HP25, S690QL', 25, 7850, 50.), ('Frame F1 zone, 320 deep. Air', 320, None, None), ('High temperature wool 2 x 45, joints staggered, vapour barrier', 90, 128, .040), ('Allowance for building', 25, None, None), ('Faced calcium silicate panel, two layers', 40, 900, .20)]),
 'H1': dict(name='Hull wall, inside lining', rate=0, mm=600, layers=[('Debris shield, aluminium', 6, 2700, 160.), ('Gap with blanket insulation, open to space', 94, 40, .010), ('Pressure plate HP25, S690QL', 25, 7850, 50.), ('Frame F1 zone, 320 deep. Air', 320, None, None), ('Aerogel insulation and vapour barrier', 90, 100, .016), ('Allowance for building', 40, None, None), ('Lining panel on clips', 25, 700, .15)])}
for k, w in WALLS.items(): assert sum(l[1] for l in w['layers']) == w['mm'], (k, sum(l[1] for l in w['layers']))
# steel of S-002 section 7 inside the walls: name, plate, depth of the stiffeners (webs and flange), mm
STEEL = {'LB1': (8, 110), 'LB2': (10, 132), 'PW1': (14, 132)}
def steel_fit():
    """[(wall, decks, steel, build-up, what is left, mm left, mm needed)]. The plan gives every wall 300; nothing moves"""
    out = []; T = 300
    for k, dk, st in (('W1', '3 to 13', 'PW1'), ('W2', 'others', 'LB1'), ('W2', '9 to 13', 'LB2'), ('W3', 'others', 'LB1'), ('W3', '9 to 13', 'LB2'), ('W4', 'others', 'LB1'), ('W4', '9 to 13', 'LB2')):
        p, s = STEEL[st]
        if k == 'W1': out.append((k, dk, st, '20 panel + 50 wool with studs of 50, both sides', 'play beside the steel', T-2*(20+50)-p-s, 10))
        if k == 'W2': out.append((k, dk, st, f'20 panel + {s} stiffeners in wool + {p} plate + 20 panel', 'door pocket', T-40-p-s, 110))
        if k == 'W3': out.append((k, dk, st, f'20 panel + 80 wool + {p} plate + {s} stiffeners + 20 panel', 'free for services', T-40-80-p-s, 25))
        if k == 'W4': out.append((k, dk, st, f'20 panel + 60 wool + {p} plate + 24 lining', 'polyethylene, stiffeners inside', T-20-60-24-p, 180))
    return out
mass = lambda k: sum(l[1]/1000*l[2] for l in WALLS[k]['layers'] if l[2])
def u_value(k): return 1/(.13+.13*(not k.startswith('H1'))+sum(l[1]/1000/l[3] for l in WALLS[k]['layers'] if l[3])+.18*sum(l[3] is None for l in WALLS[k]['layers']))
TWO_H = {'Electrical room', 'Power room', 'Wet riser', 'Power riser', 'Data riser', 'Aft riser', 'Telecom room', 'Computer room', 'Switchgear room', 'Battery room'}
def wall_type(t): return 'W3' if t in TWO_H else 'W4' if t == 'Storm shelter' else 'W2'
SPIKE = .95                          # m from the inside face of the last room or corridor to the outside of the hull wall, corner included. Anything further is a mitre that ran away
@functools.lru_cache(None)
def spikes(z):
    """sharp points that the plate of the plan throws out through the hull at pointed corners. They are cut off before anything is drawn"""
    d = DK[z]; o = d.plate.difference(d.space.buffer(SPIKE)); e = unary_union([Polygon(p.exterior).exterior for p in polys(d.plate)]).buffer(.02); return unary_union([p.buffer(.01) for p in polys(o) if p.area > .02 and p.intersects(e)]) if z != -60 else Polygon()
def cuts():
    """{room: [boxes]}: what stairs T, A and D take out of a room, 'cut' in deck_plan.json. geom.py cuts it out of the floor too since 507519b, here the walls round it follow"""
    return {r['id']: [box(*c) for c in r['cut']] for r in json.load(open(f'{G.SRC}/deck_plan.json'))['rooms'] if r.get('cut')}
SHUT = (-383.33, -381.73)
def trim():
    """cut the spikes off the plates and the stair shafts out of the rooms. Called once after load(), in memory only"""
    CU = cuts()
    for z, d in DK.items():
        if getattr(d, 'trimmed', False): continue
        if z == 80:          # two windows a side go under the sodium channels, A-268
            for r in d.rooms: r.wins_shut = [w for w in r.wins if any(abs(w[1]-y) < .02 for y in SHUT)]; w_ = r.wins_shut; r.wins = [w for w in r.wins if not any(w is q for q in w_)]; d.glaz = [g for g in d.glaz if not any(g.distance(Point(w[:2])) < .7 and abs(g.centroid.y-w[1]) < .3 for w in w_)]
        for r in d.rooms:
            if r.id not in CU: continue
            c = unary_union(CU[r.id]); w = c.intersection(r.fp).difference(unary_union([b for *_, b in d.shaft]+[d.hall, *[o.fp for o in d.rooms if o is not r]])); r.fp = max(polys(r.fp.difference(c)), key=lambda g: g.area); d.wall = unary_union([d.wall, w]); d.wall_cut = unary_union([d.wall_cut, w.difference(unary_union(d.cut))])
        d.shaft = [q for q in d.shaft if not (q[1].startswith('lift') and z < MODEL[q[0]].get('lift_low', -99))]          # the lifts beside stairs A end at -52
        for q in d.doors:
            if q.get('label') == 'WORKSHOP': x, y = q['p']; w = q['w']/2; d.wall_cut = unary_union([d.wall_cut, *[d.wall.intersection(g) for g in (box(x-1, y-1.2, x+1, y-w), box(x-1, y+w, x+1, y+1.2))]])          # geom.py cuts it as if it stood across the ship
        p = spikes(z); d.trimmed = True
        if not p.is_empty: d.plate, d.wall, d.wall_cut = (g.difference(p) for g in (d.plate, d.wall, d.wall_cut))
bays = lambda z: [r for r in DK[z].rooms if r.type.startswith('Hangar bay') or r.type == 'Drive-through']          # open to space
@functools.lru_cache(None)
def walls(z):
    """the walls of a deck divided by type: {'W1': area, ...}. V0 is what is left between rooms and is thicker than a wall: a closed void, not a wall"""
    d = DK[z]; w = d.wall; out = {}; fat = lambda L: unary_union([g.buffer(.32, join_style=2) for g in L]) if L else Polygon(); r2 = [r.fp for r in d.rooms if r.type in TWO_H]+[b for _, _, b in d.shaft]
    pb = unary_union([l.buffer(.2, cap_style=2, join_style=2) for _, l in bulkheads(z)]) if bulkheads(z) else unary_union([r.fp.buffer(.62, join_style=2) for r in bays(z)]) if z == -60 else Polygon()
    for k, g in (('PB1', pb), ('W3', fat(r2)), ('W4', fat([r.fp for r in d.rooms if r.type == 'Storm shelter'])), ('H1', unary_union([Polygon(p.exterior).exterior.buffer(.66) for p in polys(d.plate)]).difference(fat([d.hall])) if z != -60 else Polygon()), ('W2', fat([d.hall]+[r.fp for r in d.rooms if B.TYPES[r.type]['live'] == B.LIVE['plant']]))): out[k] = w.intersection(g); w = w.difference(g.buffer(1e-4))
    v = unary_union([p for p in polys(w.buffer(-.21, join_style=2).buffer(.21, join_style=2)) if p.area > .15]).intersection(w); out['V0'] = v; out['W1'] = w.difference(v); return out
plan_sheets = lambda base: deck_sheets('A', base)          # without the three decks that are only a lobby, sheet.LOBBIES: they are on A-297
# ---- doors
DOOR_T = {'TD1': 'Tight pressure door, one leaf that slides, way under the cistern', 'RD1': 'Pressure door from room to room, one leaf into the wall', 'RO1': 'Opening from room to room, no leaf', 'SD1': 'Single sliding, one leaf', 'SD2': 'Single sliding, narrow, riser access', 'SD3': 'Single sliding, wide', 'LD1': 'Lift landing, two leaves', 'SS1': 'Stair, single sliding, self closing', 'PH1': 'Pressure hatch, docking port', 'LK1': 'Lock at an oxygen room, two sliding leaves, tight, stops against pressure from both sides', 'CD1': 'Generator cell, one hinged leaf, gas tight, opens outward, sill 100 mm', 'OP1': 'Open portal, no leaf', 'PD1': 'Pressure door, sliding, seals both ways', 'PD2': 'Pressure gate for vehicles', 'HG1': 'Door of a big hall, two sliding leaves, pressure tight', 'HG2': 'The same, insulated, for goods and cold', 'HG3': 'The same, narrow, stairs and ways of the hangar deck', 'OP2': 'Vehicle opening, no leaf, open to space on both sides'}
HW = {'HW1': 'Cabin: card lock, privacy bolt, push button both sides, hand release', 'HW2': 'Public and office: push button both sides, hold open released by the fire alarm, hand release', 'HW3': 'Plant and store: card lock outside, push button inside, closer, hand release', 'HW4': 'Electrical and data: card lock outside, panic bar inside, closer, warning sign', 'HW5': 'Stair: push button both sides, closer, vision panel, never locked', 'HW6': 'Lift landing: driven by the car, fire service control', 'HW7': 'Washroom: push button both sides, vacant and engaged sign, closer', 'HW8': 'Pressure hatch: hand wheel both sides, equalising valve, open and shut contacts', 'HW10': 'Pressure door: power drive with hand pump on both sides, equalising valve, open and shut contacts, cannot open against more than 1 kPa', 'HW12': 'Generator cell: gas tight, push bar inside, no key to leave, closer, contacts to the set, hold button for the argon inside, signs and red light on both sides', 'HW13': 'Lock at an oxygen room: hand valve beside each leaf makes the pressure equal, then it slides, one door at a time, open and shut contacts, no oil', 'HW11': 'Hall door: opens by itself, shuts behind people, handle on both sides to open it without power, open and shut contacts, stays shut on an alarm but opens by hand. A-617', 'HW9': 'Control rooms and shelters: card lock, hand release, pressure tight seal'}
def hardware(r):
    t = r.type
    return 'HW1' if 'cabin' in t else 'HW7' if t in ('Washroom', 'Locker room') else 'HW4' if t in TWO_H else 'HW9' if t in ('Bridge', 'Reactor control', 'Operations room', 'Flight control', 'Storm shelter', 'Escape pods', 'EVA prep', 'Vault', 'Quarantine room') else 'HW3' if B.TYPES[t]['live'] in (B.LIVE['plant'], B.LIVE['store']) else 'HW2'
door_rate = lambda wall_h: {0: 0, 1.: .75, 2.: 1.5}[wall_h]      # after NFPA 80 and 101: 3/4 h in a 1 h wall, 1 1/2 h in a 2 h wall
hours = lambda h: {0: 'none', .75: '45 min', 1.5: '90 min', 1.: '1 h', 2.: '2 h'}[h]
NEW_SECOND = ('13TK15', '06RC08', '06RC21', '10TC47', *(f'{d}EN{n}' for d in (23, 24) for n in ('05', '06', '15', '16')), *(f'23EN{n}' for n in ('96', '97', '108', '109', '114', '115', '116')), *(f'24EN{n}' for n in ('47', '131', '133', '136', '137', '138')))
def late(z, q):
    """doors that came with stairs T, stairs A and D on deck 38 and the second doors of 31 December: numbered after all others of their deck, so that the older doors keep their numbers"""
    k = q['kind']; return (k == 'room' and q['room'] in NEW_SECOND and (bool(q.get('second')) or q['room'] == '10TC47')) or (k == 'stair' and (stair_name(q['p']) == 'T' or (z == -60 and stair_name(q['p']) != 'F'))) or (z == -60 and q.get('label') in ('WORKSHOP', 'READY ROOM'))
def jump_way(z, q):
    """the four openings from the main corridor to the jump drive hall: numbered last, so that the older doors keep their numbers"""
    import halls; return z == 0 and q['kind'] == 'open' and abs(q['p'][0]) < 4 and any(abs(q['p'][1]-y) < 1.3 for y in halls.JUMP['ways'])
@functools.lru_cache(None)
def doors(z):
    """every door of a deck, in tag order: dict(tag, n, q = geom's door, room, w, h, type, wall, rate, hw, to)"""
    d = DK[z]; by = {r.id: r for r in d.rooms}; D_ = d.doors+(bay_doors() if z == -60 else []); L = sorted((q for q in d.doors if q['kind'] == 'room' and not late(z, q)), key=lambda q: q['room'])+sorted((q for q in D_ if q['kind'] != 'room' or late(z, q)), key=lambda q: (late(z, q), jump_way(z, q), ['room', 'stair', 'lift', 'sealed', 'open'].index(q['kind']), q.get('room') or '', round(q['p'][1]), -q['p'][0])); out = []
    for i, q in enumerate(L):
        k = q['kind']; r = by.get(q.get('room')); w = q['w']
        if k == 'room': wl = wall_type(r.type); ty = 'SD2' if w < 1 else 'SD3' if w > 1.2 else 'SD1'; hw = hardware(r); to = f'{r.id} {r.type}'
        elif k in ('stair', 'lift'): wl, ty, hw, to = 'W3', 'SS1' if k == 'stair' else 'LD1', 'HW5' if k == 'stair' else 'HW6', {'stair': 'Stairs '+stair_name(q['p']), 'lift': q['label'].title()+' '+('fore' if q['p'][1] > 0 else 'aft')}[k]
        else: wl, ty, hw, to = 'H1' if k == 'sealed' else 'W2', 'PH1' if k == 'sealed' else 'OP1', 'HW8' if k == 'sealed' else '', say(q['label']) if not q['label'].startswith('BAY') else 'Corridor to b'+q['label'][1:3].lower()+' '+q['label'][-1]
        if z == -60 and k == 'open': wl, ty, hw = 'PB1', q.get('type', 'PD1'), 'HW10' if q.get('type') != 'OP2' else ''
        if z == -60 and q.get('label') == 'READY ROOM': wl, ty, hw, to = 'W2', 'OP1', '', 'Lobby of stairs A to the Ready room'
        if z == -60 and q.get('label') == 'WORKSHOP': wl, to = 'W2', 'Passage of stairs D to the Hangar workshop'
        if k == 'open' and q['label'] == 'OXYGEN ROOM': wl, ty, hw, w = 'W3', 'LK1', 'HW13', 2*__import__('halls').OXY_OUT['door']          # the lock at the end of the passage, A-297
        g = gate_at(z, q) if k in ('open', 'stair') else None
        if g: ty, hw, wl, w = g['type'], 'HW11', g['wall'] if z != -60 or k == 'stair' else wl, min(w, g['w'])
        out.append(dict(tag=f'D-{d.no:02d}-{i+1:02d}', n=f'{i+1:02d}', q=q, room=r, w=w, h=G.DOOR_H if k != 'open' else 2.1 if ty == 'LK1' else q.get('h', 2.4), type=ty, wall=wl, rate=door_rate(B.FIRE_WALL['corridor'] if wl == 'W4' else WALLS[wl]['rate']) if k not in ('sealed', 'open') or ty == 'LK1' else (g['rate'] if z != -60 else 0) if g else 0, hw=hw, to=to, deck=d.no)); out[-1]['hang'] = hang(z, out[-1])
    return out
@functools.lru_cache(None)
def links():
    """the doors straight from one room into the next, places from source/links.py: [dict(tag, a, b, p, n = from a to b, t, z, deck, w, h, type, poly = the hole through both walls)]. RD1 has a pressure leaf in the wall, RO1 no leaf"""
    import links as K; R = {r.id: r for r in ROOMS()}; out = []; num = {}; F = {r['id']: [np.array((p[0], -p[2])) for p in r['footprint']] for r in json.load(open(f'{G.SRC}/deck_plan.json'))['rooms'] if r['id'] in R}
    for a, b, at, no in K.LINKS:
        at = np.array(at); best = None
        for p, q in zip(F[a], F[a][1:]+F[a][:1]):
            for u, v in zip(F[b], F[b][1:]+F[b][:1]):
                t = (q-p)/np.linalg.norm(q-p); n = np.array((-t[1], t[0])); g = float((u-p)@n)
                if np.linalg.norm(q-p) < 1.8 or abs(n@(v-u))/np.linalg.norm(v-u) > .01 or not .05 < abs(g) < .6: continue
                k = [sorted((float((x-p)@t), float((y-p)@t))) for x, y in ((p, q), (u, v))]; lo, hi = max(k[0][0], k[1][0])+.95, min(k[0][1], k[1][1])-.95
                if lo > hi: continue
                m = p+t*min(hi, max(lo, float((at-p)@t))); d = float(np.linalg.norm(m-at))
                if best is None or d < best[0]: best = (d, m+n*g/2, n*(1 if g > 0 else -1), t, abs(g))
        assert best and best[0] < 4, ('no common wall', a, b); _, m, n, t, g = best; r = R[a]; z = r.deck.z; k = r.deck.no; num[k] = num.get(k, 0)+(no is None); c = lambda i, j: tuple(m+t*i*.55+n*j*(g/2+.05))
        out.append(dict(tag=no or f'RO-{k:02d}-{num[k]}', a=a, b=b, p=tuple(map(float, m)), n=n, t=t, g=g, z=z, deck=k, w=1.10, h=2.15, type='RD1' if no else 'RO1', wall='PB1' if no else 'W1', poly=Polygon([c(-1, -1), c(1, -1), c(1, 1), c(-1, 1)])))
    return out
# ---- the sliding double doors of the big halls, interior_gates.glb: one in every way of halls.WAYS, four wide insulated ones at the stores
def _gate_nodes():
    import struct; d = open(f'{G.SRC}/interior_gates.glb', 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; return {q['name']: q for q in json.loads(d[20:20+n])['nodes'] if q['name'].startswith('Gate_')}
NO_ = lambda k: int(k.split('_')[1])
FIRST, CELLS = 54, 68          # nodes 00 to 53 are the doors of rounds 1 to 3; 54 to 67 the locks at stairs P and the generator cells; from 68 on those of 31 December, late_gates()
TWO_ = ('PROPELLANT', 'OXYGEN')                  # ways at the propellant halls and oxygen rooms: 2 h wall, 90 min door
@functools.lru_cache(None)
def old_gates():
    """[dict(i, tag, own, p, n, deck, z, hall, to, w, h, leaf, type, wall, rate, open_)]: w, h clear when open; own: no door number of a deck plan yet"""
    import halls; N = {k: q for k, q in _gate_nodes().items() if NO_(k) < FIRST}; out = []; L = [(h, p, n, w, 'HG1') for h, p, n, w in halls.WAYS]+[('cold', (k*halls.COLD['way_x'], halls.COLD['y0']-1.4, halls.COLD['z0']), (0, 1), 'VEHICLE HOLD', 'HG2') for k in (1, -1)]+[('fore', (k*halls.FORE['way_x'], halls.FORE['y1']+1.6, halls.FORE['z0']), (0, -1), 'VEHICLE HOLD', 'HG2') for k in (1, -1)]+[('jump', (0., y, 0.), (0, 1 if y < halls.JUMP['y'] else -1), 'CORRIDOR GATE', 'HG1') for y in halls.JUMP['gates']]; assert sum(k.endswith('_A') for k in N) == len(L) and len(N) == 2*len(L)-2, (len(N), len(L)); num = {}
    TO = {'PROPELLANT': 'Propellant hall', 'OXYGEN': 'Oxygen room', 'SHIELD TANK': 'Shield tank, tunnel', 'CISTERN': 'Coolant cistern', 'NACELLE DRIVE': 'Nacelle drive', 'VEHICLE HOLD': 'Vehicle hold', 'MAIN CORRIDOR': 'Main corridor', 'ENERGY STORE': 'Energy store', 'CORRIDOR GATE': 'Across the main corridor'}
    for i, (h, p, n, w, ty) in sorted(enumerate(L), key=lambda q: q[1][0] == 'jump' or q[1][3] == 'ENERGY STORE'):          # the halls of round 3 last, so that the older doors keep their numbers
        q = N[f'Gate_{i:02d}_A']; t = q.get('translation', [0, 0, 0]); e = q['extras']; assert math.dist((t[0], -t[2], t[1]), p) < .15, ('gate off its way', i, p, t); two = w in TWO_; k = round((92-p[2])/4)
        d = next((v for z in DK if abs(z-p[2]) < .1 for v in DK[z].doors if v['kind'] == 'open' and math.dist(v['p'], p[:2]) < 1.3), None) if ty == 'HG1' and w != 'CORRIDOR GATE' else None; num[k] = num.get(k, 0)+(d is None)
        out.append(dict(i=i, own=d is None, q=d, tag=None if d else f'HD-{k:02d}-{num[k]}', p=p, n=n, deck=k, z=p[2], hall=h, to=TO.get(w) or 'Stairs '+w.replace('STAIRS ', '').replace('  UP', '').replace('  AND  ', ' and '), sign=w, new=False, one=f'Gate_{i:02d}_B' not in N, w=round(min(2*e['slide'], d['w'] if d else 9.) if f'Gate_{i:02d}_B' in N else min(1.60, d['w'] if d else 9.), 2), h=min(e['height'], d.get('h', 2.4) if d else 2.44 if ty == 'HG1' else 3.6), leaf=(e['width'], e['height'], .11 if ty == 'HG1' else .28), type=ty, wall='W3' if two else 'W2', rate=1.5 if two else .75, open_='inside always, outside with permit' if w == 'CISTERN' else 'both sides'))
    return out
@functools.lru_cache(None)
def more_gates():
    """the other doors of interior_gates.glb, in the form of gates(): two in each lock of the oxygen rooms, two in each generator cell"""
    import halls; N = _gate_nodes(); O_ = halls.OXY_OUT; num = {}; out = []
    for e in old_gates():
        if e['own']: num[e['deck']] = max(num.get(e['deck'], 0), int(e['tag'].split('-')[2]))
    for k, q in sorted(N.items()):
        if not FIRST <= NO_(k) < CELLS or k.endswith('_B'): continue
        e = q['extras']; x, h, y = q['translation']; y = -y; lock = 'lock' in e; z = O_['levels'][e['lock']-1][0] if lock else -32.; dk = round((92-z)/4); tag = None
        if lock and e['door'] == 1: tag = next(d['tag'] for d in doors(int(z)) if d['type'] == 'LK1')
        else: num[dk] = num.get(dk, 0)+1; tag = f'HD-{dk:02d}-{num[dk]}'
        i = NO_(k); c = None if lock else ('A1', 'A2', 'B1', 'B2')[(i-min(NO_(n) for n, v in N.items() if 'swing' in v['extras']))//2]
        out.append(dict(i=i, tag=tag, p=(x, y, h), z=z, deck=dk, hall=('oxy_u' if z > 0 else 'oxy_l') if lock else 'reactor', cell=c, to=('Stairs P' if e['door'] else 'Lock to stairs P') if lock else f'Generator cell {c}', w=2*O_['door'] if lock else 1.10, h=2.10, leaf=(e['width'], e['height'], .10 if lock else .12), type='LK1' if lock else 'CD1', wall='W3' if lock else '-', rate=1.5 if lock else 0, slide=e.get('slide'), swing=e.get('swing')))
    return out
LATE = [('jump', 'CORRIDOR GATE', 'Main corridor, count line')]+4*[('oxy', 'OXYGEN LOCK', 'Lock, propellant hall to oxygen room')]+[('hangar', 'STAIRS', 'Stairs A'), ('hangar', 'STAIRS', 'Stairs D'), ('hangar', 'WORKSHOP', 'Hangar workshop'), ('hangar', 'PASSAGE', 'Passage of stairs D, middle')]+[('hangar', 'BAY', f'Corridor to bay {b}') for b in 'ABAB']+4*[('garden', 'GARDEN', 'Garden')]+2*[('fab', 'FABRICATION', 'Fabrication hall, entry pit')]+2*[('cargo', 'CARGO HOLD', 'Cargo hold')]+[('bow', 'BOW', 'Listening bay'), ('bow', 'BOW', 'Observatory')]+2*[('vehicle', 'VEHICLE HOLD', 'Vehicle hold')]+2*[('reactor', 'REACTOR HALL', 'Reactor hall')]+2*[('control', 'FLIGHT CONTROL', 'Flight control')]+4*[('heat', 'REACTOR HALL', 'Reactor hall')]+2*[('engine', 'REACTOR HALL', 'Reactor hall')]+2*[('nacelle', 'NACELLE DRIVE', 'Way through the pylon to the ship')]
UNDER = [('HD-35-3', (10., -386.15, -52.6), 'Space under the cistern, starboard stairs'), ('HD-35-4', (-10., -386.15, -52.6), 'Space under the cistern, port stairs'), ('HD-35-5', (60.33, -325., -51.4), 'Foot of the shaft under the cistern'), ('HD-29-7', (60.46, -325., -24.), 'Cabin in the starboard heat exchanger hall')]          # the four tight doors of A-296B as the ship model aaefdc0 built them: one leaf each, nodes after those of LATE
@functools.lru_cache(None)
def under_gates():
    """the four tight doors of the way under the cistern, from the model: [dict(i, tag, p, z, deck, to, w, h, leaf, type)]. One leaf that slides; clear width is its slide less the lap"""
    N = _gate_nodes(); out = []
    for i, (tag, p, to) in enumerate(UNDER, CELLS+len(LATE)):
        q = N[f'Gate_{i}_A']; e = q['extras']; t = q['translation']; m = (t[0], -t[2], t[1]); assert f'Gate_{i}_B' not in N and math.dist(m, p) < .05, ('tight door off its place', tag, m)
        out.append(dict(i=i, tag=tag, p=m, z=m[2], deck=int(tag.split('-')[1]), to=to, w=round(e['slide']-.02, 2), h=round(e['height']-.04, 2), leaf=(e['width'], e['height'], .11), type='TD1'))
    return out
@functools.lru_cache(None)
def late_gates():
    """the doors of 31 December in the form of old_gates(): place, direction and size from the model, the names from LATE"""
    N = _gate_nodes(); out = []; num = {}; assert max(map(NO_, N)) == CELLS+len(LATE)+len(UNDER)-1 and len(N) == 2*(CELLS+len(LATE))-8-2+len(UNDER), 'number of doors in interior_gates.glb'
    for e in old_gates()+more_gates():
        if e['tag'] and e['tag'].startswith('HD'): num[e['deck']] = max(num.get(e['deck'], 0), int(e['tag'].split('-')[2]))
    for i, (h, sg, to) in enumerate(LATE, CELLS):
        q = N[f'Gate_{i:02d}_A']; e = q['extras']; t = q['translation']; p = (t[0], -t[2], t[1]); a = 2*math.atan2(q.get('rotation', [0, 0, 0, 1])[1], q.get('rotation', [0, 0, 0, 1])[3]); n = (round(-math.sin(a)), round(math.cos(a))); k = round((92-p[2])/4); nar = e['width'] < .8
        z = next((z for z in DK if abs(z-p[2]) < .1), None); d = next((v for v in (DK[z].doors if z is not None else ()) if v['kind'] in ('open', 'stair') and math.dist(v['p'], p[:2]) < .5), None); two = sg in ('OXYGEN LOCK', 'STAIRS')
        if d is None: num[k] = num.get(k, 0)+1
        out.append(dict(i=i, own=d is None, q=d, tag=None if d else f'HD-{k:02d}-{num[k]}', p=p, n=n, deck=k, z=p[2], hall=('oxy_u' if p[2] > 0 else 'oxy_l') if h == 'oxy' else h, to=to, sign=sg, new=True, w=round(2*e['slide'], 2), h=min(e['height'], 2.15 if nar else 2.4 if d else 2.44), leaf=(e['width'], e['height'], .11), type='HG3' if nar else 'HG1', wall='W3' if two else 'W2', rate=1.5 if two else .75, open_='both sides'))
    return out
@functools.lru_cache(None)
def gates():
    """every sliding double door of interior_gates.glb: old_gates() and late_gates(). The doors of the locks at stairs P and of the cells are in more_gates()"""
    out = old_gates()+late_gates()
    for z, d in DK.items():
        T_ = {id(e['q']): e['tag'] for e in doors(z)}
        for g in out:
            if g['q'] is not None and g['tag'] is None and id(g['q']) in T_: g['tag'] = T_[id(g['q'])]
    return out
def gate_at(z, q):
    """the sliding double door in an opening of a deck plan"""
    import halls
    for h, p, n, w in halls.WAYS:
        if abs(p[2]-z) < .1 and math.dist(p[:2], q['p']) < 1.3: return dict(type='HG1', wall='W2', rate=.75, w=9.)
    for e in _late_at():
        if abs(e[2]-z) < .1 and math.dist(e[:2], q['p']) < .5: return dict(type='HG3' if e[3] < .8 else 'HG1', wall='W3' if q['kind'] == 'stair' else 'W2', rate=1.5 if q['kind'] == 'stair' else .75, w=round(2*e[4], 2) if e[3] < .8 else 9.)
    return None
@functools.lru_cache(None)
def _late_at(): return [(q['translation'][0], -q['translation'][2], q['translation'][1], q['extras']['width'], q['extras']['slide']) for k, q in _gate_nodes().items() if CELLS <= NO_(k) < CELLS+len(LATE) and k.endswith('_A')]
def no_leaf():
    """openings between a corridor or stair and a big hall that have no leaf"""
    return [e for z in DK for e in doors(z) if e['q']['kind'] == 'open' and e['type'] == 'OP1' and e['q'].get('label') != 'READY ROOM']
def say(l):
    """label of an opening as a sentence; bays keep their letter"""
    return l[:1].upper()+l[1:] if ('bay A' in l or 'bay B' in l) else l.capitalize().replace('Bay a', 'Bay A').replace('Bay b', 'Bay B')
def bay_doors():
    """openings of the hangar island and the bay ends of deck 38 that the plan has only as holes, in the form of geom's doors"""
    d = DK[-60]; out = []; own = [q['p'] for q in d.doors]
    for g, z0, z1 in d.holes:
        x0, y0, x1, y1 = g.bounds
        if any(math.dist(p, ((x0+x1)/2, (y0+y1)/2)) < .4 for p in own) or z0 > 0 or (y1-y0 < 1.5 and not (x1-x0 > 5)) or (y1-y0 > 1.9 and x1-x0 > 1.5): continue
        side = 'A' if x0+x1 > 0 else 'B'
        if x1-x0 > 5: out.append(dict(kind='open', p=((x0+x1)/2, (y0+y1)/2), w=x1-x0, h=z1, type='OP2', label=f'bay {side}, outer opening', poly=None))
        else:
            r = next(r for r in d.rooms if r.area == 'Hangar' and r.h < 7 and r.fp.buffer(.5).contains(Point(7.6 if x0 > 0 else -7.6, (y0+y1)/2))); out.append(dict(kind='open', p=((x0+x1)/2, (y0+y1)/2), w=y1-y0, h=z1, type='OP2' if r.type == 'Drive-through' else 'PD2' if y1-y0 > 2 else 'PD1', label=f'{r.type} to bay {side}', of=r.id, poly=None))
    return out
HANG = {'P': 'One leaf in a pocket in the wall', 'P2': 'Two leaves one behind the other in a pocket', 'S': 'One leaf on a surface track, room side', 'S2': 'Two leaves one behind the other on a surface track, room side', 'C': 'One leaf on a surface track, corridor side', '-': 'As its type'}
LEAF, LAP = .05, .05                             # m: thickness of a leaf; what it covers beside the opening
def hang(z, e):
    """how the leaf is hung: only W1 and W2 have a pocket, and it has to end inside the room's own width"""
    q = e['q']
    if e['type'] in ('GD1', 'LD1', 'PH1', 'OP1', 'OP2', 'PD1', 'PD2', 'HG1', 'HG2', 'HG3') or q['poly'] is None: return '-'
    p, t, n = np.array(q['p']), np.array(q['t']), np.array(q['n']); own = e['room'].fp if e['room'] else min((b for _, k, b in DK[z].shaft if k == 'stair'), key=lambda b: b.distance(Point(p))); m = p+n*(q['dep']+.12); L = LineString([m-t*30, m+t*30]).intersection(own); L = min(getattr(L, 'geoms', [L]), key=lambda g: g.distance(Point(m))) if not L.is_empty else L
    if L.is_empty: return 'C'
    ks = [float(np.dot(np.subtract(c, m), t)) for c in L.coords]; others = [float(np.dot(np.subtract(k['p'], m), t)) for k in DK[z].doors if k is not q and k.get('room') == q.get('room') and k['kind'] == 'room' and abs(np.dot(np.subtract(k['p'], p), n)) < .3]; hi = min([max(ks)]+[o-.7 for o in others if o > 0]); lo = max([min(ks)]+[o+.7 for o in others if o < 0]); free = max(hi, -lo)-e['w']/2; pocket = e['wall'] in ('W1', 'W2')
    return ('P' if pocket else 'S') if free >= e['w']+LAP else ('P2' if pocket else 'S2') if free >= e['w']/2+LAP else 'C'
def stair_name(p): return STAIRS[min(G.CORES, key=lambda n: math.dist((G.CORES[n][0], G.CORES[n][2]), p))]
floor_note = 'The floor level is the top of the field plate, 20 mm thick. Carpet and vinyl lie on top of it. The threshold where they meet a bare plate is at most 6 mm.'
def bulk_tag(z, i): return f'PD-{DK[z].no:02d}-{i+1+(z == 0)+2*(z == 68 and i >= 8)}'          # PD-06-9 and PD-06-10 are given up, PD-06-11 and PD-06-12 keep their numbers;          # PD-23-1 stood between the gates of the jump drive hall and is gone, the others keep their numbers
def corridor_gates(): return sorted(e['p'][1] for e in old_gates() if e['sign'] == 'CORRIDOR GATE')          # the two at the jump drive hall
def count_gate(): return next(e for e in gates() if e['sign'] == 'CORRIDOR GATE' and e['new'])          # HD-23-7 at y -73
@functools.lru_cache(None)
def built_pd(z):
    """the pressure doors across the corridors that the 3D model has: BULK of source/corridors.py, read as text"""
    t = open(os.path.join(HERE, '../source/corridors.py')).read().split('\n'); q = {}; exec('\n'.join(l for l in t if l.startswith(('_B = ', 'BULK = '))), q); return [tuple(p) for p in q['BULK'].get(z, ())]
# ---- windows: the glass stands in the plane of the plate, and the plate leans
@functools.lru_cache(None)
def _edges(z): return [(np.array(a), np.array(b), (lambda t: np.array((-t[1], t[0])))((np.array(b)-a)/max(math.dist(a, b), 1e-9)), r) for r in DK[z].rooms if r.wins and r.area not in ('Bridge', 'Hangar') for a, b in zip(r.fp.exterior.coords, r.fp.exterior.coords[1:]) if math.dist(a, b) > .5]
@functools.lru_cache(None)
def window_leans(rid):
    """lean of the hull wall at every window of a room, degrees from upright: how far the same wall stands further out on the next deck. None when no deck beside it shows the same wall"""
    z = next(z for z in DK if any(r.id == rid for r in DK[z].rooms)); r = next(r for r in DK[z].rooms if r.id == rid); out = []
    for w in r.wins:
        if not 38 < z < 86: out.append(0.); continue
        w = np.array(w); a, b, n, _ = min((e for e in _edges(z) if e[3] is r), key=lambda e: LineString([e[0], e[1]]).distance(Point(w))); n = n if np.dot(n, w-np.array(r.c.coords[0])) > 0 else -n; best = None
        for y in (z-4, z+4):
            if y not in DK or not 38 < y < 86: continue
            q = [abs(float(np.dot(a-e[0], n))) for e in _edges(y) if abs(np.dot(e[2], n)) > .995 and np.dot(n, np.array(e[3].c.coords[0])-e[0]) < 0 and e[3].fp.distance(Point(w)) < 12 and (e[3].fp.centroid.y > 0) == (r.fp.centroid.y > 0)]
            if q and (best is None or min(q) < best): best = min(q)
        out.append(None if best is None else math.degrees(math.atan(best/PITCH)))
    return out
WN = {'WN1': 'upright wall', 'WN2': 'wall that leans up to 20 degrees', 'WN3': 'wall that leans more than 20 degrees'}
wn = lambda deg: 'WN1' if deg is not None and deg < 1 else 'WN2' if deg is not None and deg <= 20 else 'WN3'
def win_long(limit):
    """[lean of every window whose glass is longer along the plate than limit]"""
    return [d for r in ROOMS() if r.type != 'Bridge' and r.wins for d in window_leans(r.id) if d is not None and (G.HEAD-G.SILL)/math.cos(math.radians(d)) > limit]
def win_types():
    """{type: dict(n, lean, length of the opening in the plane of the plate, None = windows whose lean is not known)}"""
    out = {k: dict(n=0, lean=0., none=0) for k in WN}
    for r in ROOMS():
        if r.type == 'Bridge' or not r.wins: continue
        for d in window_leans(r.id): k = wn(d); out[k]['n'] += 1; out[k]['none'] += d is None; out[k]['lean'] = max(out[k]['lean'], d or 0.)
    for k, v in out.items(): v['len'] = (G.HEAD-G.SILL)/math.cos(math.radians(v['lean']))
    return out
def climbs(name):
    """stretches of a stair where decks with no floor are passed: [(from deck, to deck, metres)]"""
    st = sorted(G.CORES[name][3], reverse=True); return [(round((92-a)/4), round((92-b)/4), a-b) for a, b in zip(st, st[1:]) if a-b > PITCH*2]
# ---- finishes
FIN = {'F1': 'Vinyl sheet, welded joints, 3 mm on top of the floor plate', 'F2': 'Carpet tile 500 x 500, 6 mm on top of the floor plate, conductive backing', 'F3': 'Slip resistant sheet, coved 100 up the wall, falls to the drain', 'F4': 'Epoxy paint, slip resistant, 2 mm', 'F5': 'Raised access floor tile, conductive, on 100 mm pedestals. Reduces the clear height by 0.10', 'F6': 'Chequer plate, painted',
       'B1': 'Aluminium base, 100 high', 'B2': 'Coved base, part of the floor', 'B3': 'None',
       'P1': 'Painted panel, light colour', 'P2': 'Wood faced panel', 'P3': 'Wet room panel, full height, sealed joints', 'P4': 'Perforated panel over mineral wool, sound absorbing', 'P5': 'Painted panel with steel kick rail to 1.00', 'P6': 'Padded lining over shielding',
       'C1': 'Lift-out metal tile 600 x 600, perforated', 'C2': 'Lift-out metal tile 600 x 600, plain, sealed', 'C3': 'No ceiling, slab and services painted', 'C4': 'Lift-out acoustic tile 600 x 600'}
import halls as _halls
POND = box(*_halls.GARDEN['pond']); BASIN = .17                 # outline of the pond basin that hangs into deck 24, and the structure under it (MIDDLE.md)
low_room = lambda r: r.area not in ('Hangar', 'Bridge') and r.h < 3.                 # rooms under the pond
def under_pond(): return [r for r in DK[-4].rooms if r.fp.intersection(POND).area > .5]
def finish_of(r):
    """finishes of one room: a low room has a ceiling even if its type has none"""
    f = finish(r.type); return (*f[:3], 'C2') if low_room(r) and f[3] == 'C3' else f
def finish(t):
    q = B.TYPES[t]; c = [k for k, v in B.LIVE.items() if v == q['live']]
    if t in ('Washroom', 'Locker room', 'Galley', 'Laundry', 'Cleaners room', 'Harvest room', 'Cold room'): return 'F3', 'B2', 'P3', 'C2'
    if t == 'Crop hall': return 'F3', 'B2', 'P3', 'C3'
    if t in ('Medbay', 'First aid', 'Laboratory', 'Quarantine room'): return 'F1', 'B2', 'P1', 'C2'
    if t in ('Computer room', 'Telecom room', 'Operations room', 'Flight control', 'Reactor control', 'Bridge'): return 'F5', 'B1', 'P4', 'C1'
    if t == 'Storm shelter': return 'F1', 'B1', 'P6', 'C1'
    if 'riser' in t: return 'F4', 'B3', 'P1', 'C3'
    if q['live'] == B.LIVE['hangar']: return 'F6', 'B3', 'P5', 'C3'
    if q['live'] == B.LIVE['plant']: return 'F4', 'B1', 'P5', 'C3'
    if q['live'] == B.LIVE['store']: return 'F4', 'B1', 'P5', 'C1'
    if 'cabin' in t or t in ('Quiet room', 'Study', 'Reading room', 'Briefing room', 'Training room', 'Simulator room'): return 'F2', 'B1', 'P2' if t in ('Senior cabin', 'Reading room') else 'P1', 'C4'
    if t in ('Music room', 'Sports hall', 'Fitness room'): return ('F2' if t == 'Music room' else 'F1'), 'B1', 'P4', 'C1'
    if t in ('Club room', 'Lounge', 'Corner lounge', 'Lookout', 'Observation room'): return 'F2', 'B1', 'P2', 'C4'
    return 'F1', 'B1', 'P1', 'C1'
GOODS = next(t for t in ('Goods receiving', 'Freight lobby') if t in B.TYPES)          # the type gets a better name
USE = {'Living': ['Crew cabin', 'Officer cabin', 'Senior cabin', 'Pilot cabin'], 'Food and leisure': ['Mess hall', 'Galley', 'Lounge', 'Gym', 'Observation room', 'Corner lounge', 'Winter garden', 'Reading room', 'Lookout', 'Quiet room', 'Market hall', 'Sports hall', 'Club room', 'Music room', 'Fitness room', 'Pilot mess'], 'Crops': ['Crop hall', 'Harvest room', 'Hydroponics'], 'Work': ['Office', 'Briefing room', 'Operations room', 'Computer room', 'Reactor control', 'Bridge', 'Laboratory', 'Study', 'Flight control', 'Workshop', 'Vault', 'Training room', 'Repair shop', 'Simulator room'], 'Health and hygiene': ['Medbay', 'First aid', 'Washroom', 'Locker room', 'Laundry', 'Cleaners room', 'Quarantine room'], 'Safety': ['Storm shelter', 'Escape pods', 'EVA prep', 'Ready room', 'Muster hall', 'Suit room', 'Suit store'], 'Stores': ['Stores', 'Deep store', 'Small store', 'Long store', 'Warehouse', 'Parts store', 'Cold room', GOODS], 'Plant and risers': ['Machinery room', 'Water plant', 'Recycling plant', 'Chiller room', 'Switchgear room', 'Battery room', 'Power room', 'Air plant', 'Tank room', 'Air handling room', 'Electrical room', 'Telecom room', 'Pump room', 'Plant room', 'Wet riser', 'Power riser', 'Data riser', 'Aft riser'], 'Hangar': ['Hangar workshop', 'Drive-through', 'Hangar bay A', 'Hangar bay B']}
USE_OF = {t: u for u, v in USE.items() for t in v}
for _t in B.TYPES:                                        # a type this list does not know yet goes by its live load class
    if _t not in USE_OF: _k = next(k for k, v in B.LIVE.items() if v == B.TYPES[_t]['live']); _u = 'Living' if 'cabin' in _t else {'plant': 'Plant and risers', 'store': 'Stores', 'hangar': 'Hangar', 'office': 'Work', 'cabin': 'Living'}.get(_k, 'Food and leisure'); USE_OF[_t] = _u; USE[_u].append(_t)
# ---- pressure bulkheads fixed in the plan, decks 23 and 24
import bulkhead as _BH
BULK_Y, BULK_X = _BH.base()['y'], _BH.base()['x']
@functools.lru_cache(None)
def bulkheads(z):
    """[(name, line)] from bulkhead.py: across the ship from hull to hull, then along it. In the outer ring they step to the nearest party wall"""
    if z not in (0, -4): return []
    return list(zip([f'PB{i+1}' for i in range(len(BULK_Y))]+[f'PB{len(BULK_Y)+i+1}{s}' for i in range(len(BULK_X)) for s in 'SP'], _BH.lines(z)))
def along(l, p):
    """direction of the straight part of a line nearest to a point"""
    a, b = min(zip(l.coords, l.coords[1:]), key=lambda s: LineString(s).distance(Point(p))); return np.subtract(b, a)/math.dist(a, b)
def bulk_steps(z):
    """[(bulkhead, LineString)] where the built door stands off the straight line, x +-67.42 y 321.65 and x +-58.62 y 346.27: along the corridor wall, across the corridor with the door, back along the other wall"""
    L, H, o = dict(bulkheads(z)), DK[z].hall, []
    for m, n, w, nm in bulk_doors(z):
        if L[nm].distance(Point(m)) < .25: continue
        q = L[nm].intersection(H); g = min((g for g in getattr(q, 'geoms', [q]) if g.length > 1), key=lambda g: g.distance(Point(m))); e = [np.array(p) for p in (g.coords[0], g.coords[-1])]; a, b = (np.array(m)+np.array(n)*w*k for k in (-1, 1)); a, b = (a, b) if math.dist(a, e[0])+math.dist(b, e[1]) < math.dist(b, e[0])+math.dist(a, e[1]) else (b, a); o.append((nm, LineString([e[0], a, b, e[1]])))
    return o
@functools.lru_cache(None)
def bulk_doors(z):
    """where a corridor crosses a bulkhead: [(point, direction across the corridor, half width, bulkhead)]"""
    import route; out = []; d = DK[z]; g = route.net(z)
    for nm, l in bulkheads(z):
        q = l.intersection(d.hall)
        for s in getattr(q, 'geoms', [q]):
            if s.geom_type != 'LineString' or s.length < 1.: continue
            p = np.array(s.interpolate(.5, True).coords[0]); u = along(l, p); a, b = min(g.edges, key=lambda e: LineString(e).distance(Point(p))+(1 if abs(np.dot(np.subtract(e[1], e[0])/max(math.dist(*e), 1e-6), u)) > .9 else 0)); t = np.subtract(b, a)/math.dist(a, b); n = np.array((-t[1], t[0])); c = LineString([p-n*4, p+n*4]).intersection(d.hall); c = min(getattr(c, 'geoms', [c]), key=lambda k: k.distance(Point(p))); m = np.array(c.interpolate(.5, True).coords[0]); out.append((tuple(m), tuple(n), c.length/2, nm))
    P_ = built_pd(z); out = [(min(P_, key=lambda p: math.dist(p, m)), n, w, nm) for m, n, w, nm in out]; assert len({p for p, *_ in out}) == len(out) == len(P_), ('pressure doors of the model and of the plan differ', z, len(out), len(P_)); return out
@functools.lru_cache(None)
def in_line(z):
    """room doors that stand in the wall of a bulkhead: [(door, bulkhead)]"""
    return [(q, nm) for q in DK[z].doors if q['kind'] == 'room' for nm, l in bulkheads(z) if l.distance(Point(q['p'])) < .5 and abs(np.dot(q['t'], along(l, q['p']))) > .9]
# ---- ways out: exact shortest paths inside the corridors, 0.30 clear of the walls
KEEP = .30
class Walk:
    def __init__(s, z, extra=(), more=None):
        """extra = entry points of stairs that do not exist yet, more = a room people may walk through"""
        d = DK[z]; s.d = d; f = (d.hall if more is None else unary_union([d.hall, more])).buffer(-KEEP, join_style=2); s.free = f; pr = prep(f.buffer(.02)); s.g = g = nx.Graph(); V = [('v', tuple(c)) for p in polys(f) for r in [p.exterior, *p.interiors] for c in list(r.coords)[:-1]]
        near = lambda p: tuple(__import__('shapely').ops.nearest_points(f, Point(p))[0].coords[0])
        s.door = [(q['room'], ('d', near(q['p']), q['room']+('b' if q.get('second') else ''))) for q in d.doors if q['kind'] == 'room']; s.stair = {('s', near(q['p']), stair_name(q['p'])): 'Stairs '+stair_name(q['p']) for q in d.doors if q['kind'] == 'stair'}; s.new = {('s', near(p), f'new{i}'): f'New {i+1}' for i, p in enumerate(extra)}
        N = V+[n for _, n in s.door]+list(s.stair)+list(s.new); g.add_nodes_from(N)
        for i, a in enumerate(N):
            for b in N[i+1:]:
                if a[1] == b[1]: g.add_edge(a, b, weight=0.); continue
                if pr.covers(LineString([a[1], b[1]])): g.add_edge(a, b, weight=math.dist(a[1], b[1]))
    def door_walks(s, new=False):
        """[(room, metres from this door to the nearest stair)], a room with two doors twice"""
        D = nx.multi_source_dijkstra_path_length(s.g, set(s.stair) | (set(s.new) if new else set())) if s.stair else {}; return [(r, D[n]) for r, n in s.door if n in D]
    def out(s, new=False, without=()):
        """{room id: (metres, stair, [points])} to the nearest stair, from the better door of a room with two"""
        src = list(s.stair)+([n for i, n in enumerate(s.new) if i not in without] if new else [])
        if not src: return {}
        D, P = nx.multi_source_dijkstra(s.g, set(src)); out = {}
        for r, n in s.door:
            if n in D and (r not in out or D[n] < out[r][0]): out[r] = (D[n], {**s.stair, **s.new}[P[n][0]], [q[1] for q in P[n]][::-1])
        return out
def pockets():
    """[(deck height, polygon)]: floor beside stairs Q that the walls close off, with no door, room, shaft or duct in it"""
    out = []
    for n in TURN:
        for z in G.CORES[n][3]:
            d = DK.get(z)
            for s in [b for m, k, b in (d.shaft if d and d.rooms else ()) if m == n and k == 'stair']:
                f = box(s.bounds[0]-6, s.bounds[1]-.5, s.bounds[2]+6, s.bounds[3]+.5).difference(unary_union([r.fp for r in d.rooms]+[b for *_, b in d.shaft]+[d.wall, d.duct, d.hall])); out += [(z, p) for p in polys(f) if p.area > 2 and p.distance(s) < .6]
    return out
def walker(fl, src):
    """shortest walk on a floor from any point to the nearest of src = [(point, metres from there on)]"""
    import shapely; pr = shapely.prepared.prep(fl.buffer(.03)); V = [p for p, _ in src]+[tuple(c) for a in polys(fl) for r in [a.exterior, *a.interiors] for c in list(r.coords)[:-1]]; g = nx.Graph()
    for i, a in enumerate(V):
        for b in V[i+1:]:
            if pr.covers(LineString([a, b])): g.add_edge(a, b, weight=math.dist(a, b))
    for p, o in src: assert pr.covers(Point(p)), p; g.add_edge(p, 'out', weight=o)
    D = nx.single_source_dijkstra_path_length(g, 'out', weight='weight'); return lambda p: next((d for d, v in sorted((math.dist(p, v)+D[v], v) for v in V if v in D) if pr.covers(LineString([p, v]))), math.inf)
def worst(fl, best):
    import shapely; pr = shapely.prepared.prep(fl); q = [(x, y) for a in polys(fl) for x in np.arange(a.bounds[0]+.1, a.bounds[2], 1.) for y in np.arange(a.bounds[1]+.1, a.bounds[3], 1.) if pr.covers(Point(x, y))]+[c for a in polys(fl) for c in list(a.exterior.coords)[:-1]]; v = [(best(p), tuple(map(float, p))) for p in q]; assert all(d < 1e6 for d, _ in v), 'part of a floor has no way out'; return max(v), v
def corners(z, w, new=False):
    """{room: (metres from its farthest corner to a stair, that corner)}: shortest way in the empty room, 0.30 clear of the walls, through the better door, or through a door into the next room and its door, then the walk of the corridor"""
    d = DK[z]; by = {r.id: r for r in d.rooms}; q = defaultdict(list); [q[r].append(m) for r, m in w.door_walks(new)]; dd = defaultdict(list); [dd[e['room']].append(e) for e in d.doors if e['kind'] == 'room']; K_ = [e for e in links() if e['z'] == z]
    def floor(i): return max(polys(by[i].fp.buffer(-KEEP, join_style=2)), key=lambda g: g.area, default=None)
    def src(i): f = floor(i); return [(tuple(__import__('shapely').ops.nearest_points(f, Point(np.array(e['p'])+e['n']*(e['dep']+KEEP)))[0].coords[0]), m+e['dep']+2*KEEP) for e, m in zip(dd[i], q[i])]
    def far(i, more=()): f = floor(i); best = walker(f, src(i)+list(more)); return max((best(c), tuple(map(float, c))) for c in list(f.exterior.coords)[:-1])
    out = {i: far(i) for i in q if floor(i) is not None}
    for i in {r for e in K_ for r in (e['a'], e['b'])} & set(out):
        more = []
        for e in K_:
            if i in (e['a'], e['b']): o = e['b'] if i == e['a'] else e['a']; k = 1 if i == e['a'] else -1; g = e['g']/2+KEEP+.01; here, there = (__import__('shapely').ops.nearest_points(floor(r), Point(np.array(e['p'])+e['n']*(-k if r == i else k)*g))[0].coords[0] for r in (i, o)); more.append((tuple(here), walker(floor(o), src(o))(tuple(there))+math.dist(here, there)))
        out[i] = far(i, more)
    return out
def corridor_net(z, extra=()):
    """centre lines of route.net with the stairs put in as nodes"""
    import route; g = nx.Graph(); g.add_edges_from((a, b, dict(length=math.dist(a, b))) for a, b in route.net(z).edges); S = []
    for p in [q['p'] for q in DK[z].doors if q['kind'] == 'stair']+list(extra):
        a, b = min(g.edges, key=lambda e: LineString(e).distance(Point(p))); l = LineString([a, b]); m = tuple(round(v, 2) for v in l.interpolate(l.project(Point(p))).coords[0]); S.append(m)
        if m not in (a, b): g.remove_edge(a, b); g.add_edge(a, m, length=math.dist(a, m)); g.add_edge(m, b, length=math.dist(m, b))
    return g, S
def dead_ends(z, extra=()):
    """[(length, point where the choice starts, furthest point)] of corridors that lead to no stair, longer than DEAD_END"""
    g, S = corridor_net(z, extra); out = []
    for a, b in list(nx.bridges(g)):
        h = g.copy(); h.remove_edge(a, b)
        for u, v in ((a, b), (b, a)):                    # v's side has no stair, u's side has
            c = nx.node_connected_component(h, v)
            if not c & set(S) and nx.node_connected_component(h, u) & set(S): D = nx.single_source_dijkstra_path_length(h.subgraph(c), v, weight='length'); k = max(D, key=D.get); out.append((D[k]+g[a][b]['length'], u, k, c))
    out = [o for o in out if not any(o[3] < p[3] for p in out)]; return sorted([(l-1.3, u, k) for l, u, k, c in out if l-1.3 > B.DEAD_END], reverse=True)     # measured from the edge of the corridor it leaves
def big(z):
    """the halls and tanks that stand in the height of deck z. Plant spaces beside the spine may be used"""
    return [Polygon(q['outline'], q['holes']) for q in json.load(open(f'{G.SRC}/space_plan.json')) if q['kind'] != 'plant' and q['floor'] < z+PITCH and q['top'] > z]
def shut(z):
    """the walks when one stair is closed: [(stair, longest walk, room, rooms over the limit, rooms that reach no stair)]"""
    w = Walk(z); out = []; ids = {i for i in w.out()}
    for n in sorted(set(w.stair.values())):
        src = {k for k, v in w.stair.items() if v != n}; D = nx.multi_source_dijkstra_path_length(w.g, src) if src else {}; v = {}
        for r, k in w.door:
            if k in D: v[r] = min(D[k], v.get(r, 1e9))
        m = max(((a, i) for i, a in v.items()), default=(0, '')); out.append((n, *m, sum(a > B.WALK_MAX for a in v.values()), sorted(ids-set(v))))
    return out
def through_control():
    """deck 36 with stairs D closed: people forward of flight control can only walk through it. -> {room: metres to a stair}"""
    r = next(r for r in DK[-52].rooms if r.type == 'Flight control'); w = Walk(-52, more=r.fp.buffer(.75, join_style=2)); D = nx.multi_source_dijkstra_path_length(w.g, {k for k, v in w.stair.items() if v != 'Stairs D'}); out = {}
    for i, k in w.door:
        if k in D: out[i] = min(D[k], out.get(i, 1e9))
    return out
GARDEN = dict(people=60)
def garden_ways():
    """the four ways out of the garden, [(name, point inside the garden, point in the corridor)], and the longest walk: from any place on a path or lawn, around the pond and the stair towers, to the nearest way out, then to a stair"""
    from halls import GARDEN as H; return [('Aft door, starboard', (H['way_x'], H['y0']), (H['way_x'], H['y0']-.35)), ('Aft door, port', (-H['way_x'], H['y0']), (-H['way_x'], H['y0']-.35)), ('Tunnel, starboard', (H['mouth'], H['tunnel_y']), (H['mouth']-.35, H['tunnel_y'])), ('Tunnel, port', (-H['mouth'], H['tunnel_y']), (-H['mouth']+.35, H['tunnel_y']))]
LIFE = {}
def life():
    """walks of every deck: {z: dict(now = from the door, corner = from the farthest corner, shut = one stair closed, dead = dead ends)}. Kept in a file"""
    if LIFE: return LIFE
    key = hashlib.sha1(b''.join(open(f, 'rb').read() for f in (f'{G.SRC}/deck_plan.json', f'{G.SRC}/layout.json', os.path.join(HERE, '../source/corridors.py'), os.path.join(HERE, '../source/links.py'), __file__, G.__file__))).hexdigest()[:12]; f = os.path.join(HERE, f'.archlife_{key}.pkl')
    if os.path.exists(f): LIFE.update(pickle.load(open(f, 'rb'))); return LIFE
    for z in DK:
        if DK[z].paths: w = Walk(z); LIFE[z] = dict(now=w.out(), corner=corners(z, w), shut=shut(z), dead=dead_ends(z))
    [os.remove(os.path.join(HERE, q)) for q in os.listdir(HERE) if q.startswith('.archlife_')]; pickle.dump(dict(LIFE), open(f, 'wb')); return LIFE
if __name__ == '__main__':
    load(); trim(); L = life()
    for z in sorted(DK, reverse=True):
        if z in L:
            v = L[z]; m = lambda q: max(((round(a[0], 1), r) for r, a in q.items()), default=None); print(DK[z].no, 'door', m(v['now']), [(i, round(a[0], 1), a[1]) for i, a in v['now'].items() if a[0] > 60], 'corner', m(v['corner']), sum(a[0] > 60 for a in v['corner'].values()), 'dead', [(round(a[0]), a[1], a[2]) for a in v['dead']])
        w = walls(z)
    print(sum(a[0] > 60 for z in L for a in L[z]['corner'].values()), 'rooms over from the corner;', sum(len(doors(z)) for z in DK), 'doors')
