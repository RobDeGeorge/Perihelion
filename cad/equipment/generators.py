"""Turbine generator SSTG as solids: steam turbine, gear, generator of 5,500 kW, base frame; four in place on deck 6.
Rating, places and the outline of 6.8 x 2.2 x 2.6 m: electrical set (places.json, elec_sheets.equip_of). Steam as in the machinery room of the ship model (source/mach.py, pipe STEAM). The inside is an own first design.
usage: python places.py, then python generators.py   (NOSTEP=1: check only)
Axes of one set: x along the shaft, exciter to +x, y to the service side, z = 0 on the floor."""
from kit import *
import json
MAT.update({'steel S355': (7850., (.16, .30, .33)), 'steel, cast': (7850., (.62, .56, .42)), 'steel, forged': (7850., (.50, .52, .54)), 'electrical steel': (7400., (.34, .36, .40)), 'finned tubes': (1500., (.70, .45, .25)), 'oil': (870., (.58, .40, .06))})
P = json.load(open(f'{HERE}/places.json')); KW, KVA = P['gen_kw'], P['gen_kva']; G9 = 9.81; BOX = (6.8, 2.2, 2.6); BAD = []
FEET_X = (-1.97, -.36, 1.24, 2.84)                                              # m: over the floor beams DB4, which cross the four rooms every 1.60 m (drawings session, set S)
def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value, flush=True); ok or BAD.append(what)
X = (1, 0, 0)
def turn(p, z): return revolve([(x, 0, z-r) for x, r in p], (0, 0, z), X)                  # outline (x, radius) round the shaft at height z; the seam lies at the bottom, away from the pipes
def ring(a, b, ri, ro, z): return turn([(a, ri), (b, ri), (b, ro), (a, ro)], z)
def rod(p, z): return turn([(p[0][0], 0), *p, (p[-1][0], 0)], z)
def beam(x0, x1, y, z0, h, b, tw, tf):                                                     # I-section along x
    s = [(-b/2, 0), (b/2, 0), (b/2, tf), (tw/2, tf), (tw/2, h-tf), (b/2, h-tf), (b/2, h), (-b/2, h), (-b/2, h-tf), (-tw/2, h-tf), (-tw/2, tf), (-b/2, tf)]; return prism([(x0, y+u, z0+v) for u, v in s], (x1-x0, 0, 0))
