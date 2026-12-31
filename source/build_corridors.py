"""Walkable corridors, lifts and stairs, one GLB per section, all sharing the ship's origin. Reads layout.json from build_ship.py.
Writes corridors_<section>.glb, corridors_<section>_collider.glb and interiors.json.   usage: python build_corridors.py <texdir> <outdir> 0"""
from interior_kit import *
import corridors as K, json, glob, halls
from mathutils.geometry import tessellate_polygon
DECKS = json.load(open(f'{OUT}/layout.json')); PLAN = json.load(open(f'{OUT}/deck_plan.json'))
H, DOOR_H = K.H, 2.15
STRIPE = dict(tower=BLUE, equator=OCH, spine=RUST, reactor=(.55, .07, .05), hangar=YEL, core=(.25, .30, .33), core_fore=(.17, .38, .20), core_engine=(.55, .07, .05), core_house=(.17, .38, .20))
PROFILE = [(.06, 0), (.06, .30), (0, .36), (0, 1.16), (0, 1.30), (0, 1.92), (.30, 2.40), (.30, H)]      # (inset from the wall line, height)
for m in (HULL, FLOOR): SCALE[m] = 4.              # finer plating than the hangar
R.seed(11); _text = text
def text(*a): _text(*a, res=1)               # small signs need few triangles
TWO = lambda q, z: V((q[0], q[1], z))
class Section:
    def __init__(s, name): s.name = name; s.vis = []; s.col = []; s.items = []; s.lights = []; s.pts = []
SECT = {n: Section(n) for n in ('tower', 'equator', 'spine', 'reactor', 'hangar', 'core_fore', 'core_mid', 'core_bow', 'core_low', 'core_aft', 'core_engine', 'core_house')}

def leafmesh(name, w, c):
    s = proto(name); box(s, (0, 0, DOOR_H/2), (w, .09, DOOR_H), HULL, c, .015)
    for d in (.052, -.052):
        box(s, (0, d, 1.25), (w*.92, .02, .10), PAINT, YEL); box(s, (0, d, .32), (w*.8, .02, .34), PAINT, DARK)
        for x in (-w*.36, w*.36): box(s, (x, d, 1.7), (.05, .025, .55), PAINT, STEEL)
    return s
PRESS_LEAF = proto('PressureLeaf'); box(PRESS_LEAF, (0, 0, 1.09), (1.20, .11, 2.16), HULL, (.44, .47, .49), .010); [box(PRESS_LEAF, (e*.592, 0, 1.09), (.02, .112, 2.10), MECH, BLK) for e in (-1, 1)]
for k in (-1, 1):
    [box(PRESS_LEAF, (0, k*.060, z_), (1.0, .014, .07), PAINT, STEEL, .004) for z_ in (.38, 1.05, 1.98)]; box(PRESS_LEAF, (0, k*.058, .19), (1.04, .010, .17), PAINT, YEL); [box(PRESS_LEAF, (-.45+.15*i, k*.0635, .19), (.06, .004, .17), PAINT, BLK) for i in range(7)]
    box(PRESS_LEAF, (0, k*.060, 1.52), (.40, .016, .40), MECH, GUN, .006); box(PRESS_LEAF, (0, k*.066, 1.52), (.30, .012, .30), GLASS, OFF); box(PRESS_LEAF, (.42, k*.075, 1.22), (.04, .035, .30), PAINT, (.6, .05, .03), .008)
ROOM_LEAF, WIDE_LEAF, LIFT_LEAF = leafmesh('RoomLeaf', 1.1, GREY), leafmesh('WideLeaf', .8, GREY), leafmesh('LiftLeaf', .66, (.42, .33, .12))

def wall_run(s, c, poly, z, doors, skips, stripe):
    """dress every edge of the corridor outline with panels, ribs and light strips, leaving door openings"""
    for ring in [poly.exterior]+list(poly.interiors):
        P = [V(q) for q in list(ring.coords)[:-1]]; n = len(P)
        nor = [V((-(b-a).y, (b-a).x)).normalized() for a, b in zip(P, P[1:]+P[:1])]; mit = [(nor[i-1]+nor[i])/(1+nor[i-1].dot(nor[i])) for i in range(n)]
        for i in range(n):
            A, B = P[i], P[(i+1) % n]; L = (B-A).length; t = (B-A)/L; N_ = nor[i]
            if L < .02 or any((A+B-V(p)-V(q)).length < .1 for p, q in skips): continue
            def pt(u, d, zz): q = A+mit[i]*d if u <= 0 else B+mit[(i+1) % n]*d if u >= L else A+t*u+N_*d; return TWO(q, z+zz)
            here = sorted((((V(q['p'])-A).dot(t), q) for q in doors if abs((V(q['p'])-A).dot(N_)) < .08 and -.01 < (V(q['p'])-A).dot(t) < L+.01), key=lambda e: e[0])
            cuts = [0.]+[u+k*(q['w']/2+.16) for u, q in here for k in (-1, 1)]+[L]
            for a, b in zip(cuts[::2], cuts[1::2]):
                if b-a < .01: continue
                m = max(1, round((b-a)/2.4))
                for k in range(m):
                    u0, u1 = a+(b-a)*k/m, a+(b-a)*(k+1)/m; lit = k % 2 == 0 and u1-u0 > .8; tint = R.uniform(.9, 1.05)
                    for j, ((d0, z0), (d1, z1)) in enumerate(zip(PROFILE, PROFILE[1:])):
                        mat, cc = [(MECH, DARK), (PAINT, STEEL), (HULL, shade(WARM, .78*tint)), (PAINT, stripe), (HULL, shade(WARM, tint)), (HULL, shade(STEEL, .9)), (HULL, STEEL)][j]
                        s.face([pt(u0, d0, z0), pt(u1, d0, z0), pt(u1, d1, z1), pt(u0, d1, z1)][::-1], mat, cc)
                    if lit:                                    # light strip set into the upper chamfer
                        g = lambda u, f: (lambda q: q+(TWO(N_*.848, 0)*1.+V((0, 0, -.53)))*.012)(pt(u, .30*f, 1.92+.48*f)); s.face([g(u0+.3, .3), g(u1-.3, .3), g(u1-.3, .7), g(u0+.3, .7)][::-1], BAY)
                    if k: rib(s, pt, u0)
                q = [pt(a, .06, 0), pt(b, .06, 0), pt(b, .06, 2.7), pt(a, .06, 2.7)]; c.face(q[::-1])
            for u, q in here: (pane if q['kind'] == 'window' else doorway)(s, c, A+t*u, t, N_, z, q)
