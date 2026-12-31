"""The cold space under the coolant cistern (A-296B): 120 x 85 m between the cistern's floor and the hull, full of dry nitrogen at -44 to -84 degrees. Two hatches in the floor of the lower engine plant, a tight door each, 300 m of grating walks between the posts, and at the bow end one shaft with stairs up to a cabin in the starboard heat exchanger hall.
Same origin, axes and deck grid as the shell. SIDE=S writes the space (interior_under.glb), SIDE=P the shaft (interior_under_shaft.glb), each with its collider and hall json.   usage: SIDE=S python build_under.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import os, halls, stores, hall_out
from shapely.geometry import Polygon, LineString, box as sb
from shapely.ops import unary_union, linemerge
H = halls.UNDER; X, YB, YE, TOP, W, O = H['x'], H['wall'], H['bow'], H['top'], H['walk'], H['bridge']; HX = halls.CIST['hx']; SX0, SX1, SY0, SY1 = H['shaft']; YS = H['shaft_y']; SHAFT = os.environ.get('SIDE', 'S') == 'P'
NAVY = (.05, .09, .16); DRED = (.6, .05, .03); GO = (.03, .30, .14); LAG = (.66, .67, .64); ICE = (.52, .60, .66); OXY = (.12, .32, .50); BROWN = (.50, .34, .20); XV, YV = V((1, 0, 0)), V((0, 1, 0)); ITEMS = []; SOCK = []; R.seed(296); _ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.04):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n).normalized(); r = UP.cross(n); obox(s, o, r, UP, n, w/2, h/2, d, PAINT, bg)
    for t, z, dz, *c in lines: text(s, t, min(z, .88*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def warn(s, o, n): sign(s, o, n, 1.5, .96, [('NITROGEN.  NO AIR', .16, .32, YEL), ('-44 TO -84 C EVERY DAY, WARMER WHEN', .075, .17), ('THE NITROGEN LOOP RUNS', .075, .07), ('ENTRY ONLY WITH PERMIT, AIR MEASURED,', .075, -.06), ('NEVER ALONE.  COLD BURNS THE SKIN:', .075, -.16), ('GLOVES AND FACE COVER', .075, -.26), ('IT SMELLS OF NOTHING.  THAT IS THE PROBLEM', .06, -.39, YEL)], DRED)
def wall(s, a, b, z0, z1, n, holes=(), mat=HULL, c=OFF, step=5., low=None):
    """plates from a to b (x, y); holes: (from, to, bottom, top) along the wall. low: height of the hull under a point, instead of z0"""
    a, b = V((*a, 0)), V((*b, 0)); L = (b-a).length; t = (b-a)/L; m = max(1, round(L/step)); us = sorted({round(L*i/m, 4) for i in range(m+1)} | {round(q, 4) for h in holes for q in h[:2]})
    for u0, u1 in zip(us, us[1:]):
        p, q = a+t*u0, a+t*u1; zz = sorted((h[2], h[3]) for h in holes if h[0]-1e-4 <= u0 and u1 <= h[1]+1e-4); z = None; k = shade(c, R.uniform(.9, 1.06))
        for lo, hi in [(e, f) for e, f in zip([None]+[h[1] for h in zz], [h[0] for h in zz]+[z1])]:
            f = lambda e, r: (low(e.x, e.y) if low else z0) if r is None else r
            fc(s, [p+UP*f(p, lo), q+UP*f(q, lo), q+UP*hi, p+UP*hi], n, mat, k, True)
def turned(s, a, o=(0, 0, 0)): m = M.Translation(o) @ M.Rotation(a, 4, 'Z'); s.mat(m); col.mat(m)
def straight(s): s.mat(M()); col.mat(M())
def way_x(s, x0, x1, y, z0, z1, w):
    """stairs along x"""
    turned(s, -math.pi/2, (0, y, 0)); flight(s, -w/2, w/2, x0, x1, z0, z1); straight(s)

def hull(x, y):
    """inside of the hull plate under a point"""
    P = H['plate']; z = next(lerp(a[1], b[1], (y-a[0])/(b[0]-a[0])) for a, b in zip(P, P[1:]) if y <= b[0]+1e-6); return z+max(0, abs(x)-H['knee'])*H['rise']
def grate(s, P, z):
    """a walk of grating: dark plate, bars across it, a frame, legs down to the hull and rails where the edge is free"""
    x0, y0, x1, y1 = P.bounds
    for q in (P.geoms if hasattr(P, 'geoms') else [P]):
        from shapely import constrained_delaunay_triangles as cdt
        for t in cdt(q).geoms: c = [(*p, z) for p in list(t.exterior.coords)[:3]]; fc(s, c, UP, PAINT, (.045, .05, .055), True); fc(s, [(a, b, z-.05) for a, b, _ in c], -UP, MECH, BLK)
        r = list(q.exterior.coords)
        for a, b in zip(r, r[1:]): a, b = V((*a, z)), V((*b, z)); d = (b-a).normalized(); n = V((d.y, -d.x, 0)); n = n if not q.buffer(1e-3).contains(Polygon([(a+b).xy/2+n.xy*.05+V(e) for e in ((.01, 0), (0, .01), (-.01, 0))])) else -n; obox(s, (a+b)/2-UP*.05, d, UP, n, (b-a).length/2, .07, .03, PAINT, YEL)
def bars(s, a, b, w, z):
    """bars and legs of a straight walk"""
    a, b = V((*a, z)), V((*b, z)); d = (b-a).normalized(); n = V((-d.y, d.x, 0)); L = (b-a).length
    for i in range(1, int(L/.30)): p = a+d*.30*i; fc(s, [p-n*w/2-d*.02+UP*.006, p+n*w/2-d*.02+UP*.006, p+n*w/2+d*.02+UP*.006, p-n*w/2+d*.02+UP*.006], UP, MECH, STEEL)
    for e in (-.3, -.1, .1, .3): fc(s, [a+n*(e*w-.012)+UP*.007, b+n*(e*w-.012)+UP*.007, b+n*(e*w+.012)+UP*.007, a+n*(e*w+.012)+UP*.007], UP, MECH, STEEL)
    k = max(1, round(L/4.4))
    for i in range(k):
        p = a+d*L*(i+.5)/k
        for e in (-1, 1): q = p+n*e*(w/2-.08); cyl(s, (q.x, q.y, hull(q.x, q.y)), q-UP*.05, .04, None, 6, MECH, STEEL, False)
        obox(s, p-UP*.10, n, UP, d, w/2, .05, .04, MECH, GUN)

if not SHAFT:
    sh, pp, wk, pr = [Sec('Under_'+n) for n in ('Shell', 'Pipes', 'Walks', 'Props')]
    # ============================================================== SHELL: hull plate, cistern floor, bulkheads
    xs = [-HX, -56.5, -53., -H['knee'], *[-45.+10*i for i in range(10)], H['knee'], 53., 56.5, HX]; ys = sorted({YB, -330., -326., YE, *[-381.+5*i for i in range(16)]})
    for x0, x1 in zip(xs, xs[1:]):
        for y0, y1 in zip(ys, ys[1:]):
            fc(sh, [(x, y, hull(x, y)) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], UP, HULL, shade(ICE, R.uniform(.62, .86))); fc(sh, [(x0, y0, TOP), (x1, y0, TOP), (x1, y1, TOP), (x0, y1, TOP)], -UP, HULL, shade(ICE, R.uniform(.86, 1.05)))
    for x in xs[1:-1]: [fc(sh, [(x-.03, a, hull(x-.03, a)+.012), (x+.03, a, hull(x+.03, a)+.012), (x+.03, b, hull(x+.03, b)+.012), (x-.03, b, hull(x-.03, b)+.012)], UP, MECH, GUN) for a, b in zip(ys, ys[1:])]      # welds
    wall(sh, (-HX, YB), (HX, YB), None, TOP, YV, [(HX+k*X-.4, HX+k*X+.4, W, W+1.8) for k in (-1, 1)], HULL, ICE, 5., hull); wall(sh, (-HX, YE), (HX, YE), None, TOP, -YV, (), HULL, ICE, 5., hull)
    wall(sh, (-HX, YB), (-HX, YE), None, TOP, XV, (), HULL, ICE, 5., hull); wall(sh, (HX, YB), (HX, YE), None, TOP, -XV, [(YS-.4-YB, YS+.4-YB, O, O+1.8)], HULL, ICE, 5., hull)
    XC = [-55.+10*i for i in range(12)]; YC = [halls.CIST['y0']+5+10*j for j in range(8)]      # posts under the 96 columns, down to the hull
    for i, x in enumerate(XC):
        for j, y in enumerate(YC):
            h = .75 if abs(x) == halls.CIST['heavy'] else .25; z = min(hull(x-h, y), hull(x+h, y)); box(sh, (x, y, (z+TOP)/2), (2*h, 2*h, TOP-z), HULL, GREY, .03); box(sh, (x, y, TOP-.06), (2*h+.5, 2*h+.5, .12), MECH, GUN); box(sh, (x, y, hull(abs(x)+h+.2, y)+.03), (2*h+.6, 2*h+.6, .10), MECH, GUN) if abs(x) < 49 else None; box(col, (x, y, (z+TOP)/2), (2*h, 2*h, TOP-z))
            if abs(x) < 26 or h > .5: n = V((-1 if x > 0 else 1, 0, 0)); sign(sh, V((x, y, W+1.75))+n*h, n, .42, .22, [(f'{"ABCDEFGHIJKL"[i]}{j+1}', .15, 0)], NAVY, WHT, .02)
    # ============================================================== PIPES: the nitrogen loop (M-269), oxygen over the walks, exhausts down to the belly
    def run(p, q, d, z, c, k=10): pipe(pp, [(*p, z), (*q, z)], d/2, c, PAINT, k, 9., STEEL)
    run((-48.4, -382.6), (48.4, -382.6), 1.1, -54.9, LAG, 14); run((-38.4, -381.), (38.4, -381.), 1.1, -53.4, LAG, 14)
    for s in (1, -1):
        for x, d in ((20., .7), (38., .9), (48., .7)): run((s*x, -382.6), (s*x, -309.), d, -53.4, LAG, 12); [box(pp, (s*x, y, (hull(x, y)-53.4)/2), (.16, .3, -53.4-hull(x, y)), MECH, GUN) for y in (-372., -354., -334., -314.)]; cyl(pp, (s*x, -309.2, -53.4), (s*x, -308.9, -53.4), d*.6, None, 12, MECH, GUN)
        for y in YC:
            for a, b, d in ((35.8, 38., .35), (45., 55., .2), (5., 25., .25)): run((s*a, y+.9), (s*b, y+.9), d, -53.4, LAG, 8)
        for x, r, w_ in ((13., .325, 'LIQUID OXYGEN  LO-31'), (14.2, .11, 'OXYGEN  GO-35')):
            pipe(pp, [(s*x, YB+.02, -52.), (s*x, YE-.02, -52.)], r+.12, WHT, PAINT, 12, 9., OXY); [cyl(pp, (s*x, y-.25, -52.), (s*x, y+.25, -52.), r+.13, None, 12, PAINT, OXY, False) for y in (-378., -356., -338., -316.)]; [box(pp, (s*x, y, (-52.+TOP-r-.1)/2+r*.5+.05), (.05, .05, TOP+52.-r-.1), MECH, STEEL) for y in (-374., -358., -340., -320., -306.)]
            for y in (-351., -331.): text(pp, w_, .13 if r > .2 else .09, (s*(x-(r+.13 if x < 14 else -r-.13)), y, -52.), (0, -s if x < 14 else s, 0), UP, PAINT, OXY, 2)
        for n_, x, y, r in (('EXHAUST RHV', 42., -375., .85), ('EXHAUST RHV', 42., -312., .85), ('RELIEF RF-35', 47., -376., .57), ('RELIEF RF-35', 47., -312., .57)):
            z = hull(x, y); cyl(pp, (s*x, y, z), (s*x, y, TOP), r, None, 20, PAINT, BROWN); cyl(pp, (s*x, y, z), (s*x, y, z+.18), r+.2, None, 20, MECH, GUN, False); cyl(pp, (s*x, y, TOP-.3), (s*x, y, TOP), r+.15, None, 20, MECH, GUN, False); cyl(col, (s*x, y, z), (s*x, y, TOP), r, None, 8); text(pp, n_, .16, (s*(x-r-.01), y, W+1.6), (0, -s, 0), UP, PAINT, WHT, 2)
    # ============================================================== WALKS
    BX = 56.4; L = H['link']; S_ = H['side']; bow = [(BX, YS), (BX, -322.7), (16., -303.2), (15., -303.2)]
    low = unary_union([sb(X-.45, YB, X+.45, YS+.5), sb(-X-.45, YB, -X+.45, H['end']), sb(-X, L-.5, X, L+.5), sb(X, S_-.5, 10.8, S_+.5), sb(-10.8, S_-.5, -X, S_+.5), sb(16.2, S_-.5, 44., S_+.5), sb(-44., S_-.5, -16.2, S_+.5), sb(X, YS-.5, 10.8, YS+.5), sb(16.2, YS-.5, 56.9, YS+.5), LineString(bow).buffer(.5, cap_style=2, join_style=2)]).buffer(0).simplify(.001)
    grate(wk, low, W); free = low.boundary
    for a, b in ((X, YB, ), (-X, YB)): free = free.difference(sb(a-.46, b-.01, a+.46, b+.01))
    for x, y in ((10.8, S_), (16.2, S_), (-10.8, S_), (-16.2, S_), (10.8, YS), (16.2, YS), (56.9, YS)): free = free.difference(sb(x-.01, y-.51, x+.01, y+.51))
    free = linemerge([g for g in free.geoms if g.length > .05])
    for g in getattr(free, 'geoms', [free]): c = list(g.coords); [rail(wk, (*a, W), (*b, W)) for a, b in zip(c, c[1:]) if math.dist(a, b) > .05]
    for a, b, w in (((X, YB), (X, YS), .9), ((-X, YB), (-X, H['end']), .9), ((-X, L), (X, L), 1.), ((16.2, S_), (44., S_), 1.), ((-16.2, S_), (-44., S_), 1.), ((16.2, YS), (56.9, YS), 1.), (bow[0], bow[1], 1.), (bow[1], bow[2], 1.)): bars(wk, a, b, w, W)
    for k, y in ((1, S_), (-1, S_), (1, YS)):                              # bridges over the oxygen
        a, b = 10.8, 12.3; way_x(wk, k*a, k*b, y, W, O, 1.) if k > 0 else way_x(wk, k*b, k*a, y, O, W, 1.); a, b = 16.2, 14.7; way_x(wk, k*b, k*a, y, O, W, 1.) if k > 0 else way_x(wk, k*a, k*b, y, W, O, 1.)
        p = sorted((k*12.3, k*14.7)); grate(wk, sb(p[0], y-.5, p[1], y+.5), O); bars(wk, (p[0], y), (p[1], y), 1., O); [rail(wk, (p[0], y+e*.5, O), (p[1], y+e*.5, O)) for e in (-1, 1)]; sign(wk, (k*12.35, y+.56, O+.86), (-k, 0, 0), .5, .3, [('MIND YOUR', .06, .05), ('HEAD', .1, -.06, YEL)], OXY)
    way_x(wk, 56.9, 58.4, YS, W, O, 1.); grate(wk, sb(58.4, YS-.5, HX, YS+.5), O); bars(wk, (58.4, YS), (HX, YS), 1., O); [rail(wk, (58.4, YS+e*.5, O), (HX, YS+e*.5, O)) for e in (-1, 1)]
    # No collision over the tight doors: 1.80 m is lower than the person check_walk.py sends, who ducks
    # ============================================================== CASINGS round the stairs from the plant, with the tight doors
    y0, y1 = H['hatch']; F = halls.PLANT['low'][0]; cw = H['case']; WB = YB-.3
    for k in (1, -1):
        x = k*X; box(sh, (x, (y0+WB)/2, W-.03), (2*cw, WB-y0, .06), FLOOR, STEEL); fc(col, [(x-cw, y0, W), (x+cw, y0, W), (x+cw, WB, W), (x-cw, WB, W)], UP, HULL, OFF)
        for e in (-1, 1): wall(sh, (x+e*cw, y0), (x+e*cw, WB), W, F-.3, (-e, 0, 0), (), HULL, WARM, 1.8); fc(sh, [(x+e*(cw-.004), y0, W+1.0), (x+e*(cw-.004), WB, W+1.0), (x+e*(cw-.004), WB, W+1.12), (x+e*(cw-.004), y0, W+1.12)], (-e, 0, 0), PAINT, YEL); fc(sh, [(x+e*.5, y0, F-.3), (x+e*cw, y0, F-.3), (x+e*cw, y1, F-.3), (x+e*.5, y1, F-.3)], -UP, HULL, STEEL)
        wall(sh, (x-cw, y0), (x+cw, y0), W, F-.3, YV, (), HULL, WARM); wall(sh, (x-cw, WB), (x+cw, WB), W, F-.3, -YV, [(cw-.4, cw+.4, W, W+1.8)], HULL, WARM); fc(sh, [(x-cw, y1, F-.3), (x+cw, y1, F-.3), (x+cw, WB, F-.3), (x-cw, WB, F-.3)], -UP, HULL, STEEL)
        a = y0+.2; r = 2.3; fc(sh, [(x-.5, y0, F-.01), (x+.5, y0, F-.01), (x+.5, a+.02, F-.01), (x-.5, a+.02, F-.01)], UP, FLOOR, STEEL, True); flight(sh, x-.45, x+.45, a, a+r, F, F-r); box(sh, (x, a+r+.5, F-r-.04), (2*cw, 1., .08), FLOOR, STEEL); fc(col, [(x-cw, a+r, F-r), (x+cw, a+r, F-r), (x+cw, a+r+1, F-r), (x-cw, a+r+1, F-r)], UP, HULL, OFF); flight(sh, x-.45, x+.45, a+r+1, a+2*r+1, F-r, W)
        [rail(sh, (x+e*.45, a+r, F-r), (x+e*.45, a+r+1, F-r)) for e in (-1, 1)]
        for e in (-1, 1): fc(sh, [(x+e*.4, WB, W), (x+e*.4, YB, W), (x+e*.4, YB, W+1.8), (x+e*.4, WB, W+1.8)], (-e, 0, 0), PAINT, YEL, True); box(sh, (x+e*.46, YB+.03, W+.96), (.12, .06, 1.92), PAINT, YEL); box(sh, (x+e*.46, WB-.03, W+.96), (.12, .06, 1.92), PAINT, YEL)
        fc(sh, [(x-.4, WB, W+1.8), (x+.4, WB, W+1.8), (x+.4, YB, W+1.8), (x-.4, YB, W+1.8)], -UP, PAINT, YEL); fc(sh, [(x-.4, WB, W), (x+.4, WB, W), (x+.4, YB, W), (x-.4, YB, W)], UP, FLOOR, STEEL, True); [box(sh, (x, y, W+1.86), (.80, .06, .12), PAINT, YEL) for y in (YB+.03, WB-.03)]
        sign(sh, (x, WB, W+2.42), -YV, 1.3, .66, [('NITROGEN.  NO AIR', .13, .2, YEL), ('READ THE GAUGE FIRST', .09, .04), ('PERMIT.  MASK.  A FRIEND', .09, -.09), (f'HD-35-{3 if k > 0 else 4}', .08, -.22, YEL)], DRED); warn(sh, (x+k*1.45, YB, W+1.5), YV); sign(sh, (x, YB, W+2.3), YV, 1.2, .4, [('WAY OUT', .2, .06), ('STAIRS TO THE PLANT', .08, -.11, YEL)], GO); display(sh, 'life', (x-k*.68, -388.2, W+1.5), (0, -k, 0), UP, .5, .3); box(sh, (x, YB+.02, W+2.02), (.6, .06, .08), GREEN)
        SOCK.append((f'Light_Niche_Case{"S" if k > 0 else "P"}', V((x, -388., W+2.6)))); SOCK.append((f'Light_Niche_Step{"S" if k > 0 else "P"}', V((x, -392.6, F-.7))))
    # lamps on brackets over the walks, from two circuits: every second one belongs to the other
    LAMPS = [(k*X, y) for k in (1, -1) for y in (-381., -372.5, -352.5, -334.)]+[(k*x, S_) for k in (1, -1) for x in (20., 30., 41.)]+[(x, YS) for x in (22., 32., 42., 52.)]+[(45.8, -317.6), (28., -309.), (0., L), (-X, -328.)]
    for i, (x, y) in enumerate(LAMPS): box(wk, (x, y, TOP-.10), (.22, 1.1, .16), PAINT, (YEL, WHT)[i % 2], .02); box(wk, (x, y, TOP-.19), (.16, 1.0, .04), WHITE)
    SOCK += [(f'Light_Room_{"AB"[i % 2]}{i}', V((x, y, TOP-.6))) for i, (x, y) in enumerate(LAMPS) if i in (1, 2, 5, 6, 8, 9, 11, 12, 14, 16, 18, 19)]+[('Light_Niche_Foot', V((58.6, YS, TOP-.4))), ('Light_Niche_Bow', V((19., -304.6, TOP-.5)))]
    # ============================================================== WHAT LIVES DOWN HERE
    place(pr, M.Translation((-X, H['end']-.55, W)) @ M.Rotation(math.pi, 4, 'Z'), lambda s, c: stores.penguin(s, 1)); sign(pr, (-X, H['end']+.04, W+.62), -YV, .8, .34, [('GUARD ON DUTY', .09, .07, YEL), ('HE LIKES IT HERE', .06, -.06)], NAVY)
    for t_, x in (('END OF THE WALK', -44.), ('END OF THE WALK', 44.)): k = 1 if x > 0 else -1; sign(pr, (x+k*.04, S_, W+.62), (-k, 0, 0), .8, .34, [(t_, .08, .07), ('THE HULL IS BELOW.  KEEP IT', .05, -.06, YEL)], NAVY)
    sign(pr, (15.-.04, -303.2, W+.62), (1, 0, 0), .8, .34, [('VALVE INSPECTION', .08, .07), ('KNOCK.  IT IS SHY', .055, -.06, YEL)], NAVY); sign(pr, (.0, L+.54, W+.7), -YV, 1.7, .36, [('YOU ARE UNDER A MILLION BRICKS', .09, .07), ('THEY SAY HELLO', .07, -.08, YEL)], NAVY)
    cyl(pr, (-20., YE+.5-1, TOP-.25), (-56., YE+.5-1, TOP-.25), .05, None, 8, MECH, STEEL); box(pr, (-31., YE-.5, TOP-.42), (.3, .22, .24), PAINT, WHT, .02); cyl(pr, (-31., YE-.6, TOP-.42), (-31., YE-.85, TOP-.46), .06, .08, 12, MECH, BLK); box(pr, (-31.1, YE-.62, TOP-.34), (.03, .03, .03), RED)      # camera on a rail at the port bow end
    [box(pr, (x_, y_, W+1.13), (.16, .10, .05), CLOTH, DRED, .02) for x_, y_ in ((X+.45, -349.), (X+.45, -348.7))]      # one pair of gloves that somebody misses
    E_ = 1.7; hall_out.finish('under', 'Cold space under the cistern', [sh, pp, wk, pr], ITEMS, SOCK, (-HX, H['hatch'][0], -58.), (SX0, YE, TOP), {'door': ((X, YB+7., W+E_), (X, YB, W+1.2), 16), 'long': ((X, -379., W+E_), (X, -340., W+.4), 15), 'side': ((17., S_, W+E_), (44., S_-2, W+.6), 14), 'bridge': ((X, S_+4., W+E_), (14., S_, W+.8), 15), 'case': ((X, WB-.4, W+E_), (X, y0, W+2.6), 13), 'down': ((X, y0+.4, F+E_), (X, y1+2., F-3.), 13), 'foot': ((52., YS, W+E_), (60., YS, W+1.4), 16), 'bowend': ((55., -322.2, W+E_), (20., -305., W+.6), 15), 'penguin': ((-X, -333., W+E_), (-X, -327., W+.6), 18), 'far': ((-30., S_, W+E_), (-56., S_+26, W-1.), 13)})
else:
    # ============================================================== THE SHAFT: ten flights, a landing at each turn, 27 m, and the cabin on the floor of the heat exchanger hall
    st, pr = Sec('Shaft_Stairs'), Sec('Shaft_Props'); t = .15; ax, bx, ay, by = SX0+t, SX1-t, SY0+t, SY1-t; ZH, ZC = halls.HEAT['z0'], H['cabin']; NF = 10; h = (ZH-O)/NF; LS, LN = -324.5, -321.85; GREYW = (.62, .63, .60); mx = (ax+bx)/2
    sh = st; dw, dh = .45, 2.0
    for z0, z1, c in ((O, O+1.2, NAVY), (O+1.2, ZH, GREYW), (ZH, ZH+1.2, NAVY), (ZH+1.2, ZC, GREYW)):
        wall(sh, (ax, ay), (bx, ay), z0, z1, YV, (), HULL, c, 2.); wall(sh, (ax, by), (bx, by), z0, z1, -YV, (), HULL, c, 2.)
        for x, n in ((ax, 1), (bx, -1)):                                   # both doors are on the port side: at the foot and, in the cabin, away from the footing of the heat exchanger
            q = [(YS-w_-ay, YS+w_-ay, max(z0, zz), min(z1, zz+h_)) for zz, w_, h_ in ((O, .4, 1.8), (ZH, dw, dh)) if n > 0 and min(z1, zz+h_) > max(z0, zz)]; wall(sh, (x, ay), (x, by), z0, z1, (n, 0, 0), q, HULL, c, 2.6)
    fc(sh, [(ax, ay, O), (61.8, ay, O), (61.8, by, O), (ax, by, O)], UP, FLOOR, STEEL, True); fc(sh, [(61.8, ay, O), (bx, ay, O+.35), (bx, by, O+.35), (61.8, by, O)], UP, FLOOR, YEL, True); fc(sh, [(ax, ay, ZC), (bx, ay, ZC), (bx, by, ZC), (ax, by, ZC)], -UP, HULL, WHT); fc(col, [(ax, ay, ZC), (bx, ay, ZC), (bx, by, ZC), (ax, by, ZC)], -UP, HULL, OFF)
    A, B = (ax+.06, mx-.06), (mx+.06, bx-.06); says = ('HD-35-5 IS BELOW', 'ONE FLIGHT DOWN, NINE TO GO', 'HALFWAY TO HALFWAY', 'THE LEAD RUNS BEHIND THIS WALL', 'HALFWAY', 'THE OTHER HALF IS LONGER', 'WARMER NOW?', 'BREATHE.  YOU MAY', 'NEARLY', 'CABIN')
    for i in range(NF):
        z0, z1 = O+i*h, O+(i+1)*h; x0, x1 = (A, B)[i % 2]; ya, yb = (LS, LN) if i % 2 == 0 else (LN, LS); flight(sh, x0, x1, ya, yb, z0, z1); y0, y1 = (LN, by) if i % 2 == 0 else (ay, LS)
        solid(sh, (ax, y0, z1-.10), (bx, y1, z1), HULL, GREY); quad(sh, ax, y0, bx, y1, z1+.005, FLOOR, STEEL); e, n = (by, -YV) if i % 2 == 0 else (ay, YV)
        sign(sh, (mx, e, z1+1.75), n, 1.5, .42, [(f'{round(z1-O)} M UP' if i < NF-1 else 'WAY OUT', .16, .07, WHT), (says[(i+1) % 10], .07, -.12, YEL)], GO if i % 2 else NAVY); box(sh, (mx, e+n.y*.05, z1+2.35), (.9, .10, .10), PAINT, WHT); box(sh, (mx, e+n.y*.09, z1+2.29), (.8, .06, .03), WHITE)
        i % 2 and SOCK.append((f'Light_Niche_Flight{i}', V((mx, ay+.5, z1+1.95))))
    SOCK.append(('Light_Niche_Foot', V((mx, ay+.5, O+1.95)))); rail(sh, (ax, LS, ZH), (mx-.02, LS, ZH))
    for e in (-1, 1):                                                       # passage at the foot, through the wall of the cold space
        fc(sh, [(HX, YS+e*.4, O), (ax, YS+e*.4, O), (ax, YS+e*.4, O+1.8), (HX, YS+e*.4, O+1.8)], (0, -e, 0), PAINT, YEL, True); [box(sh, (x, YS+e*.46, O+.96), (.06, .12, 1.92), PAINT, YEL) for x in (HX-.03, ax+.03)]
        fc(sh, [(ax, YS+e*dw, ZH), (SX0, YS+e*dw, ZH), (SX0, YS+e*dw, ZH+dh), (ax, YS+e*dw, ZH+dh)], (0, -e, 0), PAINT, YEL, True); [box(sh, (x, YS+e*(dw+.06), ZH+dh/2+.06), (.05, .12, dh+.12), PAINT, YEL) for x in (ax+.025,)]
    fc(sh, [(HX, YS-.4, O), (ax, YS-.4, O), (ax, YS+.4, O), (HX, YS+.4, O)], UP, FLOOR, STEEL, True); fc(sh, [(HX, YS-.4, O+1.8), (ax, YS-.4, O+1.8), (ax, YS+.4, O+1.8), (HX, YS+.4, O+1.8)], -UP, PAINT, YEL); [box(sh, (x, YS, O+1.86), (.06, .80, .12), PAINT, YEL) for x in (HX-.03, ax+.03)]
    fc(sh, [(ax, YS-dw, ZH+.004), (SX0-.06, YS-dw, ZH+.004), (SX0-.06, YS+dw, ZH+.004), (ax, YS+dw, ZH+.004)], UP, FLOOR, STEEL, True); fc(sh, [(ax, YS-dw, ZH+dh), (SX0, YS-dw, ZH+dh), (SX0, YS+dw, ZH+dh), (ax, YS+dw, ZH+dh)], -UP, PAINT, YEL, True); box(sh, (ax+.025, YS, ZH+dh+.06), (.05, 2*dw, .12), PAINT, YEL)
    # cabin from outside: 2.6 m high, red doors rail, signs
    TEAL_ = (.10, .34, .36); q = SX1, SY0, SY1; TP = ZC+.15
    wall(pr, (SX1, SY0), (SX1, SY1), ZH, TP, XV, (), HULL, TEAL_, 1.8); wall(pr, (SX0, SY0), (SX0, SY1), ZH, TP, -XV, [(YS-dw-SY0, YS+dw-SY0, ZH, ZH+dh)], HULL, TEAL_, 1.8); wall(pr, (SX0, SY0), (SX1, SY0), ZH, TP, -YV, (), HULL, TEAL_, 1.1); wall(pr, (SX0, SY1), (SX1, SY1), ZH, TP, YV, (), HULL, TEAL_, 1.1); box(pr, ((SX0+SX1)/2, (SY0+SY1)/2, TP+.04), (SX1-SX0+.16, SY1-SY0+.16, .08), PAINT, WHT)
    box(pr, (SX0-.09, YS+.45, ZH+dh+.10), (.14, 2.0, .10), MECH, GUN); [box(pr, (SX0-.03, YS+e*(dw+.05), ZH+dh/2), (.03, .10, dh), PAINT, YEL) for e in (-1, 1)]; box(pr, (SX0-.10, YS+.95, ZH+.02), (.12, 1.0, .04), MECH, GUN)
    warn(pr, (SX0, -322.4, ZH+1.62), -XV); sign(pr, (SX0, YS+.35, ZH+2.42), -XV, 2.4, .34, [('SPACE UNDER THE CISTERN  HD-29-7', .11, .05), ('137 STEPS DOWN.  THE SAME 137 COME BACK UP', .06, -.09, YEL)], NAVY); display(pr, 'life', (SX0-.03, -321.2, ZH+1.55), (0, -1, 0), UP, .5, .32); display(pr, 'service', (SX0-.03, -321.2, ZH+1.10), (0, -1, 0), UP, .5, .32); keys(pr, (SX0-.03, -321.2, ZH+.80), (0, -1, 0), UP, .4, .12, 8, 2, .4)
    box(pr, (SX0-.05, -325.72, ZH+1.45), (.10, .20, .28), PAINT, DRED, .01); cyl(pr, (SX0-.12, -325.76, ZH+1.36), (SX0-.12, -325.76, ZH+1.55), .025, None, 8, PAINT, BLK); text(pr, 'PHONE', .05, (SX0-.012, -325.72, ZH+1.66), (0, -1, 0), UP, PAINT, WHT, 2); stores.duck(pr, SX0+.4, SY1-.6, TP+.08, 1.2, 1.6)
    E_ = 1.7; hall_out.finish('under_shaft', 'Shaft from under the cistern', [st, pr], ITEMS, SOCK, (HX+.1, SY0, O), (SX1, SY1, ZC), {'foot': ((ax+.3, ay+.3, O+E_), (bx, by, O+2.2), 12), 'mid': ((bx-.3, by-.3, O+3*h+E_), (ax, ay, O+3*h+1.), 12), 'top': ((bx-.35, ay+.35, ZH+E_), (ax, by-1.5, ZH+.9), 12), 'cabin': ((SX0-4.6, YS-2.4, ZH+E_), (SX0, YS+1.6, ZH+1.3), 18)})
