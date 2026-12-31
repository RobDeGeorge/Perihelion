"""Extract units of the battery and fuel cell rooms (tag HXU, fans HXF A and B): housing under the ceiling beside the door, inlet duct with three inlets at the highest points, cleaned air back into the corridor. No duct in a corridor.
place(D, x) = the one source for plan, detail, schedule and 3D routes."""
import math, functools, numpy as np, basis as B, mech_rooms as MR, mech_clear as MC, route as R, mech_fuel as FU
from shapely.geometry import Point, LineString, box
from shapely import affinity
from mech_model import N, duct_dp
from mech_plant import FAN_EFF, motor
V_DUCT = 6.5                                          # m/s at most in the ducts of the unit
FACE, SV_CAT, T_CARB = 1.5, 10000., .10               # m/s through the unit; m3/h of air per m3 of catalyst; s of contact in the carbon
DP = dict(inlet=15., prefilter=100., catalyst=130., carbon=110., damper=20., grille=15., makeup=10.)      # Pa, filters at their final drop
H_U, H_D = .60, .25                                   # m, height of the housing and of the inlet duct, outside
TOP = (3.40, 3.25)                                    # top of housing and duct over the floor: under the ceiling units; lower where the units hang under deep beams
Z_OUT, H_OUT, Z_IN, H_IN = 2.36, .24, .45, .30        # middle and height of the opening for the cleaned air, over the door and under the corridor ceiling at 2.60; of the make-up air, near the floor
def w_of_(q, h, v=V_DUCT): return max(.2, .05*math.ceil(q/1000/v/h/.05-1e-9))
def size_unit(q):
    """(length, width) of the housing: sections one behind the other"""
    w = max(.7, .05*math.ceil(q/1000/FACE/(H_U-.05)/.05-1e-9)+.05); a = (w-.05)*(H_U-.05); cat = q*3.6/SV_CAT/a; carb = q/1000*T_CARB/a; return .05*math.ceil((.35+.10+cat+.10+carb+.10+.85)/.05), round(w, 2), cat, carb
def inlet(rid, a, b, far):
    """place of an inlet near the end a of the duct from a to b, where its neck passes beside the deep beams"""
    bm = [(l, hw) for l, hw in MR.beams(rid)]; v = np.subtract(b[:2], a[:2]); v = v/max(np.linalg.norm(v), 1e-9); f = lambda s: (*map(float, np.add(a[:2], v*s)), a[2]); return f(next((s for s in np.arange(0., far+.01, .05) if all(l.distance(Point(f(s)[:2])) > hw+.17 for l, hw in bm)), 0.))