def rib(s, pt, u, w=.11, e=.07):
    f = [(d+e*(1 if zz < 1.92 or d >= .3 else .9), zz) for d, zz in PROFILE]
    for (d0, z0), (d1, z1), (b0, _), (b1, _) in zip(f, f[1:], PROFILE, PROFILE[1:]):
        s.face([pt(u-w, d1, z1), pt(u+w, d1, z1), pt(u+w, d0, z0), pt(u-w, d0, z0)], HULL, GUN)
        s.face([pt(u-w, b0, z0), pt(u-w, d0, z0), pt(u-w, d1, z1), pt(u-w, b1, z1)][::-1], HULL, GUN); s.face([pt(u+w, d0, z0), pt(u+w, b0, z0), pt(u+w, b1, z1), pt(u+w, d1, z1)][::-1], HULL, GUN)

OPEN = {r['id'] for r in PLAN['rooms'] if r['status'] in ('modelled', 'shell')}    # rooms you can walk into
def pane(s, c, p, t, n, z, q):
    """window through the corridor wall into a hall"""
    w, dep, (a, b) = q['w'], q['depth'], q['z']; T, N_ = TWO(t, 0), TWO(n, 0); up = V((0, 0, 1)); o = TWO(p, z); mid, half = (.34-dep)/2, (.34+dep)/2
    for k in (-1, 1): obox(s, o+T*k*(w/2+.08)+N_*mid, T, N_, up, .08, half, H, PAINT, OCH)
    for z0, z1 in ((0, a), (b, H)): obox(s, o+N_*mid+up*z0, T, N_, up, w/2, half, z1-z0, PAINT, shade(WARM, .8), 0, bool(z0))
    for d, e in ((.02, 1), (-.02, -1)): f = [o+T*x+N_*d+up*y for x, y in ((-w/2, a), (w/2, a), (w/2, b), (-w/2, b))]; s.face(f if (f[1]-f[0]).cross(f[2]-f[0]).dot(N_)*e > 0 else f[::-1], GLASS, OFF)
    obox(s, o+up*a, T, N_, up, .05, .05, b-a, PAINT, OCH)
    g = [o-T*(w/2+.16)+N_*.34, o+T*(w/2+.16)+N_*.34, o+T*(w/2+.16)+N_*.34+up*2.7, o-T*(w/2+.16)+N_*.34+up*2.7]; c.face(g if (g[1]-g[0]).cross(g[2]-g[0]).dot(N_) > 0 else g[::-1])
import notices
TURNING = {'23ES02': '23ES06', '23EP02': '23EP06'}      # pods that do not leave free while the bow goes to the other side (A-840), and the nearest pod room that may be used
def doorway(s, c, p, t, n, z, q):
    """hatch frame that runs from the corridor face through the wall behind it"""
    w, dep, kind = q['w'], q.get('depth', .3), q['kind']; T, N_ = TWO(t, 0), TWO(n, 0); up = V((0, 0, 1)); o = TWO(p, z); shut = kind in ('room', 'sealed') and q.get('room') not in OPEN; press = kind == 'room' and any(math.dist(p, e) < .1 for e in K.PRESS.get(z, ())); col_ = YEL if kind in ('stair', 'lift') else OCH if kind == 'open' else (.40, .43, .45) if press else GUN
    mid, half = (.34-dep)/2, (.34+dep)/2
    for k in (-1, 1): obox(s, o+T*k*(w/2+.08)+N_*mid, T, N_, up, .08, half, H, PAINT, col_)
    obox(s, o+N_*mid+up*DOOR_H, T, N_, up, w/2, half, H-DOOR_H, PAINT, col_, 0, True)
    s.face([o-T*w/2-N_*dep, o+T*w/2-N_*dep, o+T*w/2+N_*.07, o-T*w/2+N_*.07][::1], FLOOR, STEEL); c.face([o-T*(w/2+.16)-N_*dep, o+T*(w/2+.16)-N_*dep, o+T*(w/2+.16)+N_*.07, o-T*(w/2+.16)+N_*.07])
    for k in (-1, 1):                            # outer sides of the frame
        a, b = o+T*k*(w/2+.16)+N_*.05, o+T*k*(w/2+.16)+N_*.34; g = [a, b, b+up*2.7, a+up*2.7]; c.face(g if k > 0 else g[::-1])
    for k in (-1, 1):
        a, b = o+T*k*w/2-N_*dep, o+T*k*w/2+N_*.34; f_ = [a, b, b+up*2.7, a+up*2.7]; c.face(f_ if k < 0 else f_[::-1]); c.face([o+T*k*w/2+N_*.34, o+T*k*(w/2+.16)+N_*.34, o+T*k*(w/2+.16)+N_*.34+up*2.7, o+T*k*w/2+N_*.34+up*2.7][::(1 if k < 0 else -1)])
    f = o+N_*.352; right = -T                    # reading direction for someone facing the wall
    name = q['label']; big = kind in ('stair', 'lift', 'open')
    if q.get('room') and q['room'] != '01BF01': text(s, q['room'], .15, f+up*2.47, right, up, PAINT, WHT); text(s, name, min(.13, 1.15/max(1, len(name))*1.45), f+up*2.28, right, up, PAINT, WHT)
    else: text(s, name, min(.2, (w+.1)/len(name)*1.45), f+up*2.375, right, up, PAINT, BLK if big else WHT)
    if q.get('room') in TURNING: to = TURNING[q['room']]; notices.turning(s, o-right*(w/2+.16+.36)+N_*.012+up*1.66, right, to, right.y < 0)      # towards the bow
    b = o+T*(w/2+.08)+N_*.34+up*1.35; obox(s, b, up, T, N_, .11, .045, .02, RED if shut else GREEN, OFF)
    if shut or kind == 'room':                  # doors to unbuilt rooms are solid; the others slide aside (rooms.rs)
        if shut: c.face([o-T*(w/2+.16), o+T*(w/2+.16), o+T*(w/2+.16)+up*2.7, o-T*(w/2+.16)+up*2.7][::-1])
        rot = M(((T.x, N_.x, 0, 0), (T.y, N_.y, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))); ex = dict(room=q.get('room', ''), slide=0. if shut else w-.02, type=q['label'].capitalize(), width=w); tag = q.get('room', '')+('B' if q.get('second') else '') or q['label'].title().replace(' ', '')
        if w > 1.2: [cur.items.append((f'RoomDoor_{tag}_{i+1}', WIDE_LEAF, M.Translation(o+T*k*w/4-N_*.12) @ rot, dict(ex, slide=k*(w/2-.02) if ex['slide'] else 0.))) for i, k in enumerate((1, -1))]
        elif press:                                 # one leaf of 0.11 m, shut in daily use, with a valve and a gauge on both faces
            held = q['room'] in K.HELD; cur.items.append((f'RoomDoor_{tag}', PRESS_LEAF, M.Translation(o-N_*.10) @ rot, dict(ex, slide=w+.04, **({'held': True} if held else {}))))
            for e in (1, -1):
                g = o-T*(w/2+.08)+(N_*.345 if e > 0 else -N_*(dep+.005)); r_ = -T*e; nn = N_*e; obox(s, g+up*1.28, r_, up, nn, .07, .20, .012, PAINT, OFF); cyl(s, g+nn*.012+up*1.38, g+nn*.035+up*1.38, .045, None, 14, MECH, GUN); cyl(s, g+nn*.035+up*1.38, g+nn*.037+up*1.38, .038, None, 14, PAINT, WHT); obox(s, g+nn*.038+up*1.39, r_, up, nn, .004, .018, .002, PAINT, (.6, .05, .03))
                cyl(s, g+nn*.012+up*1.20, g+nn*.06+up*1.20, .016, None, 8, MECH, STEEL); obox(s, g+nn*.055+up*1.20, r_, up, nn, .05, .010, .014, PAINT, (.6, .05, .03)); text(s, 'AIR', .035, g+nn*.0135+up*1.45, r_, up, PAINT, BLK)
            text(s, 'PRESSURE DOOR'+('.  OPEN BY DAY' if held else '.  SHUTS BY ITSELF'), .045, f+up*2.185, right, up, PAINT, BLK)
        else: cur.items.append((f'RoomDoor_{tag}', ROOM_LEAF, M.Translation(o-N_*.12) @ rot, ex))

