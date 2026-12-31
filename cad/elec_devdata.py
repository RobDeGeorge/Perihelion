"""Devices on the list of 31 December that had no power, signal or data: airlocks, pressure doors, sensor bays, hangar mouths, docking collars, pads, shutters of the windows, outside lights. Data only; sheets in elec_devices.py"""
import csv, os, math, functools
from types import SimpleNamespace as N
HERE = os.path.dirname(os.path.abspath(__file__)); SCH = HERE+'/schedules'; RD = lambda n: list(csv.DictReader(open(f'{SCH}/{n}.csv', encoding='utf-8-sig')))
BULK_Y, BULK_X = (202.85, 280.85, 346.55), 66.65      # as in mech_model.py
def comp(x, y): return 'A' if y < BULK_Y[0]-.5 else 'B' if y > BULK_Y[2]+.5 else 'S' if x > BULK_X+1 else 'P' if x < -BULK_X-1 else 'M' if y < BULK_Y[1]-.5 else 'D'
def zone(d):
    """pressure zone whose breaker feeds the magnets of a door: decks 23 and 24 by the zones of set C (a door in a bulkhead belongs to the zone in front of it), the halls by deck and side"""
    x, y, dk = float(d['x']), float(d['y']), int(d['Deck'])
    if dk in (23, 24) and y > 130: return f'{dk}-{comp(x, y)}'
    return f'{dk}-'+('spine' if dk in (23, 26) and -200 < y < 130 and abs(x) < 60 else ('fore' if y > 0 else 'aft')+(' S' if x > 1 else ' P' if x < -1 else ''))
@functools.lru_cache(None)
def doors():
    o = []
    for q in RD('A_door_drive'):
        kw = float(q['Power from set E'].split('motor ')[-1].split(' kW')[0]) if 'no motor' not in q['Power from set E'] else 0.
        o.append(N(tag=q['Door'], x=float(q['x']), y=float(q['y']), z=float(q['z of the floor']), deck=int(q['Deck']), n=int(q['Leaves']), kw=kw, s=float(q['Seconds']), state=q['Normal state'], grp=q['Group'], frm=q['From'], to=q['To'], size=q['Clear w x h, m'], built=q['State in the 3D model'], zone=zone(q), wait='160 s' in q['Lets go when'], flood='floats' in q['Lets go when']))
    return o
@functools.lru_cache(None)
def beside():
    """{corridor door: ((part, its other doors), (part, its other doors))} from A_door_beside.csv of set A"""
    r = list(csv.reader(open(f'{HERE}/schedules/A_door_beside.csv', encoding='utf-8-sig')))[1:]; return {q[0]: ((q[2], q[3]), (q[4], q[5])) for q in r}
def follow(d):
    """parts of the corridor on both sides of a door, and all their other doors"""
    q = beside().get(d.tag); return ((q[0][0], q[1][0]), (q[0][1], q[1][1])) if q else (('zone', 'zone'), ('all of the zone', 'all of the zone'))
