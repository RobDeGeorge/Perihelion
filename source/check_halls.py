"""No room, corridor, stair, lift or riser may stand inside a big hall, and no two built halls may share space. Quick: run it before every push that moves anything.
usage: python check_halls.py <outdir>"""
import bpy, sys, json, halls as H
from shapely.geometry import Polygon, LineString, LinearRing, box
from volumes import V
OUT = sys.argv[1]; P = json.load(open(f'{OUT}/deck_plan.json')); L = json.load(open(f'{OUT}/layout.json'))
g, v = H.GARDEN, H.VEH
bad = []
meet = lambda a0, a1, b0, b1: min(a1, b1)-max(a0, b0)
def test(what, poly, z0, z1):
    for n, b, a0, a1 in V:
        a = b.buffer(-.25 if 'Stairs_Side' in what else -.05)      # stairs E lean 0.2 m into the wall of the vehicle hold
        a = a.intersection(poly).area
        if a > .05 and meet(z0, z1, a0, a1) > .05: bad.append((n, what, round(a, 1)))
for r in P['rooms']:
    if 'riser' in r['type'] and r['floor_y'] == 0: continue                       # the closed riser shafts of the garden (build_garden.py)
    test(f"{r['id']} {r['type']}", Polygon([(q[0], -q[2]) for q in r['footprint']]), r['floor_y'], r['floor_y']+r['height'])
for d in L:
    for q, w, loop in d['paths']:
        c = (LinearRing(q) if loop else LineString(q)).buffer(w/2, cap_style=2)
        if d['floor'] == 0: c = c.difference(box(-9, g['y0'], 9, g['y1']))         # the main corridor and its tunnels under the garden's ridge
        test(f"corridor deck {round((92-d['floor'])/4)} {[[round(k) for k in p] for p in q[:2]]}", c, d['floor'], d['floor']+2.6)
import corridors as K, shaping
for n, b, z0, z1 in K.core_boxes(): V_ = [q for q in V if q[0] == 'garden']; V[:] = [q for q in V if q[0] != 'garden']; test(n, box(*b), z0, z1+2.6); V[:] = V+V_      # stairs stand in the ridge of the garden
for n, (x0, x1, y1, top, low) in shaping.RISERS.items():
    for a, b in ((low, min(top+3.4, -.1)), (28.1, top+3.4)):                       # z 0 to 28 runs in the closed shafts of the garden's ridge
        for c, d, x in (((a, v['z0']-.1, x0), (v['z0'], v['z1'], max(x0, -6.7)), (v['z1']+.1, b, x0)) if a < v['z0'] else ((a, b, x0),)):      # the wet riser narrows to 2.2 m beside the vehicle hold
            if min(b, d) > c: test(n, box(x, y1-shaping.RISER_L, x1, y1), c, min(b, d))
for i, (n, a, z0, z1) in enumerate(V):
    for m, b, c0, c1 in V[i+1:]:
        s = a.intersection(b).area
        if s > .5 and meet(z0, z1, c0, c1) > .05 and n.split()[0] != m.split()[0]: bad.append((n, m, round(s, 1)))
print('halls', len(V), 'rooms', len(P['rooms']), 'clashes', len(bad)); [print('  ', q) for q in bad]; sys.exit(bool(bad))