SIDE = {'24EP07': -1}                                  # the unit hangs on this side of the door: mirror of 24ES07, on the other side it would block the headers of module EPU-B/9
def place(D, x):
    if x.get('geo'): return x.geo
    r = D.byid[x.room]; q = x.q; t, p, n, a, y0 = MR.frame(r); inn = r.fp.buffer(-.10); L, W, cat, carb = size_unit(q); top = TOP[1] if MR.beams(r.id) else TOP[0]; far = max(float(np.dot(np.subtract(c, p), n)) for c in r.fp.exterior.coords); P = lambda u, v: tuple(map(float, p+a*u+n*v)); an = math.degrees(math.atan2(a[1], a[0])); z = r.deck.z
    rect = lambda u0, u1, v0, v1: box(0, 0, 0, 0) if u1 <= u0 else affinity.affine_transform(box(u0, v0, u1, v1), [a[0], n[0], a[1], n[1], p[0], p[1]]); w0, wa = w_of_(q, H_D), w_of_(q/2, H_D); wo, wi = w_of_(q, H_OUT, 3.5), w_of_(q, H_IN, 2.5); best = None
    for s in ((SIDE[x.room],) if x.room in SIDE else (1, -1)):
        for off in np.arange(.9, 4.01, .15):
            body = rect(*sorted((s*off, s*(off+L))), y0+.20, y0+.20+W)
            if not inn.contains(body): continue
            uo = s*(off+L+.10+wo/2); ui = s*(off-.15-w0/2); yu = y0+.20+W/2
            if not inn.contains(rect(uo-wo/2, uo+wo/2, y0+.12, y0+.20+W)): continue
            for um in sorted(np.arange(-6., 6.01, .15), key=abs):
                if abs(um-uo) >= 2.4+(wo+wi)/2 and abs(um) > .75+wi/2 and inn.buffer(.02).contains(rect(um-wi/2, um+wi/2, y0+.12, y0+.4)): break
            else: continue
            for v in np.arange(max(y0+.2+W+.35, y0+.35*(far-y0)), y0+.8*(far-y0), .2):
                U_ = [u for u in np.arange(-15, 15.01, .1) if inn.contains(rect(u-.02, u+.02, v-.3, v+.3))]
                if not U_ or not min(U_) < ui < max(U_): continue
                lo = hi = ui
                while any(abs(u-(lo-.1)) < .06 for u in U_): lo -= .1
                while any(abs(u-(hi+.1)) < .06 for u in U_): hi += .1
                lo, hi = lo+.9, hi-.9
                if hi-lo < 1.: lo, hi = min(lo, ui), max(hi, ui)
                zd = top-H_D/2; up = [(*P(ui, yu), zd), (*P(ui, v), zd)]; arm = [[(*P(ui, v), zd), (*P(e, v), zd)] for e in (lo, hi) if abs(e-ui) > .5]
                h = MC.hits(z, [(*P(s*off, yu), top-H_U/2), (*P(s*(off+L), yu), top-H_U/2)], W, H_U)+MC.hits(z, up, w0, H_D)+sum(MC.hits(z, m, wa, H_D) for m in arm)
                c = 10*h-(hi-lo)-.3*min(6., abs(um-uo))+.6*abs(v-(y0+far)/2)+.5*off
                if best is None or c < best[0]-1e-9: best = (c, N(s=s, off=off, body=body, L=L, W=W, top=top, cat=cat, carb=carb, w0=w0, wa=wa, wo=wo, wi=wi, uo=uo, um=um, ui=ui, yu=yu, v=v, lo=lo, hi=hi, up=up, arm=arm, hit=h, P=P, a=a, n=n, y0=y0, an=an, far=far, rect=rect, inl=[inlet(r.id, m[1], m[0], .75) for m in arm]+[inlet(r.id, up[1], arm[0][1] if arm else up[0], .75)]))
    assert best, (x.tag, x.room, 'no place for the extract unit'); g = best[1]
    v0, dp0 = duct_dp(q/1000, w0, H_D-.005); v1, dp1 = duct_dp(q/2000, wa, H_D-.005); g.v0, g.v1 = v0, v1; g.run = abs(g.v-g.yu)+max(abs(g.lo-g.ui), abs(g.hi-g.ui)); g.fr = dp0*abs(g.v-g.yu)+dp1*max(abs(g.lo-g.ui), abs(g.hi-g.ui)); g.fit = 1.5*.6*v0**2; g.ext = g.fr+g.fit+sum(DP.values()); g.sp = 10*math.ceil(g.ext*1.1/10); g.gap = abs(g.uo-g.um); g.zu = top-H_U
    x.sp = float(g.sp); x.kw = q/1000*g.sp/FAN_EFF/1000; x.motor = motor(x.kw); x.geo = g; return g
def heat(D):
    """catalyst heat and air temperature behind it: at the alarm level of the sensors, and at the assumed leak -> (kW, degC, kW, degC)"""
    q = next(x.q for x in D.h2 if x.use == 'fuel cell'); k = .0838*120e3; h1 = .004*q/1000/FU.H2_MIX*k; h2 = D.leak*k; t = lambda h: B.T_DB[1]+h/(1.2*1.006*q/1000); return h1, t(h1), h2, t(h2)
def runs(D, run):
    o = []
    for x in D.h2:
        g = place(D, x); z = D.byid[x.room].deck.z; P = g.P; nm = 'exhaust air'; at = lambda pts: [(u, v, z+h) for u, v, h in pts]; zu = g.top-H_U/2; add = lambda pts, w, h: o.append(run(nm, x.tag, at(pts), w, h))
        add([(*P(g.s*g.off, g.yu), zu), (*P(g.s*(g.off+g.L), g.yu), zu)], g.W, H_U); e = g.up[0]; add([(*P(g.s*g.off, g.yu), e[2]), (*P(g.ui-g.s*g.w0/2, g.yu), e[2])], min(g.w0, g.W), H_D); add([(*P(g.ui, g.yu-g.w0/2), e[2]), g.up[1]], g.w0, H_D); [add(m, g.wa, H_D) for m in g.arm]
        for q in g.inl: add([(*q[:2], g.top), (*q[:2], 3.50 if MR.beams(x.room) else 3.55)], .3, .3)      # under the flange of a deep beam, if there is one
        add([(*P(g.s*(g.off+g.L), g.yu), zu), (*P(g.uo, g.yu), zu)], g.wo, H_OUT); add([(*P(g.uo, g.yu), zu), (*P(g.uo, g.yu), Z_OUT)], g.wo, H_OUT); add([(*P(g.uo, g.yu), Z_OUT), (*P(g.uo, g.y0-.45), Z_OUT)], g.wo, H_OUT); add([(*P(g.um, g.y0+.15), Z_IN), (*P(g.um, g.y0-.45), Z_IN)], g.wi, H_IN)
    return o