def junction(q, n, w, poly):
    """true where a side corridor opens, so a frame would stand in the way"""
    return any(poly.boundary.distance(K.Point(*(q+n*k*w/2+V((-n.y, n.x))*e))) > .05 for k in (-1, 1) for e in (-.4, 0, .4))
def flat(s, poly, z, up, mat, c):
    poly = poly.segmentize(15)                   # no needle-shaped triangles on the long decks
    rings = [[TWO(q, z) for q in list(r.coords)[:-1]] for r in [poly.exterior]+list(poly.interiors)]; pts = [q for r in rings for q in r]
    for a, b, d in tessellate_polygon(rings):
        f = [pts[a], pts[b], pts[d]]; nz = (f[1]-f[0]).cross(f[2]-f[0]).z
        if abs(nz) > .005*max((q-w).length for q in f for w in f): s.face(f if (nz > 0) == up else f[::-1], mat, c)

for d in DECKS:
    cur = SECT[d['section']]; z = d['floor']; poly = K.shape(d); k = f"{K.math.floor((92-z)/4):02d}{len(cur.vis)}"; s = proto(f'Deck{k}'); c = proto(f'DeckCollision{k}'); stripe = STRIPE[d['section']]
    flat(s, poly, z, True, FLOOR, WARM); flat(c, poly, z, True, HULL, OFF); flat(s, poly, z+H, False, HULL, shade(STEEL, .55)); wall_run(s, c, poly, z, d['doors']+[dict(q, kind='window') for q in d.get('windows', [])], d['skips'], stripe)
    cur.pts += [TWO(q, z+h) for q in poly.exterior.coords for h in (0, H)]
    for p, w, loop in d['paths']:
        p = [V(q) for q in (p+p[:1] if loop else p)]
        for a, b in zip(p, p[1:]):
            L = (b-a).length; t = (b-a)/L; n = V((-t.y, t.x)); T, N_, up = TWO(t, 0), TWO(n, 0), V((0, 0, 1)); m = max(1, round(L/6.5))
            for i in range(m): cur.lights.append(TWO(a+t*L*(i+.5)/m, z+2.1))
            box_ = TWO((a+b)/2, z+H-.14); obox(s, box_, T, N_, up, L/2, .24, .14, HULL, GUN, 0, True)           # cable duct
            for off, r, cc in ((.36, .055, RUST), (.49, .04, OCH), (-.36, .055, STEEL)): cyl(s, TWO(a+n*off, z+H-r-.02), TWO(b+n*off, z+H-r-.02), r, None, 6, PAINT, cc, False)
            u = 11.                                # pressure frames every 22 m
            while u < L-4:
                q = a+t*u; near = min([(V(e['p'])-q).length for e in d['doors']+d.get('windows', [])]+[(x-q).length for x in p]+[9.])
                if near > w/2+1.2 and not junction(q, n, w, poly) and not (z == 0 and abs(q.x) < 1 and abs(q.y-halls.COUNT) < 4) and not (d['section'] == 'equator' and any(math.dist(q, e) < 3 for _, e in K.bulk(z)+K.SINGLE.get(z, []))) and not any(math.dist(q, e) < 3 for _, e in K.MORE.get(z, [])):
                    o = TWO(q, z)
                    for k_ in (-1, 1): obox(s, o+N_*k_*(w/2-.17), T, N_, up, .16, .19, H, HULL, OCH, .0); obox(s, o+N_*k_*(w/2-.385), T, N_, up, .10, .03, H, PAINT, BLK)
                    side_ = 1 if len(s.f) % 2 else -1; display(s, ('life', 'log', 'reactor', 'comms', 'radar', 'planet')[round(q.x*7+q.y*3) % 6], o+N_*side_*(w/2-.415)+up*1.58, T*side_, up, .22, .22, 4, .014); keys(s, o+N_*side_*(w/2-.415)+up*1.27, T*side_, up, .15, .12, 3, 3, .3)      # wall terminal
                    obox(s, o+up*(H-.24), T, N_, up, .16, w/2, .24, HULL, OCH, 0, True)
                    for k_ in (-1, 1): e = [o+N_*k_*(w/2-.41)-T*.2, o+N_*k_*(w/2-.41)+T*.2]; g = [e[0], e[1], e[1]+up*2.7, e[0]+up*2.7]; c.face(g if k_ > 0 else g[::-1])
                    s.face([o-T*.16-N_*(w/2-.4)+up*.012, o+T*.16-N_*(w/2-.4)+up*.012, o+T*.16+N_*(w/2-.4)+up*.012, o-T*.16+N_*(w/2-.4)+up*.012], PAINT, YEL)
                u += 22
    # deck sign opposite the lifts
    for nm, core in K.CORES.items():
        if nm == 'Hangar' or not any(q.get('lift', '').startswith(nm) for q in d['doors']): continue
        y = core['y']+K.W
        if poly.boundary.distance(K.Point(-4.35, y)) < .02 and poly.boundary.distance(K.Point(-3.4, y)) < .02: o = V((-4.35, y-.10, z+1.62)); box(s, (-4.35, y-.045, z+1.62), (2.1, .09, .62), PAINT, GREY); text(s, f'DECK {round((92-z)/4)}', .42, o, (1, 0, 0), (0, 0, 1), PAINT, DARK); z in K.NAMES and text(s, K.NAMES[z].upper(), .13, o-V((0, 0, .85)), (1, 0, 0), (0, 0, 1), PAINT, BLK)
    cur.vis.append(s); cur.col.append(c)