BOX_W = 40.      # W for relays, lamps and the 24 V supply of a door box, assumed
def box_kw(d): return (20.*d.n+BOX_W)/1000
# ---------------------------------------------------------------- airlocks: 8 rooms EVA prep, source/eva.py
LOCK = N(x0=5.55, x1=9.15, d=5.36, h=3.15, hx=7.40, hatch=(1.12, 2.00), S=1000., kw=22., p0=101.3, p1=.5, fill=5.)      # lock in the room, m; middle of the outer hatch; pump m3/h and kW, assumed; pressures kPa; minutes to fill
LOCK.v = (LOCK.x1-LOCK.x0)*LOCK.d*LOCK.h; LOCK.min = 60*LOCK.v/LOCK.S*math.log(LOCK.p0/LOCK.p1); LOCK.kg = LOCK.v*1.2; LOCK.lost = LOCK.kg*LOCK.p1/LOCK.p0
ROOMS = ('23ES01', '23ES03', '23ES05', '23ES09', '23EP01', '23EP03', '23EP05', '23EP09'); LSIDE = dict(zip(ROOMS, 'ABABBABA'))
HATCH24 = [(s*25., y, z) for s in (1, -1) for y in (-148., -98., -48., 2., 52., 102.) for z in (5.6, -7.2)]      # hatches to the outside containers, S-149
# ---------------------------------------------------------------- everything else: tag, name, kW each, class, side, room whose board feeds it, demand factor, places
G = [('SNB-34-S', 'Sensor bay starboard: lights 4, sockets 3, radar, horns and racks 8 kW', 15., 3, 'A', '23ES13', .6, [(27., 395.2, 3.)]), ('SNB-34-P', 'Sensor bay port: lights 4, sockets 3, telescopes, mirror machine, racks 8 kW', 15., 3, 'B', '23EP13', .6, [(-27., 395.2, 3.)]),
     ('SNE-34-S', 'Sensor bay starboard: emergency lights, alarms, telephone', .3, 1, 'A', '23ES13', 1., [(27., 395.2, 3.)]), ('SNE-34-P', 'Sensor bay port: emergency lights, alarms, telephone', .3, 1, 'B', '23EP13', 1., [(-27., 395.2, 3.)]),
     ('BSH-24-1', 'Bow sensor head: heating, aerial, rods; the emitter waits for its maker', 6., 2, 'A', '23ES13', .5, [(0., 405., 0.)]),
     ('NAV-24-1', 'Star camera, sun sensor and gyros at the bow, battery of 2 h', .3, 1, 'A', '23ES13', 1., [(0., 398., 0.)]), ('NAV-06-2', 'Star camera and gyros at the reactor block, battery of 2 h', .3, 1, 'B', '05RS02', 1., [(0., -268., 90.)]),
     ('CFE-38-S', 'Field at the starboard hangar mouth: our demand, not over 50 kW; battery of 3 min', 50., 4, 'A', '36HA04', 1., [(40., 217., -52.)]), ('CFE-38-P', 'Field at the port hangar mouth: our demand, not over 50 kW; battery of 3 min', 50., 4, 'B', '36HA04', 1., [(-40., 217., -52.)]),
     ('HSH-38-S', 'Leaves of the starboard mouth, from the sides: allowance to open them; size waits for set A', 30., 3, 'A', '36HA04', .02, [(40., 217., -52.)]), ('HSH-38-P', 'Leaves of the port mouth, from the sides: allowance to open them; size waits for set A', 30., 3, 'B', '36HA04', .02, [(-40., 217., -52.)]),
     ('HGT-38-1', 'Gate of the passage between the hangar bays, 10 x 6 m: motor opens it, shuts without power; kW assumed', 7.5, 3, 'A', '36HA04', .02, [(0., 217., -52.)]),
     ('DCK-23-S', 'Docking collar starboard: hatch, petals, latches, target lamps, heaters', 8., 3, 'A', '23ES03', .1, [(121., 240., 0.)]), ('DCK-23-P', 'Docking collar port: hatch, petals, latches, target lamps, heaters', 8., 3, 'B', '23EP03', .1, [(-121., 240., 0.)]),
     *[(f'HPG-38-{i+1}', f'Ground power of hangar pad {i+1}', 30., 4, 'AB'[i % 2], '36HA04', .33, [((26., 26., 26., -26., -26., -26.)[i], (199., 217., 235.)[i % 3], -60.)]) for i in range(6)],
     ('CHH-26-A', 'Hatches to the containers, starboard: 12 drives of 1.5 kW, two at a time', 18., 4, 'A', '23EN90', .1, HATCH24[:12]), ('CHH-26-B', 'Hatches to the containers, port: 12 drives of 1.5 kW, two at a time', 18., 4, 'B', '23EN90', .1, HATCH24[12:]),
     ('OLT-03-A', 'Red beacons on masts 1 and 3, 0.3 kW each', .6, 1, 'A', '03TS01', 1., [(7., 196., 131.), (-5., 191., 123.)]), ('OLT-03-B', 'Red beacons on masts 2 and 4, 0.3 kW each', .6, 1, 'B', '03TS01', 1., [(-9., 201., 117.), (0., -268., 114.)]),
     ('OLT-23-A', 'Position lights, starboard and bow: 25 of 60 W', 1.5, 1, 'A', '23ES13', 1., [(25., 500., 0.)]), ('OLT-23-B', 'Position lights, port, spine and nacelles: 24 of 60 W', 1.5, 1, 'B', '23EP13', 1., [(-25., 500., 0.)]),
     ('PCL-10-1', 'Patient call and alarm of the monitors, medbay', .2, 1, 'A', '10TS01', 1., []), ('PCL-06-1', 'Patient call, quarantine and first aid', .2, 1, 'B', '06RS01', 1., [])]
def late():
    """rows for elec_model.LATE31: tag, name, room, kW, class, side; and the demand factors"""
    o = [(f'ALP-{r}', f'Airlock {r}: vacuum pump, one lock at a time', r, LOCK.kw, 3, LSIDE[r]) for r in ROOMS]+[(f'ALC-{r}', f'Airlock {r}: control box, lamps, gauges, locks of hatch and door; battery of 2 h', r, .3, 1, LSIDE[r]) for r in ROOMS]
    o += [(t, n, r, k, c, s) for t, n, k, c, s, r, d, p in G]; w = windows(); o += [(f'WSM-{d:02d}', f'Magnets of the window shutters of deck {d}: {n} of 3 W', r, .003*n, 1, 'AB'[i % 2]) for i, (d, (n, r)) in enumerate(sorted(w.items()))]; return o
@functools.lru_cache(None)
def windows():
    """{deck: (windows, a room there)}"""
    o = {}
    for q in RD('A_windows'):
        if not q['Deck'].isdigit(): continue
        d = int(q['Deck']); n, r = o.get(d, (0, q['Room'])); o[d] = (n+int(q['Windows']), r)
    return o
DF = {'ALP-': 1/8, 'ALC-': 1., 'WSM-': 1., **{t: d for t, n, k, c, s, r, d, p in G}}
