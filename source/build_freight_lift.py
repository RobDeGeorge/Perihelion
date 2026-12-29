"""The freight lift: a 14 x 10 m open platform between the vehicle hold (deck 29) and the main cargo hold (deck 22). The game drives it as Lift_Freight_1, see bevy_demo/src/interior.rs.
Writes interior_freight.glb, its collider and hall_freight.json.   usage: python build_freight_lift.py <texdir> <outdir> 0"""
from hall_kit import *
import json, halls
H = halls.VEH; X0, X1, Y0, Y1 = H['lift']; F, T, GY, GH, HB = H['z0'], H['top'], H['gate_y'], H['gate_h'], H['y1']; XM = (X0+X1)/2
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); ORANGE = (.82, .30, .05); sh = Sec('Freight_Shaft'); R.seed(4)
def fc(p, n, mat, c, coll=False): p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; sh.face(p, mat, c); coll and col.face(p)
for a, b in ((X0, (0,)), (X1, (0,))):                                                    # side walls, passage and shaft
    n = V((1 if a == X0 else -1, 0, 0)); k = n.x
    fc([(a, HB, F), (a, Y0, F), (a, Y0, F+GH), (a, HB, F+GH)], n, HULL, CREAM, True); fc([(a+k*.02, HB, F+1), (a+k*.02, Y0, F+1), (a+k*.02, Y0, F+1.3), (a+k*.02, HB, F+1.3)], n, PAINT, YEL)
    for i in range(7): z = F+4*i; fc([(a, Y0, z), (a, Y1, z), (a, Y1, z+4), (a, Y0, z+4)], n, HULL if i % 2 else MECH, shade(NAVY, 3.) if i % 2 else GREY); text(sh, f'{29-i}', 1.5, (a+k*.02, (Y0+Y1)/2, z+2), (0, -k if False else k, 0), UP, PAINT, WHT, 2); box(sh, (a+k*.05, (Y0+Y1)/2, z+3.7), (.1, 5, .16), BAY)
    col.face([(a, Y0, F), (a, Y1, F), (a, Y1, T), (a, Y0, T)] if k > 0 else [(a, Y0, F), (a, Y1, F), (a, Y1, T), (a, Y0, T)][::-1])
    for y in (Y0+.6, Y1-.6): box(sh, (a+k*.04, y, (F+T)/2), (.08, .24, T-F), MECH, STEEL)
for y, n, z0 in ((Y0, 1, F+GH), (Y1, -1, F)):
    N = 7
    for i in range(N):
        x = X0+2.*i; fc([(x, y, z0), (x+2, y, z0), (x+2, y, T), (x, y, T)], (0, n, 0), HULL, shade(STEEL, R.uniform(.7, .9)))
    fc([(X0, y, z0), (X1, y, z0), (X1, y, T), (X0, y, T)], (0, n, 0), HULL, GREY) if False else col.face([(X0, y, z0), (X1, y, z0), (X1, y, T), (X0, y, T)] if n < 0 else [(X0, y, z0), (X1, y, z0), (X1, y, T), (X0, y, T)][::-1])
fc([(X0, HB, F), (X1, HB, F), (X1, Y0, F), (X0, Y0, F)], UP, FLOOR, STEEL, True); fc([(X0, Y0, F-.35), (X1, Y0, F-.35), (X1, Y1, F-.35), (X0, Y1, F-.35)], UP, MECH, DARK, True); fc([(X0, Y0, F-.35), (X1, Y0, F-.35), (X1, Y0, F), (X0, Y0, F)], (0, 1, 0), MECH, DARK)
fc([(X0, HB, F+GH), (X1, HB, F+GH), (X1, Y0, F+GH), (X0, Y0, F+GH)], -UP, HULL, GREY, True); [box(sh, (x, HB+1.6, F+GH-.06), (2.4, .5, .1), BAY) for x in (X0+3, XM, X1-3)]
for i in range(28): x = X0+.5*i; fc([(x, GY-.5, F+.012), (x+.5, GY-.5, F+.012), (x+.5, GY+.3, F+.012), (x, GY+.3, F+.012)], UP, PAINT, YEL if i % 2 else BLK)
for x, y, z in ((X1-.12, HB+1.6, F+1.4),): box(sh, (x, y, z), (.2, .5, .8), PAINT, YEL, .03); cyl(sh, (x-.1, y, z+.15), (x-.16, y, z+.15), .08, None, 14, GREEN, OFF); cyl(sh, (x-.1, y, z-.15), (x-.16, y, z-.15), .08, None, 14, RED, OFF)
text(sh, 'STAND ON IT.  E UP, Q DOWN', .3, (X1-.02, HB+1.6, F+2.6), (0, -1, 0), UP, PAINT, WHT, 2) if False else text(sh, 'STAND ON IT.  E UP,  Q DOWN', .20, (X1-.02, HB+1.7, F+2.35), (0, -1, 0), UP, PAINT, NAVY, 2)
# ---- platform: origin in the middle of its bow edge, on the walking surface
W, D = X1-X0-.24, Y1-Y0-.24; pf = proto('FreightPlatform')
for i in range(7):
    for j in range(5): quad(pf, -W/2+W*i/7, -D+D*j/5, -W/2+W*(i+1)/7, -D+D*(j+1)/5, 0, FLOOR, shade(STEEL, R.uniform(.8, 1.)))