# ================================================================== PRESSURE DOORS across the corridors at the bulkheads. They stand open; each half is two leaves one behind the other, so they fit into the frame
BW, BH, BD = .80, 2.25, .19; bf = proto('BulkheadFrame'); UP_ = V((0, 0, 1)); BRED = (.6, .05, .03)                          # half the clear width, clear height, half the depth of the frame. x across the corridor, y along it
for e in (-1, 1):
    for k in (-1, 1):
        box(bf, (e*(BW+K.HW+.04)/2, k*(BD-.045), H/2), (K.HW+.04-BW, .09, H), HULL, YEL); [box(bf, (e*(BW+.10+.13*i), k*(BD+.002), BH/2), (.055, .008, BH-.5), PAINT, BLK) for i in range(3)]
        box(bf, (e*(BW+.015), k*(BD-.045), BH/2), (.034, .10, BH), MECH, GUN); box(bf, (e*(BW+.27), k*(BD+.012), 1.32), (.20, .03, .34), PAINT, OFF, .006); box(bf, (e*(BW+.27), k*(BD+.03), 1.26), (.035, .05, .16), PAINT, BRED, .005); box(bf, (e*(BW+.27), k*(BD+.028), 1.44), (.10, .012, .05), GREEN)
    box(bf, (e*(BW+.47), 0, H/2), (.10, 2*BD-.1, H), MECH, BLK)
for k in (-1, 1): box(bf, (0, k*(BD-.045), (BH+H)/2), (2*BW+.02, .09, H-BH), HULL, YEL); box(bf, (0, k*(BD+.004), 2.43), (1.52, .014, .22), PAINT, (.05, .09, .16)); [cyl(bf, (e*.67, k*BD, 2.43), (e*.67, k*(BD+.05), 2.43), .05, .04, 10, RED) for e in (-1, 1)]
box(bf, (0, 0, BH+.03), (2*BW+.02, 2*BD-.18, .06), MECH, BLK); box(bf, (0, 0, .004), (2*BW, .24, .010), MECH, STEEL); [box(bf, (0, y, .010), (2*BW, .015, .012), MECH, BLK) for y in (-.05, .05)]
for k in (-1, 1): [box(bf, (-.7+.2*i, k*(BD+.16), .006), (.2, .12, .006), PAINT, (YEL, BLK)[i % 2]) for i in range(8)]
bl = proto('BulkheadLeaf'); box(bl, (0, 0, BH/2), (.42, .07, BH-.01), HULL, GREY, .008)
for k in (-1, 1): [box(bl, (0, k*.038, z_), (.34, .012, .06), PAINT, STEEL) for z_ in (.4, 1.1, 1.95)]; box(bl, (0, k*.037, 1.55), (.20, .008, .36), GLASS, OFF); box(bl, (0, k*.038, .2), (.36, .008, .2), PAINT, YEL)
# one leaf that slides into the bulkhead itself, for the corridors that run across the ship (A-844). x: to the bow, 0 in the middle of the clear way
S0, S1, SP, SH_, SD = -.60, .60, 2.02, 2.40, .175; sf = proto('SingleFrame')
for k in (-1, 1):
    box(sf, ((S1+SP)/2, k*(SD-.0225), H/2), (SP-S1, .045, H), HULL, YEL); box(sf, ((S0-.02+S1)/2, k*(SD-.0225), (SH_+H)/2), (S1-S0+.02, .045, H-SH_), HULL, YEL); box(sf, (S1+.02, k*(SD-.0225), SH_/2), (.045, .06, SH_), MECH, GUN); box(sf, (S0-.05, 0, H/2), (.10, 2*SD, H), HULL, YEL) if k > 0 else None
    [box(sf, (S1+.12+.13*i, k*(SD+.002), .55), (.055, .008, .7), PAINT, BLK) for i in range(10)]; box(sf, (1.72, k*(SD+.012), 1.36), (.20, .03, .34), PAINT, OFF, .006); box(sf, (1.72, k*(SD+.03), 1.30), (.035, .05, .16), PAINT, BRED, .005); box(sf, (1.72, k*(SD+.028), 1.48), (.10, .012, .05), GREEN)
    box(sf, (1.10, k*(SD+.004), 1.66), (.86, .012, .62), PAINT, (.05, .09, .16)); cyl(sf, (.76, k*SD, 2.27), (.76, k*(SD+.05), 2.27), .05, .04, 10, RED); [box(sf, (S0+.075+.15*i, k*(SD+.14), .006), (.15, .12, .006), PAINT, (YEL, BLK)[i % 2]) for i in range(8)]
box(sf, (SP-.02, 0, H/2), (.05, 2*SD-.08, H), MECH, BLK); box(sf, (0, 0, .004), (S1-S0, .20, .010), MECH, STEEL); [box(sf, (0, y, .010), (S1-S0, .015, .012), MECH, BLK) for y in (-.065, .065)]; box(sf, (0, 0, SH_+.01), (S1-S0, 2*SD-.08, .04), MECH, BLK)
sl = proto('SingleLeaf'); LW_ = 1.30; box(sl, (0, 0, 1.25), (LW_, .11, 2.48), HULL, GREY, .008); box(sl, (-LW_/2+.004, 0, 1.25), (.016, .112, 2.40), PAINT, YEL); [box(sl, (-LW_/2-.003, 0, .25+.3*i), (.010, .113, .14), PAINT, BLK) for i in range(8)]
for k in (-1, 1):
    box(sl, (0, k*.058, 1.00), (.70, .012, 1.30), PAINT, STEEL, .02); box(sl, (0, k*.064, 1.00), (.60, .014, 1.20), HULL, (.46, .10, .05), .02); [cyl(sl, (-.33, k*.075, z_-.07), (-.33, k*.075, z_+.07), .022, None, 8, MECH, STEEL) for z_ in (.62, 1.38)]; cyl(sl, (0, k*.07, 1.38), (0, k*.078, 1.38), .10, None, 18, GLASS, OFF); box(sl, (.20, k*.09, 1.0), (.05, .03, .26), PAINT, YEL, .008); cyl(sl, (.47, k*.055, 1.4), (.47, k*.085, 1.4), .045, None, 14, PAINT, WHT); cyl(sl, (.47, k*.055, 1.22), (.47, k*.10, 1.22), .02, None, 8, PAINT, BRED)
    box(sl, (0, k*.058, 2.05), (1.0, .012, .06), PAINT, STEEL)