# ---- electrical size: 4 poles, 60 Hz, 1,800 rpm
RPM, HZ, POLES, V = 1800., 60., 4, 13800.; ZG, ZT = 1.15, 1.55; BORE, GAP, LC, NS, NC = .411, .011, .93, 60, 10; BAR = (.012, .070); W0, DS = .019, .090
flux = V/3**.5/(4.44*HZ*(NS/3*NC/2)*.92); Bg = flux/(2/pi*(2*pi*BORE/POLES)*LC); amps = KVA*1e3/3**.5/V; J = NC*amps/(BAR[0]*BAR[1]*1e6); AL = NS*NC*amps/(2*pi*BORE)/1e3
RC = .70; Btooth = Bg*(2*pi*BORE/NS)/((2*pi*(BORE+DS/3)/NS)-W0); Byoke = flux/2/(LC*.95*(RC-BORE-DS))
# ---- gear and steam
RPT, A_G = 8000., .40; RW, RP = A_G*RPT/(RPT+RPM), A_G*RPM/(RPT+RPM); FW = .32; Ft = KW*1.03/(RPT*pi/30)/RP; KF = Ft*1e3/(FW*1e3*2*RP*1e3)*(RW/RP+1)/(RW/RP)
H1, S1, VS = 3476., 6.73, .0355                                                            # live steam 100 bar, 540 degC: kJ/kg, kJ/kgK, m3/kg (steam tables)
HF3, SF3, HFG, SG, VG = 561.5, 1.672, 2163.5, 6.992, .606                                  # 3 bar, 133.5 degC
xs = (S1-SF3)/(SG-SF3); H2 = H1-.80*(H1-HF3-xs*HFG); MS = KW/.95/(H1-H2); QOUT = MS*(H2-HF3); EFF = KW/(MS*(H1-HF3))
VEL = lambda q, d: q/(pi*d*d/4)
def build():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); F1 = .35                        # top of the base frame
    PX = FEET_X; PY = .80
    add('Pad and shim', box((-.15, -.15, 0), (.15, .15, .05)), 'steel S355', [move((x, s*PY, 0)) for x in PX for s in (-1, 1)])
    add('Base frame, long beam HEB 300', beam(-3.35, 3.35, 0, .05, .30, .30, .011, .019), 'steel S355', [move((0, s*PY, 0)) for s in (-1, 1)])
    ym = PY-.0055-1e-3; c = prism([(-.15, -ym, 0), (.15, -ym, 0), (.15, ym, 0), (-.15, ym, 0)], (0, 0, .250)); c = cut(c, box((-.2, -ym, .019), (-.0055, ym, .231)), box((.0055, -ym, .019), (.2, ym, .231)))
    add('Base frame, cross beam', c, 'steel S355', [move((x, 0, .069)) for x in (-3.06, -1.66, -.45, 1.05, 2.55, 3.18)]); add('Base frame, top plate', box((-3.25, -.649, .320), (3.33, .649, F1)), 'steel S355')
    # ---- generator
    x0, x1 = 0., 2.80; xc = 1.40; a, b = xc-LC/2, xc+LC/2; H = .95; top = 1.95
    fr = cut(box((x0, -H, F1), (x1, H, top)), box((x0+.025, -H+.012, F1+.02), (x1-.025, H-.012, top-.012))); fr = cut(fr, cyl((x0-.1, 0, ZG), (x0+.1, 0, ZG), .24), cyl((x1-.1, 0, ZG), (x1+.1, 0, ZG), .24), box((.35, -.45, top-.1), (.75, .45, top+.1)), box((1.65, -.45, top-.1), (1.95, .45, top+.1)), box((2.2, -.30, top-.1), (2.6, .30, top+.1)))
    add('Generator, housing', fr, 'steel S355')
    rib = cut(box((0, -H+.012, F1+.02), (.025, H-.012, top-.012)), cyl((-.1, 0, ZG), (.2, 0, ZG), RC)); add('Generator, core frame', rib, 'steel S355', [move((x, 0, 0)) for x in (a+.02, xc-.0125, b-.045)])
    p = []
    for i in range(NS):
        t = 2*pi*i/NS; e, f = (math.cos(t), math.sin(t)), (-math.sin(t), math.cos(t)); q = math.sqrt(BORE**2-W0**2/4)
        for r, w in ((q, -W0/2), (BORE+DS, -W0/2), (BORE+DS, W0/2), (q, W0/2)): p.append((a-.1, r*e[0]+w*f[0], ZG+r*e[1]+w*f[1]))
    add('Generator, stator core', cut(cyl((a, 0, ZG), (b, 0, ZG), RC), prism(p, (LC+.2, 0, 0))), 'electrical steel')
    add('Generator, stator bar', box((a-.02, BORE+.010, ZG-BAR[0]/2), (b+.02, BORE+.010+BAR[1], ZG+BAR[0]/2)), 'copper', [rot((0, 0, ZG), X, 2*pi*i/NS) for i in range(NS)])
    v = NS*BAR[0]*BAR[1]*.75; te = v/(2*pi*.47*.28); add('Generator, end winding', ring(0, .28, .47-te/2, .47+te/2, ZG), 'copper', [move((a-.02-.28, 0, 0)), move((b+.02, 0, 0))])
    r = BORE-GAP; add('Generator, rotor', rod([(-.12, .125), (.30, .125), (.30, .16), (a-.18, .16), (a-.18, .33), (a, .33), (a, r), (b, r), (b, .33), (b+.18, .33), (b+.18, .16), (2.50, .16), (2.50, .125), (2.92, .125), (2.92, .10), (3.26, .10)], ZG), 'steel, forged')
    add('Generator, coupling half', ring(-.12, -.02, .125, .24, ZG), 'steel, forged'); add('Generator, bearing', ring(0, .20, .1265, .24, ZG), 'steel, cast', [gp_Trsf(), move((2.60, 0, 0))])
    add('Exciter, rotor', ring(2.95, 3.20, .10, .24, ZG), 'electrical steel'); add('Exciter, stator', ring(2.97, 3.18, .25, .34, ZG), 'electrical steel'); add('Exciter, housing', turn([(2.80, .34), (3.30, .34), (3.30, 0), (3.315, 0), (3.315, .355), (2.80, .355)], ZG), 'steel S355')
    cb = cut(box((.25, -.85, top), (2.05, .85, 2.55)), box((.255, -.845, top-.1), (2.045, .845, 2.545))); add('Cooler, housing', cb, 'steel S355'); add('Cooler, tubes with oil', box((.80, -.70, 2.02), (1.60, .70, 2.47)), 'finned tubes')
    pipe = lambda x: cut(fuse(cyl((x, .70, 2.25), (x, 1.05, 2.25), .0571), cyl((x, 1.03, 2.25), (x, 1.05, 2.25), .11)), cyl((x, .70, 2.25), (x, 1.1, 2.25), .0525)); wh = [cyl((x, .8, 2.25), (x, .9, 2.25), .0571) for x in (.95, 1.45)]
    L[-2] = Part('Cooler, housing', cut(cb, *wh), 'steel S355'); add('Cooler, oil pipe DN100', pipe(0.), 'steel 304L', [move((x, 0, 0)) for x in (.95, 1.45)])
    add('Terminal box, 13.8 kV', cut(box((2.10, -.50, top), (2.75, .50, 2.55)), box((2.104, -.496, top-.1), (2.746, .496, 2.546)), *[cyl((2.42, y, 2.4), (2.42, y, 2.7), .05) for y in (-.3, 0, .3)]), 'steel S355'); add('Terminal, bushing and bar', cyl((2.42, 0, 1.72), (2.42, 0, 2.30), .03), 'copper', [move((0, y, 0)) for y in (-.24, 0, .24)])
    add('Neutral box', cut(box((1.55, -1.09, .75), (2.25, -.95, 1.45)), box((1.553, -1.087, .753), (2.247, -.95, 1.447))), 'steel S355')
    # ---- gear, vertical offset
    gx0, gx1 = -1.25, -.35; g = cut(box((gx0, -.52, F1), (gx1, .52, 1.80)), box((gx0+.03, -.49, F1+.03), (gx1-.03, .49, 1.775)), cyl((gx1-.1, 0, ZG), (gx1+.1, 0, ZG), .20), cyl((gx0-.1, 0, ZT), (gx0+.1, 0, ZT), .13)); add('Gear, housing', g, 'steel, cast'); m = (gx0+gx1)/2; i_ = .001
    add('Gear, wheel and shaft', rod([(gx0+.04, .125), (m-FW/2, .125), (m-FW/2, RW-i_), (m+FW/2, RW-i_), (m+FW/2, .125), (-.24, .125), (-.24, .24), (-.14, .24)], ZG), 'steel, forged')
    add('Gear, pinion and shaft', rod([(-1.38, .10), (-1.30, .10), (-1.30, .060), (m-FW/2, .060), (m-FW/2, RP), (m+FW/2, RP), (m+FW/2, .060), (gx1-.04, .060)], ZT), 'steel, forged')
    add('Gear, bearing of the wheel', ring(gx1-.125, gx1, .1265, .20, ZG), 'steel, cast'); add('Gear, bearing of the wheel, inner', ring(gx0+.03, gx0+.13, .1265, .20, ZG), 'steel, cast'); add('Gear, bearing of the pinion', ring(gx0, gx0+.10, .0612, .13, ZT), 'steel, cast'); add('Gear, bearing of the pinion, inner', ring(gx1-.13, gx1-.03, .0612, .13, ZT), 'steel, cast')
    # ---- turbine: steam in at the outer end, out at the gear
    ta, tb = -2.95, -1.70; out = [(ta, .30), (ta, .42), (-2.30, .42), (-2.19, .55), (tb, .55), (tb, .16)]; inn = [(tb-.03, .16), (tb-.03, .50), (-2.14, .50), (-2.32, .345), (-2.62, .345), (-2.62, .37), (-2.86, .37), (-2.86, .30)]; cas = turn(out+inn, ZT); xe, xi = -1.935, -2.76
    port = .165; hood = box((xe-.20, -.21, ZT+.40), (xe+.20, .21, 2.16)); nz = box((xi-.085, -.605, ZT-.085), (xi+.085, -.30, ZT+.085)); hole = turn([(tb-.03, 0), *inn[1:-1], (-2.86, 0)], ZT)      # square ports: round pipes that run into the round casing do not survive STEP in every position
    cas = cut(fuse(cas, hood, nz), hole, box((xe-port, -port, ZT+.2), (xe+port, port, 2.2)), box((xi-.045, -.7, ZT-.045), (xi+.045, -.2, ZT+.045)))
    add('Turbine, exhaust pipe DN400', cut(fuse(cyl((xe, 0, 2.16), (xe, 0, 2.60), .2032), cyl((xe, 0, 2.16), (xe, 0, 2.185), .235), cyl((xe, 0, 2.56), (xe, 0, 2.60), .29)), cyl((xe, 0, 2.1), (xe, 0, 2.7), .195)), 'steel, cast')
    add('Turbine, casing', cas, 'steel, cast')
    disc = []
    for k in range(9): xk = -2.60+k*.082; rr = .27 if k < 5 else .29; disc += [(xk, .12), (xk, rr), (xk+.045, rr), (xk+.045, .12)]
    add('Turbine, rotor', rod([(-3.14, .060), (-2.84, .060), (-2.84, .12), *disc, (-1.80, .12), (-1.80, .075), (-1.56, .075), (-1.56, .10), (-1.48, .10)], ZT), 'steel, forged')
    add('Turbine, blades (ring of the same weight)', ring(0, .03, .2701, .290, ZT), 'steel, forged', [move((-2.60+k*.082+.0075, 0, 0)) for k in range(5)]); add('Turbine, blades, last four', ring(0, .03, .2901, .325, ZT), 'steel, forged', [move((-2.60+k*.082+.0075, 0, 0)) for k in range(5, 9)])
    add('Turbine, gland, steam end', ring(ta, -2.87, .0615, .2995, ZT), 'steel, cast'); add('Turbine, gland, exhaust end', ring(tb-.03, tb, .0765, .1595, ZT), 'steel, cast')
    add('Turbine, spacer of the coupling', ring(-1.48, -1.38, .06, .10, ZT), 'steel, forged')
    pd = lambda x, w, r: cut(box((x-w/2, -.24, F1), (x+w/2, .24, ZT+.16)), cyl((x-1, 0, ZT), (x+1, 0, ZT), r), box((x-w/2+.03, -.21, F1+.03), (x+w/2-.03, .21, ZT-.20))); add('Turbine, bearing pedestal, outer', pd(-3.06, .16, .0615), 'steel, cast'); add('Turbine, bearing pedestal, gear side', pd(-1.63, .12, .0765), 'steel, cast')
    leg = cut(box((-2.02, -.62, F1), (-1.82, .62, ZT-.10)), cyl((-3, 0, ZT), (-1, 0, ZT), .5501), box((-2.1, -.55, F1+.05), (-1.7, .55, .95))); add('Turbine, foot, exhaust end', leg, 'steel S355'); fx = cut(box((-2.80, -.45, F1), (-2.78, .45, ZT-.10)), cyl((-3, 0, ZT), (-1, 0, ZT), .4201)); add('Turbine, bending plate, steam end', fx, 'steel S355')
    vb = cut(fuse(cyl((xi, -.80, 1.30), (xi, -.80, 1.98), .16), cyl((xi, -.605, ZT), (xi, -.70, ZT), .085), cyl((xi, -.80, 1.9), (xi, -.80, 2.60), .057), cyl((xi, -.80, 2.56), (xi, -.80, 2.60), .155)), cyl((xi, -.80, 1.40), (xi, -.80, 2.7), .046), cyl((xi, -.5, ZT), (xi, -.80, ZT), .046)); add('Stop and control valve', vb, 'steel, cast'); add('Valve actuator', cyl((xi, -.80, .95), (xi, -.80, 1.30), .11), 'steel, cast')
    # ---- oil in the base frame
    ta_ = (-2.90, -.62, .06), (-1.92, .62, .318); tk = cut(box(*ta_), box((-2.894, -.614, .066), (-1.926, .614, .312))); add('Oil tank', tk, 'steel 304L'); add('Oil', box((-2.893, -.613, .067), (-1.927, .613, .28)), 'oil'); add('Oil pumps, filter, cooler', box((-1.50, -.60, .08), (-.62, .60, .318)), 'finned tubes')
    return L