box(pf, (0, -D/2, -.17), (W, D, .32), HULL, GUN); q_ = .5
for a, b, c, d in ((-W/2, -D, W/2, -D+q_), (-W/2, -q_, W/2, 0), (-W/2, -D+q_, -W/2+q_, -q_), (W/2-q_, -D+q_, W/2, -q_)):
    n = round(max(c-a, d-b)/.95); lx = c-a > d-b
    for k in range(n): (quad(pf, a+(c-a)*k/n, b, a+(c-a)*(k+1)/n, d, .008, PAINT, YEL if k % 2 else BLK) if lx else quad(pf, a, b+(d-b)*k/n, c, b+(d-b)*(k+1)/n, .008, PAINT, YEL if k % 2 else BLK))
text(pf, 'FREIGHT LIFT', 1.4, (0, -D/2+.8, .012), (-1, 0, 0), (0, -1, 0), PAINT, YEL, 2); text(pf, 'DO NOT DANCE.  IT CAN TELL', .55, (0, -D/2-1., .012), (-1, 0, 0), (0, -1, 0), PAINT, YEL, 2)
for x in (-W/2+.3, W/2-.3): cyl(pf, (x, -.8, 0), (x, -.8, 1.1), .05, None, 8, PAINT, YEL); box(pf, (x, -.8, 1.2), (.3, .22, .3), PAINT, YEL, .03); cyl(pf, (x, -.92, 1.2), (x, -.94, 1.2), .06, None, 12, GREEN, OFF); cyl(pf, (x, -.68, 1.2), (x, -.66, 1.2), .06, None, 12, GREEN, OFF)
# ---- gate leaves, 7 m wide, two at each floor; they slide apart along x
def leaf(name, h):
    s = proto(name); w = (X1-X0)/2-.02
    for z in (.12, h-.08): box(s, (0, 0, z), (w, .12, .16), PAINT, YEL)
    for i in range(8): box(s, (-w/2+.06+(w-.12)*i/7, 0, h/2), (.10, .10, h-.2), PAINT, YEL)
    for i in range(int((h-.3)/.35)): cyl(s, (-w/2, 0, .3+.35*i), (w/2, 0, .3+.35*i), .018, None, 5, PAINT, STEEL, False)
    box(s, (0, 0, 1.5), (3.6, .14, .6), PAINT, NAVY); [text(s, 'MIND THE GAP. IT IS 28 M', .2, (0, e*.075, 1.5), (-e, 0, 0), UP, PAINT, WHT, 2) for e in (-1, 1)]; return s
lo, hi = leaf('GateLow', GH-.1), leaf('GateHigh', 2.4)

for o in list(bpy.data.objects): bpy.data.objects.remove(o)
root = add('FreightLift', None); ob = add(sh.name, mesh(sh), root); w = (X1-X0)/2
add('Lift_Freight_1', mesh(pf), root, M.Translation((XM, Y1-.12, T)), dict(stops=[F, T], half=W/2, depth=D)); ml, mh = mesh(lo), mesh(hi)
for nm, m_, y, z in (('29', ml, GY, F), ('22', mh, Y1+.35, T)):
    for k in (-1, 1): add(f'LiftDoor_Freight_1_{nm}_{"R" if k > 0 else "L"}', m_, root, M.Translation((XM+k*w/2, y, z)), dict(lift='Lift_Freight_1', slide=(w-.15)*k, half=w/2))
for n, z in (('Low', F+5.5), ('Mid', -8.)): add(f'Socket_Light_Room_Freight{n}', None, root, M.Translation((XM, HB+3. if n == 'Low' else (Y0+Y1)/2, z)))
bake_ao([ob], [], 5, 32, .4); vis = list(bpy.data.objects); print('tris', sum(len(o.data.polygons) for o in vis if o.data))
export(f'{OUT}/interior_freight.glb', vis, export_tangents=True)
croot = add('FreightCollision', None); cs = [croot, add('FreightShaftCollision', mesh(col, True), croot)]; export(f'{OUT}/interior_freight_collider.glb', cs, export_materials='NONE')
json.dump(dict(name='freight_lift', file='interior_freight.glb', collider='interior_freight_collider.glb', min=[X0, F-.35, -Y1-.4], max=[X1, T, -HB], lights=[]), open(f'{OUT}/hall_freight.json', 'w'))