SAYS = ('IF IT SHUTS: HATCH IN THE LEAF', 'NO AIR ON THE OTHER SIDE?  THEN NO', 'THE LEAF LIVES IN THIS WALL', 'IT WALKS 1.2 M A YEAR.  LET IT')
JOKES = ('IF IT SHUTS, IT IS NOT PERSONAL', 'DO NOT RACE THIS DOOR', 'NO LEANING.  NO LUNCHES', 'IT HAS NEVER LOST AN ARGUMENT', 'OPEN IS ITS FAVOURITE')
for d in DECKS:
    if d['section'] != 'equator' or d['floor'] not in K.BULK: continue
    cur = SECT['equator']; z = d['floor']; s, c = proto(f'Bulkheads{round((92-z)/4)}'), proto(f'BulkheadCollision{round((92-z)/4)}')
    for i, (name, p) in enumerate(K.bulk(z)):
        a, b = min(((V(a), V(b)) for q, w, loop in d['paths'] for a, b in zip(q, (q[1:]+q[:1]) if loop else q[1:])), key=lambda e: K.LineString([e[0], e[1]]).distance(K.Point(p))); t = (b-a).normalized(); at = M.Translation((*p, z)) @ M.Rotation(math.atan2(t.y, t.x)-math.pi/2, 4, 'Z')
        cur.items.append((f'BulkheadFrame_{name}', bf, at, {}))
        for e in (-1, 1):
            for j, (rest, run) in enumerate(((BW+.255, .84), (BW+.27, .46))): cur.items.append((f'Bulkhead_{name}_{(e+1)+j+1}', bl, at @ M.Translation((e*rest, (-.05, .05)[j], 0)), dict(shuts=-e*run, width=.42, height=BH)))      # drawn open; `shuts` is how far it runs along its own X to close
        T_ = at.to_3x3()
        for k in (-1, 1): w = lambda y, h: at @ V((0, k*(BD+y), h)); r_ = T_ @ V((-k, 0, 0)); text(s, name, .10, w(.0125, 2.465), r_, UP_, PAINT, WHT); first = name == 'PD-23-18' and abs(p[1]-280.85) < .01; print('garden bow door', name, p) if first and k < 0 else 0; [text(s, q_, .05, w(.0125, h_), r_, UP_, PAINT, YEL) for q_, h_ in (('THIS DOOR SHUTS FIRST', 2.385), ('IN AN ALARM USE THE THREE DOORS TO THE STERN', 2.315))] if first else text(s, JOKES[(i*2+(k > 0)+(z < 0)) % 5], .042, w(.0125, 2.365), r_, UP_, PAINT, YEL)      # A-608: PD-23-7 to 9 wait 160 s, this one does not
        o = V((*p, z)); X, Y = T_ @ V((1, 0, 0)), T_ @ V((0, 1, 0))
        for e in (-1, 1):
            q = [o+X*e*BW-Y*BD, o+X*e*BW+Y*BD]; ends = [o+X*e*(K.HW+.02)-Y*BD, o+X*e*(K.HW+.02)+Y*BD]
            for a, b in ((q[0], q[1]), (q[1], ends[1]), (ends[0], q[0])): g = [a, b, b+UP_*2.7, a+UP_*2.7]; m = sum(g, V())/4; g = g if (g[1]-g[0]).cross(g[2]-g[0]).dot(m-(sum(ends, V())+sum(q, V()))/4) > 0 else g[::-1]; c.face(g)
    for i, (name, p) in enumerate(K.SINGLE[z]):
        at = M.Translation((*p, z)) @ M.Rotation(math.pi/2, 4, 'Z'); T_ = at.to_3x3(); cur.items.append((f'BulkheadFrame_{name}', sf, at, {})); cur.items.append((f'Bulkhead_{name}_1', sl, at @ M.Translation((1.27, 0, 0)), dict(shuts=-1.24, width=LW_, height=2.5)))
        for k in (-1, 1):
            r_ = T_ @ V((-k, 0, 0)); w = lambda x, h: at @ V((x, k*(SD+.0125), h))
            for w_, h, q_, cc in ((name, 1.85, .11, WHT), ('PRESSURE DOOR.  KEEP CLEAR', 1.69, .048, YEL), ('HATCH IN THE LEAF OPENS BY HAND,', 1.60, .036, WHT), ('WHEN THE AIR IS EQUAL', 1.545, .036, WHT), (SAYS[(i+(k > 0)*2+(z < 0)) % 4], 1.44, .036, YEL)): text(s, w_, q_, w(1.10, h), r_, UP_, PAINT, cc)
        for lo, hi in (((S1, -SD, 0), (SP, SD, H)), ((S0-.10, -SD, 0), (S0, SD, H)), ((S0, -SD, SH_), (S1, SD, H))): c.mat(at); box(c, (V(lo)+V(hi))/2, V(hi)-V(lo)); c.mat(M())
    cur.vis.append(s); cur.col.append(c)
# the other pressure doors, on every deck: the same frame and leaves, held open. Left out where one would stand in a crossing, at a room door or before a refuge; those are listed for the drawings
LEFT = {}; PUT = set()
for d in DECKS:
    z = d['floor']
    if z not in K.MORE: continue
    cur = SECT[d['section']]; poly = K.shape(d); s = c = None; segs = [(V(a), V(b), w) for q, w, loop in d['paths'] for a, b in zip(q, (q[1:]+q[:1]) if loop else q[1:])]
    for i, (name, p) in enumerate(K.MORE[z]):
        if name in PUT or not segs: continue
        a, b, w = min(segs, key=lambda e: K.LineString([e[0], e[1]]).distance(K.Point(p)))
        if K.LineString([a, b]).distance(K.Point(p)) > .45: continue
        t = (b-a).normalized(); n = V((-t.y, t.x)); q = V(p); near = min([(V(e['p'])-q).length-e.get('w', 1.1)/2 for e in d['doors']+d.get('windows', [])]+[9.])
        why = 'a room door %.1f m away' % near if near < .75 else 'a crossing' if junction(q, n, w, poly) else 'a refuge' if any(abs(r['p'][2]-z) < .1 and math.dist(r['p'][:2], p) < 3 for r in halls.REFUGES) else 'another pressure door' if any(math.dist(p, e) < 3 for _, e in K.bulk(z)+K.SINGLE.get(z, [])) else ''
        if why and __import__('os').environ.get('SEEK'):      # SEEK=1: say where along the corridor the nearest free place is, stern first
            free = [u for u in [k*.25*sg for k in range(0, 25) for sg in (-1, 1)] if not junction(q+t*u*(1 if t.y > 0 else -1), n, w, poly) and min([(V(e['p'])-(q+t*u*(1 if t.y > 0 else -1))).length-e.get('w', 1.1)/2 for e in d['doors']+d.get('windows', [])]+[9.]) > .75]; print('SEEK', name, p, why, 'free along the ship at', free[:8])
        if why: LEFT[name] = why; continue
        LEFT.pop(name, None); PUT.add(name)
        if s is None: s, c = proto(f"Bulkheads{round((92-z)/4)}{d['section']}{len(cur.vis)}"), proto(f"BulkheadCollision{round((92-z)/4)}{d['section']}{len(cur.vis)}")
        at = M.Translation((*p, z)) @ M.Rotation(math.atan2(t.y, t.x)-math.pi/2, 4, 'Z'); cur.items.append((f'BulkheadFrame_{name}', bf, at, {})); T_ = at.to_3x3(); hw = max(K.HW, w/2)
        for e in (-1, 1):
            for j, (rest, run) in enumerate(((BW+.255, .84), (BW+.27, .46))): cur.items.append((f'Bulkhead_{name}_{(e+1)+j+1}', bl, at @ M.Translation((e*rest, (-.05, .05)[j], 0)), dict(shuts=-e*run, width=.42, height=BH)))
            if hw > K.HW+.05: s.mat(at); box(s, (e*(K.HW+.02+hw)/2, 0, H/2), (hw-K.HW-.02, 2*BD, H), HULL, YEL); s.mat(M())      # a wider corridor: the bulkhead goes on to its walls
        for k in (-1, 1): w_ = lambda y, h: at @ V((0, k*(BD+y), h)); r_ = T_ @ V((-k, 0, 0)); text(s, name, .10, w_(.0125, 2.465), r_, UP_, PAINT, WHT); text(s, JOKES[(i*2+(k > 0)) % 5], .042, w_(.0125, 2.365), r_, UP_, PAINT, YEL)
        o = V((*p, z)); X, Y = T_ @ V((1, 0, 0)), T_ @ V((0, 1, 0))
        for e in (-1, 1):
            q_ = [o+X*e*BW-Y*BD, o+X*e*BW+Y*BD]; ends = [o+X*e*(hw+.02)-Y*BD, o+X*e*(hw+.02)+Y*BD]
            for a_, b_ in ((q_[0], q_[1]), (q_[1], ends[1]), (ends[0], q_[0])): g = [a_, b_, b_+UP_*2.7, a_+UP_*2.7]; m = sum(g, V())/4; g = g if (g[1]-g[0]).cross(g[2]-g[0]).dot(m-(sum(ends, V())+sum(q_, V()))/4) > 0 else g[::-1]; c.face(g)
    if s is not None: cur.vis.append(s); cur.col.append(c)
