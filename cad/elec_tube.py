"""Ways of sets E and T through the jump drive hall. The main corridor crosses the hall in a tube of its own (halls.JUMP) with a pressure door at each end. Side A stays above the ceiling of the corridor, side B goes under its floor in ducts with 2 h lining. Nothing passes through the bulkheads of the two doors"""
import math, halls as HL
J = HL.JUMP; Z = -1.0                                           # height of side B under the corridor floor; the tube is free from -1.4 to -0.4 there
AFT, FWD = J['y0']-1.6, J['y1']+1.6                             # side B changes level and side here, outside the end walls of the hall
MV_X, FO_X = -1.5, -1.9                                         # 13.8 kV cable B and fibre B under the floor
GATE_X, GATE_T, GATE_Z = 2.12, .60, 3.0                         # the bulkhead round a door: half its width, room kept before and behind it, its top (build_gates.py, build_jump_drive.py)
LIFT = 3.055                                                    # centre of what must climb over it: between the bulkhead and 13.8 kV cable A
FRAMES = (-190., -196.)                                         # bulkheads of the ship that fill the tube above z 2.92 and under the floor
def way_b(x, xu, z1, y1, d=0.):
    """points of a run of side B from height z1 at the end wall of the cargo bays (x, y1) under the floor to the aft side of the hall, at distance d beside the first one; the outer run stays the outer one, so they do not cross"""
    return [(x, y1, z1), (x, y1, Z), (x, FWD-d, Z), (xu, FWD-d, Z), (xu, AFT+d, Z), (x, AFT+d, Z)]
def over_gates(runs):
    """runs of the corridor void that would pass through the bulkhead of a door climb over it"""
    n = 0
    for r in runs:
        h = (r.get('h') or r['d'])/2; o = [r['pts'][0]]
        for a, b in zip(r['pts'], r['pts'][1:]):
            if abs(a[0]-b[0]) < .01 and abs(a[2]-b[2]) < .01 and abs(a[0]) < GATE_X and 0 < a[2]-h < GATE_Z:
                s = 1 if b[1] > a[1] else -1
                for g in sorted(J['gates'], key=lambda g: s*g):
                    if s*a[1] < s*g-GATE_T and s*g+GATE_T < s*b[1]: o += [[a[0], round(g-s*GATE_T, 3), a[2]], [a[0], round(g-s*GATE_T, 3), LIFT], [a[0], round(g+s*GATE_T, 3), LIFT], [a[0], round(g+s*GATE_T, 3), a[2]]]; n += 1
            o.append(b)
        r['pts'] = o
    return n
def gap():
    """distance of 13.8 kV cable A (in the corridor void, x 0.75, z 3.17) and cable B in the tube, m"""
    return math.hypot(.75-MV_X, 3.17-Z)
def fw1():
    """drawn runs of sets E and T through the front wall FW1 (y -190 to -193.5, S-150): all, and those outside the box of the main corridor, which would need a sleeve of 3.5 m"""
    import json, os; n, out = set(), []
    for q in 'ET':
        for r in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'routes', q+'.json'))):
            h = (r.get('h') or r.get('d') or 0)/2; w = (r.get('w') or r.get('d') or 0)/2
            for a, b in zip(r['pts'], r['pts'][1:]):
                if min(a[1], b[1]) < -190 and max(a[1], b[1]) > -193.5 and max(abs(a[0]), abs(b[0])) < 44:
                    n.add(r['tag']); (max(abs(a[0]), abs(b[0]))+w > 2.7 or min(a[2], b[2])-h < -1.6 or max(a[2], b[2])+h > 4.4) and out.append(r['tag'])
    return sorted(n), out
def lift_24(runs):
    """deck 24, x 69, y 314: ladder CL-24-Aa crosses the chilled water 20 mm higher, together with CHW-24 of set M (15 mm)"""
    n = 0
    for r in runs:
        if r['tag'] == 'CL-24-Aa/13':
            for p in r['pts']:
                if abs(p[2]+.624) < .002: p[2] = -.604; n += 1
    return n