ROW_C = [('Unit', 21, 'l'), ('Fans', 27, 'l'), ('Room', 19, 'l'), ('For', 20, 'l'), ('L/s', 14, 'r'), ('ACH', 11, 'r'), ('Housing L x W x H', 34, 'c'), ('Top at', 13, 'r'), ('Catalyst / carbon m', 31, 'c'), ('Main duct', 21, 'c'), ('m/s', 11, 'r'), ('Arms', 21, 'c'), ('Outlet', 21, 'c'), ('Make-up', 21, 'c'), ('Apart m', 14, 'r'), ('Static Pa', 16, 'r'), ('Fan kW', 14, 'r'), ('Motor kW', 16, 'r')]
unit = lambda x: 'HXU'+x.tag[3:]
def rows(D):
    o = []; mm = lambda w, h: f'{w*1000:.0f}x{h*1000:.0f}'
    for x in sorted(D.h2, key=lambda x: x.tag): g = place(D, x); o.append((unit(x), x.tag+'A, B', x.room, x.use, f'{x.q:,.0f}', f'{x.ach:.0f}', f'{g.L:.2f} x {g.W:.2f} x {H_U:.2f}', f'{g.top:.2f}', f'{g.cat:.2f} / {g.carb:.2f}', mm(g.w0, H_D), f'{g.v0:.1f}', mm(g.wa, H_D), mm(g.wo, H_OUT), mm(g.wi, H_IN), f'{g.gap:.1f}', f'{x.sp:.0f}', f'{x.kw:.2f}', x.motor))
    return o
def damper_rows(D):
    o = []
    for x in sorted(D.h2, key=lambda x: x.tag):
        g = place(D, x); [o.append((f'FSD-{x.room}-{k}', unit(x), w_, f'{w*1000:.0f}x{h*1000:.0f}', 'Fire and smoke, 1.5 h, in the wall to the corridor', 'Spring shut 15 s', 'Shut')) for k, w_, w, h in (('X', 'Cleaned air to the corridor', g.wo, H_OUT), ('M', 'Make-up air from the corridor', g.wi, H_IN))]
    return o
def check(D):
    G_ = [(x, place(D, x)) for x in D.h2]; return [('Extract units: inside the room, clear of trays, inlet and outlet speed in the limits', all(g.hit == 0 and D.byid[x.room].fp.buffer(-.05).contains(g.body) and g.v0 <= V_DUCT+.15 and g.gap >= 2.4 for x, g in G_), f'{len(G_)} units, {sum(g.hit for _, g in G_)} trays in the way, up to {max(g.v0 for _, g in G_):.1f} m/s, outlet and make-up {min(g.gap for _, g in G_):.1f} m apart'), ('Extract units: headroom over the floor under them at least 2.60 m', min(g.zu for _, g in G_) >= 2.6, f'{min(g.zu for _, g in G_):.2f} m')]
def draw_plan(ax, P, D, x, k):
    """unit, ducts, openings and dampers of one room on a plan in sheet metres"""
    from mech_draw import T2, t2, draw, damper, around, FIRE; from mech_plan import fmt; g = place(D, x); c, f = '#7b1fa2', '#e8d5f0'; st = lambda m, w: draw(ax, T2(LineString([p[:2] for p in m]).buffer(w/2, cap_style=2)), f, c, .18, 6.3)
    st([g.P(g.ui, g.yu-g.w0/2), g.up[1]], g.w0); [st(m, g.wa) for m in g.arm]; b = T2(g.body); st([g.P(g.s*(g.off+g.L), g.yu), g.P(g.uo+g.s*g.wo/2, g.yu)], min(g.W-.1, g.wo)); st([g.P(g.uo, g.yu), g.P(g.uo, g.y0-.45)], g.wo); draw(ax, b, '#cfb3dc', c, .35, 7.4); P.block(b)
    [draw(ax, T2(Point(q[:2]).buffer(.15, cap_style=3)), 'w', c, .25, 6.6) for q in g.inl]; d = np.array(t2(g.n)); [damper(ax, np.array(t2(g.P(u, g.y0-.12))), d, w, FIRE) for u, w in ((g.uo, g.wo), (g.um, g.wi))]
    m = b.centroid.coords[0]; P.put([x.tag+'A, B', f'{unit(x)}, {fmt(x.q)} L/s'], around(m, k, rad=(5, 8, 12, 17, 23, 30)), 1.8, c, tip=m)