NOWHERE = [n for z in K.MORE for n, _ in K.MORE[z] if n not in PUT and n not in LEFT]
print('pressure doors put', len(PUT), 'left out', sorted(LEFT.items()), 'no corridor there', NOWHERE)
# ================================================================== THE COUNT: gate HD-23-7 across the main corridor, leaves in build_gates.py. Nobody may be aft of it during a jump
s, c = proto('CountGate'), proto('CountGate_Collision'); y0, UP_ = halls.COUNT, V((0, 0, 1)); DRED, NAVY, WOOD = (.6, .05, .03), (.05, .09, .16), (.46, .28, .13)
for e in (-1, 1):
    box(s, (e*1.56, y0, 1.23), (1.12, .34, 2.46), HULL, YEL); box(c, (e*1.56, y0, 1.23), (1.12, .34, 2.46)); box(s, (e*1.01, y0, 1.23), (.03, .36, 2.46), HULL, GUN)
    for k in (-1, 1):                                                                      # k: 1 the bow side, -1 the side where nobody may be left
        T = V((-k, 0, 0)); o = V((e*1.56, y0+k*.176, 0))
        for w_, zz, q, cc in ((('RED LIGHT:', 1.80, .12, DRED), ('GO TO THE BOW', 1.60, .10, BLK), ('AND BE COUNTED', 1.45, .10, BLK)) if k < 0 else (('RED LIGHT:', 1.80, .12, DRED), ('STAY ON THIS', 1.60, .10, BLK), ('SIDE.  YOU ARE A', 1.45, .10, BLK), ('NUMBER NOW', 1.30, .10, BLK))): text(s, w_, q, o+UP_*zz, T, UP_, PAINT, cc)
box(s, (0, y0, (2.46+H)/2), (4.2, .34, H-2.46), HULL, YEL)
for k in (-1, 1):
    box(s, (0, y0+k*.18, 2.53), (2.0, .03, .13), PAINT, NAVY); text(s, 'THE COUNT' if k > 0 else 'WAY TO THE COUNT', .10, (0, y0+k*.197, 2.53), (-k, 0, 0), UP_, PAINT, WHT)
    for e in (-1, 1): cyl(s, (e*1.56, y0+k*.17, 2.10), (e*1.56, y0+k*.29, 2.10), .10, .08, 12, RED); cyl(s, (e*1.56, y0+k*.17, 2.10), (e*1.56, y0+k*.19, 2.10), .13, None, 12, MECH, GUN)
box(s, (1.13, y0-.19, 1.12), (.16, .04, .30), PAINT, DRED); box(s, (1.13, y0-.24, 1.12), (.04, .06, .22), MECH, STEEL); text(s, 'BY HAND, ANY TIME', .042, (1.13, y0-.213, 1.33), (1, 0, 0), UP_, PAINT, BLK)      # handle on the aft side: nobody is ever locked in with the ring
for y, dx in ((y0-2.4, 0), (y0+1.2, 0)):                                                   # line on the floor
    for i in range(8): box(s, (-1.47+.42*i, y, .012), (.30, .14, .008), PAINT, (YEL, BLK)[i % 2])
yd = y0+3.1; box(s, (-1.78, yd, .90), (.56, 1.9, .05), PAINT, WOOD); box(s, (-1.80, yd, .44), (.48, 1.8, .88), PAINT, NAVY); box(c, (-1.78, yd, .46), (.56, 1.9, .92)); text(s, 'COUNTING TEAM', .15, (-1.552, yd, .56), (0, 1, 0), UP_, PAINT, YEL); text(s, 'NO, YOU COUNT ONCE', .07, (-1.552, yd, .36), (0, 1, 0), UP_, PAINT, WHT)
display(s, 'allship', (-2.05, yd-.42, 1.32), (0, 1, 0), UP_, .74, .44); display(s, 'life', (-2.05, yd+.42, 1.32), (0, 1, 0), UP_, .74, .44); keys(s, (-1.72, yd-.42, .928), (0, 1, 0), (-1, 0, 0), .5, .2, 8, 3, .4)
cyl(s, (-1.68, yd+.30, .925), (-1.68, yd+.30, .985), .055, .05, 14, MECH, STEEL); cyl(s, (-1.68, yd+.30, .985), (-1.68, yd+.30, 1.02), .012, None, 6, MECH, STEEL); box(s, (-1.66, yd+.68, .93), (.24, .32, .012), PAINT, WHT); text(s, 'IIII IIII IIII II', .035, (-1.66, yd+.68, .938), (0, 1, 0), (-1, 0, 0), PAINT, BLK)      # clicker, and the backup system
cyl(s, (-1.12, yd-.2, 0), (-1.12, yd-.2, .62), .035, None, 8, MECH, STEEL); cyl(s, (-1.12, yd-.2, .62), (-1.12, yd-.2, .68), .18, None, 16, PAINT, DRED); cyl(s, (-1.12, yd-.2, 0), (-1.12, yd-.2, .03), .20, None, 16, MECH, GUN); cyl(c, (-1.12, yd-.2, 0), (-1.12, yd-.2, .68), .19, None, 8)
box(s, (2.06, yd, 1.46), (.05, 1.9, .82), PAINT, NAVY)                                     # board on the other wall
for w_, zz, q, cc in (('ABOARD              384', 1.74, .105, WHT), ('COUNTED            383', 1.57, .105, WHT), ('MISSING        1,  DAVE', 1.40, .105, YEL), ('CHECK THE GONDOLA FIRST', 1.18, .075, WHT)): text(s, w_, q, (2.032, yd, zz), (0, -1, 0), UP_, PAINT, cc)
for y in halls.SPINE['slots']:                                                             # the twelve doors of the cargo bays aft and fore: the same red light beside each
    for k in (-1, 1): box(s, (k*1.86, y+1.45, 2.26), (.18, .50, .24), PAINT, NAVY); cyl(s, (k*1.77, y+1.56, 2.26), (k*1.69, y+1.56, 2.26), .07, .055, 10, RED); text(s, 'JUMP', .07, (k*1.766, y+1.36, 2.30), (0, -k, 0), UP_, PAINT, WHT); text(s, 'STAY OUT', .05, (k*1.766, y+1.36, 2.21), (0, -k, 0), UP_, PAINT, YEL)