def overlaps(L):
    """pairs of parts that share volume"""
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib; S = []
    for p in L:
        for i, t in enumerate(p.at): s = p.shape.Moved(TopLoc_Location(t)); b = Bnd_Box(); BRepBndLib.Add_s(s, b); S.append((p.name, s, b))
    o = []
    for i, (n, s, b) in enumerate(S):
        for m, t, c in S[i+1:]:
            if n == m and n.startswith('Generator, stator bar') or b.IsOut(c): continue
            v = vol(common(s, t))
            if v > 1e-6: o.append((n, m, v))
    return o
def extent(L):
    from OCP.Bnd import Bnd_Box; from OCP.BRepBndLib import BRepBndLib; b = Bnd_Box(); [BRepBndLib.AddOptimal_s(p.all(), b, False, False) for p in L]; p, q = b.CornerMin(), b.CornerMax(); return [v/K for v in (p.X(), p.Y(), p.Z(), q.X(), q.Y(), q.Z())]
def share(pts, m, c):
    """kN on each foot: stiff frame on equal springs"""
    import numpy as np; A = np.array([(1., x, y) for x, y in pts]); W = m*G9; q = np.linalg.solve(A.T@A, np.array([W, W*c[0], W*c[1]])); return A@q
def place(r):
    q = next(iter(r['items'].values())); (cx, cy), (nx, ny) = q['c'], q['n']; t = gp_Trsf(); a = math.atan2(-nx, ny); u = (math.cos(a), math.sin(a)); R1, R2 = rot((0, 0, 0), (0, 0, 1), a), move((cx, cy, r['z'])); return R2.Multiplied(R1), u, (nx, ny), (cx, cy, r['z'])