def local(g, r): return affinity.affine_transform(r.fp, [-g.a[0], -g.a[1], g.n[0], g.n[1], float(np.dot(g.P(0, 0), g.a)), -float(np.dot(g.P(0, 0), g.n))])
def view(s, D, x, X, Y, w, h, sc):
    """plan of the unit in its room, the corridor below, port and starboard as they are"""
    from mech_draw import draw, line, label, dim, FIRE, SOFT, INK, T2; from sheet import leader; r = D.byid[x.room]; g = place(D, x); fp = local(g, r); b = fp.bounds; ax = s.view(X, Y, w, h, (b[0]+b[2])/2-w*sc/2000, -2.9, sc, kind='detail'); c, f = '#7b1fa2', '#e8d5f0'; bx = lambda u0, u1, v0, v1: box(min(-u0, -u1), v0, max(-u0, -u1), v1); st = lambda m, w_: draw(ax, LineString(m).buffer(w_/2, cap_style=2), f, c, .25, 6)
    draw(ax, fp.buffer(.3, join_style=2), '#c3cad0', 'none', 0, 1); draw(ax, fp, 'w', INK, .35, 1.5); draw(ax, box(b[0]-.3, -2.72, b[2]+.3, g.y0-.2).difference(fp.buffer(.3, join_style=2)), '#fbf7ec', 'none', 0, .8); label(ax, b[0]+2.2, -2.3, 'Corridor', 2.4, SOFT); draw(ax, bx(-.55, .55, g.y0-.31, g.y0+.01), 'w', '#c0392b', .25, 4); label(ax, 0, g.y0-.75, 'Door', 1.8, '#c0392b')
    st([(-g.ui, g.yu), (-g.ui, g.v)], g.w0); st([(-g.lo, g.v), (-g.hi, g.v)], g.wa); st([(-g.s*(g.off+g.L), g.yu), (-(g.uo+g.s*g.wo/2), g.yu)], min(g.W-.1, g.wo)); st([(-g.uo, g.yu), (-g.uo, g.y0-.33)], g.wo); st([(-g.ui, g.yu), (-g.s*g.off, g.yu)], min(g.w0, g.W)); st([(-g.um, g.y0+.1), (-g.um, g.y0-.33)], g.wi)
    draw(ax, bx(g.s*g.off, g.s*(g.off+g.L), g.y0+.20, g.y0+.20+g.W), '#cfb3dc', c, .45, 7); u = g.off
    for l_, n_ in ((.35, 'filter'), (.10+g.cat, 'catalyst'), (.10+g.carb, 'carbon'), (0, 'fans')): line(ax, [(-g.s*u, g.y0+.20), (-g.s*u, g.y0+.20+g.W)], c, .18, 7.2) if u > g.off else None; u += l_
    if b[3] > -2.9+h*sc/1000: label(ax, b[2]-2.5, -2.9+h*sc/1000-.4, f'room goes on for {b[3]+2.9-h*sc/1000:.1f} m', 2.0, SOFT)
    I_ = [(g.lo, g.v), (g.hi, g.v), (g.ui, g.v)]; [draw(ax, box(-u_-.15, v-.15, -u_+.15, v+.15), 'w', c, .35, 6.6) for u_, v in I_]
    for u_, w_, m, sg in ((g.uo, g.wo, 'X', -1), (g.um, g.wi, 'M', 1)): draw(ax, bx(u_-w_/2, u_+w_/2, g.y0-.24, g.y0-.10), '#fbe3e1', FIRE, .35, 8); ax.annotate('', (-u_, g.y0-1.05 if sg < 0 else g.y0-.4), (-u_, g.y0-.4 if sg < 0 else g.y0-1.05), arrowprops=dict(arrowstyle='-|>', lw=.9, color=c)); label(ax, -u_, g.y0-1.3, f'FSD-{x.room}-{m}', 1.8, FIRE)
    label(ax, -g.s*(g.off+g.L/2), g.y0+.2+g.W/2, unit(x), 2.0, box_=False); dim(ax, (min(-g.uo, -g.um), -1.75), (max(-g.uo, -g.um), -1.75), 0, 7); dim(ax, (min(-g.lo, -g.hi), g.v+.5), (max(-g.lo, -g.hi), g.v+.5), 0, 7); s.t(X+2, Y+h+2, f'{unit(x)} in {x.room}, {x.use}: {x.q:,.0f} L/s, {x.ach:.0f} air changes an hour. Plan 1:{sc}', 9, w='bold'); return ax, g