SECT['spine'].vis.append(s); SECT['spine'].col.append(c)
s, c = proto('HangarDoor'), proto('HangarDoor_Collision'); x0, y0, z0 = K.CORES['Low']['stair'], 245.675, -60.      # pressure door across the passage from the workshop to the forward corridor
for e in (-1, 1): box(s, (x0+e*1.1225, y0, z0+H/2), (.355, .35, H), HULL, YEL); box(c, (x0+e*1.12, y0, z0+1.23), (.35, .35, 2.46))
box(s, (x0, y0, z0+(2.46+H)/2), (1.89, .35, H-2.46), HULL, YEL); [text(s, t, .10, (x0, y0+k*.18, z0+2.49), (-k, 0, 0), UP_, PAINT, BLK) for k, t in ((1, 'STAIRS D.  THE QUICK WAY OUT'), (-1, 'BAYS A AND B.  THE LOUD WAY OUT'))]
SECT['hangar'].vis.append(s); SECT['hangar'].col.append(c)

# ================================================================== STAIRS AND LIFTS
car = proto('LiftCar'); q = 1.0
box(car, (0, -1.08, -.09), (2.06, 2.06, .18), FLOOR, WARM); box(car, (0, -1.08, 2.45), (2.06, 2.06, .1), HULL, STEEL); box(car, (0, -2.08, 1.2), (2.06, .08, 2.4), HULL, WARM)
for x in (-1, 1):
    box(car, (x*1.0, -1.08, 1.2), (.08, 2.06, 2.4), HULL, WARM); cyl(car, (x*.9, -1.9, 1.0), (x*.9, -.3, 1.0), .025, None, 6, PAINT, STEEL); box(car, (x*.955, -1.08, .15), (.02, 1.9, .3), PAINT, DARK); box(car, (x*.75, -.09, 1.2), (.42, .06, 2.4), HULL, STEEL)