def table(name, head, rows):
    with open(f'{HERE}/{name}.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
if __name__ == '__main__':
    from shapely.geometry import Polygon, Point
    print(f'Generator {KW:,.0f} kW, {KVA:,.0f} kVA: {Bg:.2f} T in the gap, {Btooth:.2f} T in the teeth, {Byoke:.2f} T in the yoke, {J:.1f} A/mm2, {AL:.0f} kA/m'); check('teeth and yoke below 1.85 and 1.6 T', '', Btooth < 1.85 and Byoke < 1.6); check('current below 5 A/mm2', '', J < 5)
    print(f'Gear {RPT:,.0f} to {RPM:,.0f} rpm: K factor {KF:.2f} MPa, {RW*RPM*pi/30:.0f} m/s'); check('gear K below 2.7 MPa', '', KF < 2.7)
    print(f'Steam 100 bar 540 degC to 3 bar: {MS:.1f} kg/s, {QOUT/1e3:.1f} MW left over, efficiency {EFF*100:.0f} %; live steam {VEL(MS*VS, .092):.0f} m/s, exhaust {VEL(MS*VG*1.02, .39):.0f} m/s'); check('steam speeds below 60 m/s', '', VEL(MS*VS, .092) < 60 and VEL(MS*VG*1.02, .39) < 60)
    L = build(); m, c = schedule('generators', L); e = extent(L); print('   outline x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (e[0], e[3], e[1], e[4], e[2], e[5])); check('inside 6.8 x 2.2 x 2.6 m of the electrical set', '', e[3] < 3.401 and e[0] > -3.401 and e[4] < 1.101 and e[1] > -1.101 and e[5] < 2.601 and e[2] > -.001)
    o = overlaps(L); [print('     ', *q[:2], f'{q[2]*1e6:,.0f} cm3') for q in o]; check('no two parts in the same place', f'{len(o)}', not o)
    rt = {p.name: p for p in L}; g = gap(rt['Generator, rotor'].shape, rt['Generator, stator core'].shape); check('gap of the rotor', f'{g*1e3:.1f} mm', abs(g-GAP) < 5e-4); tr = compound([p.all() for p in L if p.name.startswith(('Turbine, rotor', 'Turbine, blades'))]); g = gap(tr, rt['Turbine, casing'].shape); check('turbine wheels in the casing', f'{g*1e3:.0f} mm', g > .005)
    PTS = [(x, s*.80) for x in FEET_X for s in (-1, 1)]; W = share(PTS, m, c); T2 = 1.3/P['xd']*KVA/(RPM*pi/30); DF = T2/1.6/3; print(f'   short circuit between two phases: {T2:.0f} kNm, {DF:.0f} kN up and down at each of the six feet under gear and generator')
    pair = [W[2*i]+W[2*i+1] for i in range(len(FEET_X))]; wo = sum(p.m*len([1 for q in p.points() if q[0] < FEET_X[0]]) for p in build()); Mo = sum(p.m*G9*(FEET_X[0]-q[0]) for p in build() for q in p.points() if q[0] < FEET_X[0]); print(f'   on the four floor beams: '+', '.join(f'{v:.0f}' for v in pair)+f' kN; {wo:.1f} t beyond the first feet, {Mo:.0f} kNm in two HEB 300'); check('base frame behind the first feet', f'{Mo/2/1.68:.0f} MPa', Mo/2/1.68 < 150)
    check('all feet pressed down at rest', f'{min(W):.0f} kN', min(W) > 0); print(f'   {m*G9/(6.7*1.9):.1f} kPa on the area of the frame'); FEET, CONN, ENV, MASS, HIT = [], [], [], [], []; PL = []; MET = []
    CN = [('Live steam, 100 bar 540 degC', (-2.76, -.80, 2.60), (0, 0, 1), 100, f'{MS:.1f} kg/s', 'assumed'), ('Exhaust steam, 3 bar', (-1.935, 0, 2.60), (0, 0, 1), 400, f'{MS:.1f} kg/s', 'assumed'), ('Generator cooler, oil in', (.95, 1.05, 2.25), (0, 1, 0), 100, '8.6 L/s', 'cooler GCO of set M; no water in the sodium rooms'), ('Generator cooler, oil out', (1.45, 1.05, 2.25), (0, 1, 0), 100, '8.6 L/s', 'cooler GCO of set M; no water in the sodium rooms'), ('Lubricating oil to and from a cooler outside the room', (-1.15, .95, .25), (0, 1, 0), 80, f'{KW*.017/(2.0*10)/.865:.1f} L/s', 'open; no water in the sodium rooms, second exchanger in GCO proposed by set M'), ('13.8 kV cables, 3 x 1C 500 kcmil', (2.42, 0, 2.55), (0, 0, 1), 100, f'{amps:.0f} A', 'set E'), ('Neutral, NGR 10 A', (1.90, -1.09, 1.10), (0, -1, 0), 40, '10 A', 'set E')]
    for tag, r in ((k, v) for k, v in P['rooms'].items() if k.startswith('SSTG')):
        t, u, n, p0 = place(r); PL.append((tag, t)); g = lambda q: (p0[0]+u[0]*q[0]+n[0]*q[1], p0[1]+u[1]*q[0]+n[1]*q[1], p0[2]+q[2]); d3 = lambda q: (u[0]*q[0]+n[0]*q[1], u[1]*q[0]+n[1]*q[1], q[2]); fp = Polygon(r['fp']); R4 = lambda a, b, c_, d: Polygon([g((x, y, 0))[:2] for x, y in ((a, c_), (b, c_), (b, d), (a, d))]); door = r['door'][0]; a = (door[0]-p0[0])*u[0]+(door[1]-p0[1])*u[1]
        check(f'{tag}: exciter end to the door', f'{a:.1f} m along the shaft', a > 0); check(f'{tag}: body in the room', '', fp.buffer(.005).contains(R4(-3.4, 3.4, -1.1, 1.1))); free = next((k/10 for k in range(300) if not fp.contains(R4(3.4, 3.4+k/10, -.6, .6))), 0); check(f'{tag}: room to draw the rotor of 3.4 m', f'{free:.1f} m', free > 4.2); ys = [k/20 for k in range(60) if fp.contains(R4(-3.35, 3.35, -1.1-k/20, 0))]; yf = [k/20 for k in range(120) if fp.contains(R4(-3.35, 3.35, 0, 1.1+k/20))]; check(f'{tag}: free behind / in front', f'{max(ys):.2f} / {max(yf):.2f} m', max(ys) >= .8 and max(yf) >= 1.0)
        cg = g(c); MASS.append([tag, f'{m:.1f}', *(f'{q:.2f}' for q in cg), f'{sum(p.m*len(p.at) for p in L if p.name.startswith("Generator, rotor")):.1f}', 'one lift of the generator without the cooler: '+f'{sum(p.m*len(p.at) for p in L if p.name.startswith(("Generator", "Exciter"))):.1f} t'])
        for i, ((x, y), w) in enumerate(zip(PTS, W)): FEET.append([tag, i+1, *(f'{q:.3f}' for q in g((x, y, 0))), '0.30 x 0.30', f'{w:.0f}', f'{DF if x > -.7 else 0:.0f}', f'{w*.5/G9:.1f}'])
        for nm, q, d, dn, fl_, src in CN: CONN.append([tag, nm, *(f'{v:.3f}' for v in g(q)), *(f'{v:.3f}' for v in d3(d)), dn, fl_, src])
        ENV.append([tag, r['room'], *(f'{v:.3f}' for v in p0), f'{math.degrees(math.atan2(u[1], u[0])):.2f}', *BOX, '0.9 behind, 1.5 in front, 4.2 at the exciter end for the rotor']); body = compound([p.all() for p in L if not p.name.startswith(('Generator, stator', 'Generator, rotor'))]); body = moved(body, t); BB = Polygon([g((x, y, 0))[:2] for x, y in ((-3.4, -1.1), (3.4, -1.1), (3.4, 1.1), (-3.4, 1.1))]).buffer(.4).bounds
        for s in 'PMEFT':
            for q in json.load(open(f'{HERE}/../routes/{s}.json')):
                D = q.get('d') or max(q['w'], q['h'])
                for a_, b_ in zip(q['pts'], q['pts'][1:]):
                    if math.dist(a_, b_) < .01 or any(max(a_[k], b_[k]) < BB[k] or min(a_[k], b_[k]) > BB[k+2] for k in (0, 1)) or max(a_[2], b_[2]) < p0[2]-.3 or min(a_[2], b_[2]) > p0[2]+4: continue
                    own = [c for c in CONN if c[0] == tag and c[1].startswith('Generator cooler') and min(math.dist(a_, [float(v) for v in c[2:5]]), math.dist(b_, [float(v) for v in c[2:5]])) < .005]
                    if q['tag'].startswith('GCO') and own: MET.append(tag); continue                 # the oil pipe that ends at this flange
                    dd = gap(cyl(a_, b_, (q.get('d') or min(q['w'], q['h']))/2), body); HIT.append([tag, s, q['tag'], q['sys'], f'{dd:.2f}'])
    check('oil pipes of set M end at the flanges of the coolers', f'{len(MET)} of 8', len(MET) == 8); HIT.sort(key=lambda q: float(q[-1])); check('no pipe, duct or cable of the ship nearer than 0.1 m', f'{len(HIT)} pieces above or beside, nearest {HIT[0] if HIT else "-"}', not HIT or float(HIT[0][-1]) > .1)
    table('generators_feet', ['tag', 'foot', 'x', 'y', 'z', 'size m', 'kN weight, 1 g', 'kN up and down more, short circuit', 'kN sideways at 0.5 m/s2'], FEET); table('generators_connections', ['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'DN', 'flow each', 'source'], CONN); table('generators_envelope', ['tag', 'room', 'x', 'y', 'z floor', 'shaft to the exciter, deg from +x', 'length', 'width', 'height', 'service space m'], ENV); table('generators_place', ['tag', 't', 'cog x', 'cog y', 'cog z', 't rotor of the generator', 'note'], MASS)
    if not os.environ.get('NOSTEP') and not BAD: print(write('turbine_generator', build(), PL))      # built anew: the checks above loosen the tolerances of the solids
    print('failed:', BAD or 'none'); sys.exit(bool(BAD))