def section(s, D, x, X, Y, w, h, sc):
    from mech_draw import draw, line, label, dim, FIRE, SOFT, INK; from sheet import leader; g = place(D, x); a = s.view(X, Y, w, h, -4.6, -.55, sc, kind='section'); c, f = '#7b1fa2', '#e8d5f0'; y0 = 0.; e = min(g.far-g.y0, w*sc/1000-5.6); V = g.v-g.y0; vu = g.yu-g.y0
    draw(a, box(-3.0, -.30, e, 0), '#9aa4ac', INK, .35, 2); draw(a, box(-3.0, 3.70, e, 4.0), '#9aa4ac', INK, .35, 2); draw(a, box(-.30, 0, 0, 3.70), '#c3cad0', INK, .35, 2); draw(a, box(-3.0, 0, -2.9, 3.7), '#c3cad0', INK, .25, 2); draw(a, box(-2.9, 2.60, -.30, 2.63), '#f3efe2', INK, .18, 2); draw(a, box(-2.88, 2.82, -.32, 3.68), '#f4f7fa', SOFT, .13, 2.5, ls=(0, (4, 2))); label(a, -1.6, 3.25, 'mains of all trades', 1.8, SOFT); label(a, -1.6, 1.3, 'Corridor', 2.4, SOFT)
    zd = g.top-H_D/2; draw(a, box(vu-g.w0/2, zd-H_D/2, V+g.wa/2, zd+H_D/2), f, c, .3, 4); draw(a, box(V-g.wa/2, zd-H_D/2, V+g.wa/2, zd+H_D/2), 'w', c, .3, 4.5); draw(a, box(V-.15, zd+H_D/2, V+.15, 3.55), f, c, .3, 4.5); line(a, [(V-.15, 3.55), (V+.15, 3.55)], c, .6, 5, (0, (1.5, 1))); draw(a, box(.20, g.top-H_U, .20+g.W, g.top), '#cfb3dc', c, .45, 6); label(a, .20+g.W/2, g.top-H_U/2, unit(x), 2.0, box_=False)
    wd = min(.4, g.W); draw(a, box(vu-H_OUT/2, Z_OUT-H_OUT/2, vu+H_OUT/2, g.top-H_U), f, c, .3, 5); draw(a, box(-.33, Z_OUT-H_OUT/2, vu+H_OUT/2, Z_OUT+H_OUT/2), f, c, .3, 5.1); draw(a, box(-.33, Z_IN-H_IN/2, .1, Z_IN+H_IN/2), f, c, .3, 5); [draw(a, box(-.24, z-h_/2-.03, -.10, z+h_/2+.03), '#fbe3e1', FIRE, .35, 6) for z, h_ in ((Z_OUT, H_OUT), (Z_IN, H_IN))]
    [a.annotate('', q, p, arrowprops=dict(arrowstyle='-|>', lw=.9, color=c)) for p, q in (((-.4, Z_OUT), (-1.05, Z_OUT+.1)), ((-1.0, Z_IN), (-.4, Z_IN)), ((.2, Z_IN), (1.0, Z_IN+.2)), ((V-.7, 3.3), (V-.2, 3.6)), ((V+.7, 3.3), (V+.2, 3.6)))]
    for q in ((e-.4, 0, 3.70),): dim(a, (q[0], q[1]), (q[0], q[2]), 0, 7)
    dim(a, (-.8, 0), (-.8, Z_OUT-H_OUT/2), 0, 7); dim(a, (.20+g.W+.35, 0), (.20+g.W+.35, g.top-H_U), 0, 7)
    for tip, at, m in (((-.17, Z_OUT), (2.0+g.W, 1.45), f'FSD-{x.room}-X, cleaned air out, {g.wo*1000:.0f} x {H_OUT*1000:.0f}'), ((-.17, Z_IN), (2.0+g.W, .75), f'FSD-{x.room}-M, make-up air, {g.wi*1000:.0f} x {H_IN*1000:.0f}'), ((V, 3.5), (V-.2, 4.3), 'Three inlets under the slab, between the beams'), ((vu+.1, 2.6), (2.0+g.W, 2.05), 'Outlet duct, goes back to the room if gas is found behind the carbon')): leader(a, tip, at, m, 2.2)
    s.t(X+2, Y+h+2, f'Section through the corridor wall, {x.room}. 1:{sc}', 9, w='bold')