box(car, (0, -1.08, 2.385), (1.3, 1.3, .03), BAY); display(car, 'decks', (.955, -.62, 1.55), (0, -1, 0), (0, 0, 1), .42, .42); keys(car, (.955, -.62, 1.17), (0, -1, 0), (0, 0, 1), .30, .22, 5, 3, .6); display(car, 'ship', (-.955, -1.1, 1.6), (0, 1, 0), (0, 0, 1), .92, .46); box(car, (0, -.09, 2.27), (1.1, .06, .26), HULL, STEEL)
for x in (-.35, .35): box(car, (x, -2.035, 1.25), (.5, .02, 1.7), PAINT, shade(BLUE, 1.3))
for name, (x0, y0, x1, y1), z0, z1 in K.core_boxes():
    kind, cn = name.split('_', 1); cn = cn.rsplit('_', 1)[0] if kind == 'Lift' else cn; stops = [q for q in K.CORES[cn]['stops'] if q >= z0]; cur = SECT['hangar' if cn == 'Hangar' else 'equator' if cn[-2:] in ('_S', '_P') else {'House1': 'core_house', 'House2': 'core_house', 'Down': 'core_house', 'Court': 'core_fore', 'Port': 'core_fore'}.get(cn, 'core_'+cn.lower())]; s, c = proto(name), proto(name+'_Collision'); turned = V(((x0+x1)/2, (y0+y1)/2, 0)); turned = M.Translation(turned) @ M.Rotation(math.radians(K.CORES[cn].get('turn', 0)), 4, 'Z') @ M.Translation(-turned); s.mat(turned); c.mat(turned); top = z1+2.75; xc = (x0+x1)/2
    cur.pts += [V((x0, y0, z0)), V((x1, y1, top))]; w = 1.1 if kind == 'Stairs' else 1.3; lv = list(range(z0, z1+1, 4))
    def face(pts, mat=HULL, cc=OFF, solid=True):
        s.face(pts, mat, cc)
        if solid: c.face(pts)
    m_, tint = (HULL, shade(WARM, .85)) if kind == 'Stairs' else (MECH, STEEL); bot = z0-.6 if kind == 'Lift' else z0
    for z in lv:
        a, b = (bot if z == z0 else z), (top if z == z1 else z+4)
        face([(x0, y0, a), (x0, y1, a), (x0, y1, b), (x0, y0, b)], m_, tint); face([(x1, y0, a), (x1, y1, a), (x1, y1, b), (x1, y0, b)][::-1], m_, tint); face([(x1, y0, a), (x0, y0, a), (x0, y0, b), (x1, y0, b)], m_, tint)
        gaps = [(x0, xc-w/2, a, b), (xc+w/2, x1, a, b), (xc-w/2, xc+w/2, z+DOOR_H, b)]+([(xc-w/2, xc+w/2, a, z)] if a < z else []) if z in stops else [(x0, x1, a, b)]
        for p, q, e, f in gaps: face([(p, y1, e), (q, y1, e), (q, y1, f), (p, y1, f)], m_, tint)
        if kind == 'Lift':
            for x in (x0+.12, x1-.12): box(s, (x, y0+.7, (a+b)/2), (.1, .1, b-a), PAINT, STEEL)
            box(s, (xc, y0+.04, z+3.4), (.5, .05, .08), RED)
    face([(x0, y0, bot), (x1, y0, bot), (x1, y1, bot), (x0, y1, bot)], FLOOR, WARM); s.face([(x0, y1, top), (x1, y1, top), (x1, y0, top), (x0, y0, top)], HULL, STEEL)
    if kind == 'Lift':
        cur.items.append((name, car, M.Translation((xc, y1, max(z for z in stops if z <= 0))), dict(stops=sorted(stops))))
        for z in stops:
            for k in (-1, 1): cur.items.append((f'LiftDoor_{cn}_{name[-1]}_{round((92-z)/4)}_{"R" if k > 0 else "L"}', LIFT_LEAF, M.Translation((xc+k*.325, y1+.15, z)), dict(lift=name, slide=.63*k)))
        continue
    ld = 1.05; dv = .05                         # landing depth, half thickness of the wall between flights
    for z in lv:
        up_ = z < z1; ya, yb = y1-ld, y0+ld
        if z > z0: box(s, (xc, (ya+y1)/2, z-.08), (x1-x0, ld, .16), FLOOR, STEEL)
        c.face([(x0, ya, z), (x1, ya, z), (x1, y1, z), (x0, y1, z)])
        text(s, str(round((92-z)/4)), .5, (x1-.012, y1-.52, z+1.7), (0, -1, 0), (0, 0, 1), PAINT, DARK); box(s, (xc, y1-.05, z+2.45), (1.2, .08, .1), BAY); cur.lights.append(V((xc, y1-.6, z+2.2)))
        if not up_: continue
        box(s, (xc, (y0+yb)/2, z+2-.08), (x1-x0, ld, .16), FLOOR, STEEL); c.face([(x0, y0, z+2), (x1, y0, z+2), (x1, yb, z+2), (x0, yb, z+2)]); box(s, (xc, y0+.05, z+4.3), (1.2, .08, .1), BAY)
        for (xa, xb), (p, q), za in (((xc+dv, x1), (ya, yb), z), ((x0, xc-dv), (yb, ya), z+2)):
            n = 10
            for i in range(n): y = p+(q-p)*(i+.5)/n; box(s, ((xa+xb)/2, y, za+.2*(i+1)-.03), (xb-xa, abs(q-p)/n+.03, .06), FLOOR, STEEL); f_ = p+(q-p)*i/n; g = [(xa, f_, za+.2*i-.06), (xb, f_, za+.2*i-.06), (xb, f_, za+.2*(i+1)), (xa, f_, za+.2*(i+1))]; s.face(g if q > p else g[::-1], PAINT, YEL if i in (0,) else DARK); s.face(g[::-1] if q > p else g, PAINT, DARK)
            r = [(xa, p, za), (xb, p, za), (xb, q, za+2), (xa, q, za+2)]; c.face(r if q > p else r[::-1])
            for x in (xa+.07, xb-.07): cyl(s, (x, p, za+.95), (x, q, za+2.95), .025, None, 6, PAINT, YEL)
        g = [(xc-dv, yb, z), (xc-dv, ya, z), (xc-dv, ya, z+4), (xc-dv, yb, z+4)]; face(g[::-1], HULL, GREY); g = [(xc+dv, yb, z), (xc+dv, ya, z), (xc+dv, ya, z+4), (xc+dv, yb, z+4)]; face(g, HULL, GREY)
        for y, f in ((ya, 1), (yb, -1)): g = [(xc-dv, y, z), (xc+dv, y, z), (xc+dv, y, z+4), (xc-dv, y, z+4)]; face(g[::-1] if f > 0 else g, PAINT, YEL)
    box(s, (xc, (y1-ld+y0+ld)/2, z1+.45), (.1, y1-y0-2*ld, .9), HULL, GREY)
    # guard on the top landing, over the drop beside the last flight
    ya = y1-ld
    for h in (1.05, .6): cyl(s, (xc, ya, z1+h), (x1, ya, z1+h), .03, None, 6, PAINT, YEL)
    g = [(xc, ya, z1), (x1, ya, z1), (x1, ya, z1+2), (xc, ya, z1+2)]; c.face(g); c.face(g[::-1])
    cur.vis.append(s); cur.col.append(c)

# ================================================================== EXPORT
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
B = lambda v: [round(v.x, 2), round(v.z, 2), round(-v.y, 2)]; info = []; total = 0
for n, sec in SECT.items():
    cache = {}; root = add('Corridors_'+n, None); obs = [root]+[add(s.name, mesh(s), root) for s in sec.vis]
    for nm, s, m, ex in sec.items:
        if s.name not in cache: cache[s.name] = mesh(s)
        obs.append(add(nm, cache[s.name], root, m, ex))
    export(f'{OUT}/corridors_{n}.glb', obs, export_tangents=True); T = sum(len(o.data.polygons) for o in obs if o.data); total += T
    croot = add('CorridorCollision_'+n, None); cs = [croot]+[add(s.name, mesh(s, True), croot) for s in sec.col]; export(f'{OUT}/corridors_{n}_collider.glb', cs, export_materials='NONE')
    lo, hi = V(map(min, *sec.pts)), V(map(max, *sec.pts)); a, b = B(lo), B(hi); info.append(dict(name=n, file=f'corridors_{n}.glb', collider=f'corridors_{n}_collider.glb', min=[a[0], a[1], b[2]], max=[b[0], b[1], a[2]], lights=[B(q) for q in sec.lights]))
    print(n, 'tris', T, 'nodes', len(obs), 'lights', len(sec.lights), 'collider', sum(len(o.data.polygons) for o in cs if o.data))
    for o in obs+cs: bpy.data.objects.remove(o)
info += [json.load(open(f)) for f in sorted(glob.glob(f'{OUT}/hall_*.json'))]      # the big halls stream in like corridor sections (build_reactor_hall.py, build_garden.py)
NAMES = dict(cargo_hold=('Main cargo hold', 1.7, 3), engine_hall_s=('Engine hall, starboard', 6, 99), engine_hall_p=('Engine hall, port', 6, 99), fabrication_hall=('Fabrication hall', 1.7, 3), freight_lift=('Freight lift',), garden=('Garden', 8.9, 3),
    heat_exchanger_hall_s=('Heat exchanger hall, starboard',), heat_exchanger_hall_p=('Heat exchanger hall, port',), reactor_hall=('Reactor hall',), vehicle_hold=('Vehicle hold', 6.9, 3))      # what the screen says there; half the width and the height of the corridor that passes under the hall
for q in info:
    if q['name'] in NAMES: q['label'], *u = NAMES[q['name']]; u and q.update(under=u)
if os.path.exists(f'{OUT}/interiors.json'): info += [q for q in json.load(open(f'{OUT}/interiors.json'))['sections'] if q['name'].startswith('shells_')]      # kept until build_shells.py renews them
json.dump(dict(sections=info, decks={round((92-z)/4): n for z, n in K.NAMES.items()}), open(f'{OUT}/interiors.json', 'w')); print('total tris', total)