def sheet_(no, pdf):
    import mech_plant as MP; from mech_draw import INK, FIRE, SUP; from sheet import Sheet, write_csv; D = MP.design(); fc = next(x for x in D.h2 if x.use == 'fuel cell'); bt = max((x for x in D.h2 if x.room[:2] == '24' and x.use == 'battery'), key=lambda x: x.q); s = Sheet(no, 'Extract of battery and fuel cell rooms', 50, 'Unit, ducts and openings; section 1:40', where=[(D.byid[x.room].deck.z, D.byid[x.room].fp) for x in D.h2]); h1, t1, h2, t2_ = heat(D)
    view(s, D, fc, 22, 384, 520, 176, 50); view(s, D, bt, 22, 172, 300, 196, 75); section(s, D, bt, 352, 196, 320, 162, 40)
    g = place(D, fc); s.table(552, 552, [('Static pressure', 88, 'l'), ('Pa', 16, 'r')], [(f'Ducts, {g.run:.0f} m, to the far inlet', f'{g.fr:.0f}'), ('Fittings', f'{g.fit:.0f}'), *((dict(inlet='Inlet', prefilter='Filter MERV 13, dirty', catalyst='Catalyst', carbon='Carbon', damper='Fire damper', grille='Outlet grille', makeup='Make-up opening')[k], f'{v:.0f}') for k, v in DP.items()), ('With 10 %, rounded up', f'{g.sp:.0f}')], size=6.8, head=f'{unit(fc)}')
    s.table(552, 484, [('Heat of the catalyst', 58, 'l'), ('kW', 18, 'r'), ('Air after it', 28, 'r')], [('Alarm level, 0.4 %', f'{h1:.0f}', f'{t1:.0f} degC'), (f'Leak {D.leak*1000:.1f} L/s', f'{h2:.0f}', f'{t2_:.0f} degC')], size=6.8, head='Hydrogen burned'); R_ = rows(D); s.table(22, 152, ROW_C, R_, size=6.6, row=5.6, head='Units'); write_csv('mech_extract', [c[0] for c in ROW_C], R_)
    y = s.key([('#cfb3dc', '#7b1fa2', None, 'HXU extract unit under the ceiling'), ('#e8d5f0', '#7b1fa2', None, 'Ducts of the unit, welded, stainless steel'), ('w', '#7b1fa2', None, 'Inlet, looks up to the slab'), ('#fbe3e1', FIRE, None, 'FSD fire and smoke damper')], 566)
    s.notes(['#One unit for each room', 'The unit hangs beside the door. It takes the air at the highest points, cleans it and gives it to the corridor. The same air comes back into the room near the floor. So no gas duct runs through a corridor, and no main has to grow.', '#Order in the unit', 'Filter, catalyst (hydrogen and carbon monoxide), carbon with a layer for acid gas, two fans on one duct: A runs, B stands by, each with a shutter. Spark-proof, motor out of the air stream.', '#Sizes', f'Face speed {FACE} m/s. Catalyst: {SV_CAT:,.0f} m3/h of air for each m3. Carbon: {T_CARB} s of contact. Maker to confirm.', '#If gas is left behind the carbon', 'A sensor for carbon monoxide stands after the fans. Over 35 ppm, the damper to the corridor shuts and the air goes round in the room.', '#Clean agent', 'Both wall dampers shut and the fans stop for 10 min.', '#Heat', f'With hydrogen just under the alarm level the air leaves at {t1:.0f} degC, {h1:.0f} kW. The full leak would give {t2_:.0f} degC, but at 1.0 % the hydrogen valve is shut in 5 s.', '#Room', f'Keep the space of the unit free of trays and cabinets over 2.5 m: from {min(place(D, x).zu for x in D.h2):.2f} to {TOP[0]:.2f} m, and 0.8 m in front to change filters. The batteries and fuel cells are on the E sheets.', '#Outlet', f'The outlet is at {Z_OUT-H_OUT/2:.2f} to {Z_OUT+H_OUT/2:.2f} m, over the door and under the corridor ceiling at 2.60. The vanes blow up.'], y-4, size=8); s.bar(36, 160, 50); s.save(pdf)
