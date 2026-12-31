"""Turbine generator SSTG as solids: gas turbine and compressor, gear, generator of 5,500 kW, recuperator, cooler and ducts; four in place in the reactor hall.
Closed loop of helium and xenon with 1,500 K at the turbine (gas_loop.py, gas_cycle.py). Rating: electrical set (places.json). The four sets stand round the foot of the reactor, one on each side, hot flanges to the core (choice of the owner of the ship; before, they stood in four rooms on deck 6). Own first design.
usage: python places.py, then python generators.py   (NOSTEP=1: check only; needs trimesh for the check against the hall)
Axes of one set: x along the shaft, exciter to +x; y away from the reactor, z = 0 on the floor of the hall."""
from kit import *
import json, gas_loop as GL, gen_cell as CE
MAT.update({'steel S355': (7850., (.16, .30, .33)), 'steel, cast': (7850., (.62, .56, .42)), 'steel, forged': (7850., (.50, .52, .54)), 'electrical steel': (7400., (.34, .36, .40)), 'finned tubes': (1500., (.70, .45, .25)), 'oil': (870., (.58, .40, .06))})
P = json.load(open(f'{HERE}/places.json')); KW, KVA = P['gen_kw'], P['gen_kva']; G9 = 9.81; BAD = []
FEET_X = (-3.57, -1.97, -.36, 1.24, 2.84)                                              # m: over the floor beams DB4, which cross the four rooms every 1.60 m (drawings session, set S)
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
# ---- gear
RPT, A_G = GL.RPT, .40; RW, RP = A_G*RPT/(RPT+RPM), A_G*RPM/(RPT+RPM); FW = .32; Ft = KW*1.03/(RPT*pi/30)/RP; KF = Ft*1e3/(FW*1e3*2*RP*1e3)*(RW/RP+1)/(RW/RP)
def build(split=False):
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); F1 = .35                        # top of the base frame
    PX = FEET_X; PY = .80
    add('Pad and shim', box((-.15, -.15, 0), (.15, .15, .05)), 'steel S355', [move((x, s*PY, 0)) for x in PX for s in (-1, 1)])
    add('Base frame, long beam HEB 300', beam(-3.95, 3.35, 0, .05, .30, .30, .011, .019), 'steel S355', [move((0, s*PY, 0)) for s in (-1, 1)])
    ym = PY-.0055-1e-3; c = prism([(-.15, -ym, 0), (.15, -ym, 0), (.15, ym, 0), (-.15, ym, 0)], (0, 0, .250)); c = cut(c, box((-.2, -ym, .019), (-.0055, ym, .231)), box((.0055, -ym, .019), (.2, ym, .231)))
    add('Base frame, cross beam', c, 'steel S355', [move((x, 0, .069)) for x in (-3.78, -3.06, -1.66, -.45, 1.05, 2.55, 3.18)]); add('Base frame, top plate', box((-3.90, -.649, .320), (3.33, .649, F1)), 'steel S355')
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
    # ---- oil in the base frame
    ta_ = (-2.90, -.62, .06), (-1.92, .62, .318); tk = cut(box(*ta_), box((-2.894, -.614, .066), (-1.926, .614, .312))); add('Oil tank', tk, 'steel 304L'); add('Oil', box((-2.893, -.613, .067), (-1.927, .613, .28)), 'oil'); add('Oil pumps, filter, cooler', box((-1.50, -.60, .08), (-.62, .60, .318)), 'finned tubes')
    for p in L: p.at = [move((GL.SHIFT, 0, 0)).Multiplied(t) for t in p.at]
    GL.turbo(add); n = len(L); GL.vessel(add); GL.ducts(add); return (L, n) if split else L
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
RAD, MID, BASE = 21.0, 3.40, 13.6                                                        # shaft from the middle of the reactor; middle of the set along the shaft; radius of the base of the reactor above its step (source/build_reactor_hall.py)
HL = halls.HALL; CORE = (0., (HL['y0']+HL['y1'])/2, HL['z0']); SITES = {'SSTG-A1': (1, 0), 'SSTG-A2': (0, 1), 'SSTG-B1': (-1, 0), 'SSTG-B2': (0, -1)}      # side of the reactor: starboard, bow, port, stern
def place(n):
    u = (n[1], -n[0]); p = (CORE[0]+n[0]*RAD-u[0]*MID, CORE[1]+n[1]*RAD-u[1]*MID, CORE[2]); return move(p).Multiplied(rot((0, 0, 0), (0, 0, 1), math.atan2(u[1], u[0]))), u, n, p
def hall_model():
    """triangles of the reactor hall in ship axes, from the model of the game, without the cells, the sets and their own pipes, which it shows since they were built in"""
    import trimesh, numpy as np; s = trimesh.load(f'{HERE}/../../bevy_demo/assets/ships/interior_reactor.glb', process=False); T = []
    for k in [k for k in s.graph.nodes_geometry if not k.startswith(('Cell_', 'Set_', 'Reactor_Cells')) and '_Coupling_' not in k]: M, q = s.graph[k]; T.append(trimesh.transform_points(s.geometry[q].vertices, M)[s.geometry[q].faces])
    T = np.concatenate(T); return np.stack([T[..., 0], -T[..., 2], T[..., 1]], -1)
def near(q): tag, s, t, y, a, b, r, i = q[:8]; return [tag, s, t, y, q[8], f'{gap(cyl(a, b, r), BODY[i-1]):.2f}']
def table(name, head, rows):
    with open(f'{HERE}/{name}.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
if __name__ == '__main__':
    from shapely.geometry import Polygon, Point
    print(f'Generator {KW:,.0f} kW, {KVA:,.0f} kVA: {Bg:.2f} T in the gap, {Btooth:.2f} T in the teeth, {Byoke:.2f} T in the yoke, {J:.1f} A/mm2, {AL:.0f} kA/m'); check('teeth and yoke below 1.85 and 1.6 T', '', Btooth < 1.85 and Byoke < 1.6); check('current below 5 A/mm2', '', J < 5)
    print(f'Gear {RPT:,.0f} to {RPM:,.0f} rpm: K factor {KF:.2f} MPa, {RW*RPM*pi/30:.0f} m/s'); check('gear K below 2.7 MPa', '', KF < 2.7)
    C, U = GL.C, GL; print(f"Gas {U.P1:.0f} to {U.P2:.0f} MPa, {U.T3:.0f} K at the turbine, {U.T1:.0f} K at the compressor: {C['m']:.0f} kg/s, efficiency {C['eta']*100:.1f} %, heat in {C['qin']/1e3:.1f} MW, into sodium {C['qout']/1e3:.1f}; turbine {C['m']*U.DHT/1e6:.1f} MW, compressor {C['m']*U.DHC/1e6:.1f}")
    print('   ducts: '+', '.join(f'{k} {v:.0f} m/s, {U.STATE[k][1]:.0f} K' for k, v in U.SPEED.items())); check('gas slower than 65 m/s in the ducts', '', max(U.SPEED.values()) < 65)
    check('compressor wheel', f'{U.UC:.0f} m/s at the rim, {U.ACH:.2f} of the speed of sound, {U.S_WHEEL:.0f} MPa, work {U.PSI:.2f} u2', U.ACH < .95 and U.S_WHEEL < 350 and U.PSI < .8); check('turbine blades of SiC composite', f'{U.UT:.0f} m/s, {U.S_BLADE:.0f} MPa from turning, work {U.LOAD:.2f} u2 in each of 4 stages', U.S_BLADE < 60 and U.LOAD < 1.); check('shaft', f'{U.S_SHAFT:.0f} MPa', U.S_SHAFT < 60)
    check('recuperator', f"{C['qrec']/1e3:.1f} MW, needs {U.UA_R:.0f} kW/K, has {U.UA_HAVE:.0f}, {U.A_R:,.0f} m2 on both sides", U.UA_HAVE > U.UA_R); check('cooler', f"needs {U.UA_C:.0f} kW/K, has {U.UA_K:.0f}; sodium {U.NA['cold']:.0f} to {U.NA['hot']:.0f} K, {U.NA['q']:.0f} L/s, {U.V_NA:.1f} m/s in the ribs, loses {U.DP_NA:.0f} kPa in {U.FIN['passes']} passes; sheets {U.S_NA:.0f} MPa with the sodium out", U.UA_K > 1.25*U.UA_C and U.S_NA < 80); print(f"   three sets give off {3*C['qout']/1e3:.1f} MW; the radiator of 54 m, white, carries it by set M"); check('sodium pipe DN200', f"{U.NA['q']/1e3/pi/.1032**2:.1f} m/s, {U.NA['bar']*.1*.1032/.0063:.0f} MPa at {U.NA['bar']:.0f} bar", U.NA['bar']*.1*.1032/.0063 < 80)
    W1, W2, W3 = U.HOOP(U.P1*1.03, U.RV, U.TV), U.HOOP(U.P2, .285, .015), U.HOOP(U.P2, .47, .03); check('hoop stress of vessel, hot ducts, turbine casing', f'{W1:.0f}, {W2:.0f}, {W3:.0f} MPa', max(W1, W2, W3) < 120)
    lost = [U.WALL(1500, .2145, .315, 2.38), U.WALL(C['T5'], .2085, .285, 1.73), U.WALL(1350, .36, .47, 1.7), 2*pi*.06*(C['T6']-330)*4.4/math.log(1.325/1.225)/1e3+2*2*pi*1.225**2*.06*(C['T6']-330)/.1/2e3, 2*pi*.06*(C['T2']-330)*3.9/math.log(.262/.182)/1e3, 2*pi*.06*150*10/math.log(.265/.215)/1e3]; print('   heat into the cell, kW: turbine duct %.0f, source duct %.0f, casing and diffuser %.0f, vessel %.0f, ducts %.0f and %.0f' % tuple(lost)+f'; {sum(lost):.0f} in all, besides gear and generator; from the ducts outside into the hall %.0f' % (U.WALL(1500, .2145, .315, -U.YT-2.85+U.JOG)+U.WALL(C['T5'], .2085, .285, -U.YR-2.85+U.JOG)))
    L, n = build(True); m, c = schedule('generators', L); e = extent(L); print('   outline x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f' % (e[0], e[3], e[1], e[4], e[2], e[5])); check('outline as in the check against the hall', '', e[0] > -2.99 and e[1] >= GL.YR-.001 and e[3] < 9.78 and e[4] < 2.02 and e[5] < 3.35 and e[2] > -.001)
    o = overlaps(L); [print('     ', *q[:2], f'{q[2]*1e6:,.0f} cm3') for q in o]; check('no two parts in the same place', f'{len(o)}', not o)
    def cutter(L):                                                                         # orbital cutter and welding head: a sleeve of 100 mm round the pipe, from 200 mm before the mark to the weld at the end
        for k, (x, y) in GL.NAF.items():
            c = next(p for p in L if p.name == f'Cutting mark, sodium {k}'); b = extent([c]); x, z = (b[0]+b[3])/2, (b[2]+b[5])/2; q = cut(cyl((x, GL.NCUT-.2, z), (x, GL.NAE[0], z), .2095), cyl((x, GL.NCUT-.3, z), (x, GL.NAE[0]+.1, z), .1105)); hit = [p.name for p in L if not p.name.startswith(('Sodium pipe', 'Cutting mark')) and gap(q, p.all()) < 1e-4]; check(f'room for cutter and second weld, sodium {k}', f"x {x:.2f}, {hit or '100 mm free all round'}", not hit)
    cutter(L)
    rt = {p.name: p for p in L}; g = gap(rt['Generator, rotor'].shape, rt['Generator, stator core'].shape); check('gap of the rotor', f'{g*1e3:.1f} mm', abs(g-GAP) < 5e-4); turns = compound([p.all() for p in L if p.name.startswith(('Turbine, rotor', 'Turbine, blade'))]); still = compound([p.all() for p in L if p.name.startswith(('Turbine, guide', 'Turbine, ins', 'Turbine, shield'))]); g = gap(turns, still); check('turning parts of the turbine to the standing ones', f'{g*1e3:.1f} mm', g > .0008); g = gap(compound([p.all() for p in L if p.name.startswith(('Compressor, wheel', 'Compressor, blade'))]), rt['Compressor, casing'].shape); check('compressor wheel to its casing', f'{g*1e3:.1f} mm', g > .0005)
    CL = CE.build(); mc, cc = schedule('generator_cell', CL); F_ = CE.figures(); w_, no_ = CE.walk(); oc = [(p.name, z.name, round(vol(common(p.all(), z.all()))*1e6)) for p in CL for z in L if gap(p.all(), z.all()) < 1e-6]; oc = [z for z in oc if z[2] > 1]+list(overlaps(CL)); [print('     ', *z) for z in oc]; check('cell and set, no two parts in the same place', len(oc), not oc)
    check('longest walk in the cell to the nearer door', f'{w_:.1f} m; {len(no_)/100:.1f} m2 behind the set can only be reached by crawling under a hot duct', w_ < 15); p1, p2 = CE.burst(1), CE.burst(2); ST = CE.strength(p2); check('a hot duct breaks right through', f"{F_['mdot']:.0f} kg/s out of each end at first, {F_['mass']:.0f} kg of gas in the loop; flaps {F_['area']:.0f} m2, plate and mesh of the hood count as {F_['hood']:.0f} m2; peak {p1:.0f} kPa from one end, {p2:.0f} from both", p2 < 50)
    DY = CE.respond(); fp, fb = DY['post'][1], DY['beam'][1]; check('cell under that blow, below the yield point of 690 MPa', f"posts {ST['post']:.0f} MPa at rest, times {fp:.2f} as the load is sudden (they swing at {DY['post'][0]:.0f} Hz) = {ST['post']*fp:.0f}; roof beams {ST['beam']:.0f} times {fb:.2f} ({DY['beam'][0]:.0f} Hz) = {ST['beam']*fb:.0f}; hood {ST['hood']*fb:.0f}, its legs {ST['leg']*fb:.0f}; lifts the cell with {ST['up']/1e3:.1f} MN at rest, {(ST['up']*fb-mc*G9)/1e3:.1f} for the anchors in the floor with the blow", max(ST['post']*fp, ST['beam']*fb, ST['hood']*fb, ST['leg']*fb) < 690/1.1)
    print(f"   argon through the seams of the flaps before a burst: {CE.seal(2e-5, 20):.0f} m3/h with a gap of 0.02 mm at 20 Pa"); SL = CE.slam(2); BL = CE.blade_load(); print(f"   flaps hit their stop with {SL[0]:.0f} m/s, {SL[1]/1e3:.0f} kJ each: spent, they do not shut again"); check('straps hold a spent flap', f'{CE.strap()/1e3:.0f} kJ for {SL[1]/1e3:.0f}', CE.strap() > 1.5*SL[1]); check('open blade 5 degrees askew in the blast', f'{BL[0]:.0f} Nm on its shaft, {BL[1]:.0f} MPa in bending, {BL[2]:.0f} in torsion', BL[1] < 200 and BL[2] < 200); print('   argon through the closed blades, m3/h at 20 and 50 Pa: '+'; '.join(f'gap {v*1e3:.2f} mm {CE.blades(v, 20):.0f} and {CE.blades(v, 50):.0f}, with one blade 10 mm open {CE.blades(v, 20, .01, 1):.0f} and {CE.blades(v, 50, .01, 1):.0f}' for v in (2e-5, 5e-5, 1e-4))); LV = CE.last(); print('   second row over the hood alone, m3/h at 20 Pa: '+', '.join(f'gap {v*1e3:.2f} mm {CE.second(v, 20):.0f}' for v in (2e-5, 5e-5, 1e-4))); check('first row open: 57 bottles last 3 h 15 min behind the second', f'argon fills {LV[0]:.0f} m3 of hood as well, {LV[1]:.0f} m3/h are left, enough for a gap of {LV[2]*1e3:.3f} mm', LV[2] > 5e-5); print(f'   one blade quite open: {CE.one_open(20):,.0f} m3/h at 20 Pa'); print(f"   cell {F_['vol']:.0f} m3")
    on = lambda p: p.name.startswith('Hot duct to the turbine'); frame, rest = L[:n]+[p for p in L[n:] if on(p)], [p for p in L[n:] if not on(p)]; (mf, cf), (mv, cv) = total(frame), total(rest); PTS = [(x+GL.SHIFT, s*.80) for x in FEET_X for s in (-1, 1)]; W = [float(v) for v in share(PTS, mf, cf)]; PV = [(x, s*.75) for x in GL.SAD for s in (-1, 1)]; WV = [float(v) for v in share(PV, mv, cv)]; T2 = 1.3/P['xd']*KVA/(RPM*pi/30); DF = T2/1.6/3; print(f'   short circuit between two phases: {T2:.0f} kNm, {DF:.0f} kN up and down at each of the six feet under gear and generator')
    pair = [W[2*i]+W[2*i+1] for i in range(len(FEET_X))]; pv = [WV[2*i]+WV[2*i+1] for i in range(3)]; print(f'   {mf:.1f} t on the frame, five pairs of feet: '+', '.join(f'{v:.0f}' for v in pair)+f' kN; vessel and ducts {mv:.1f} t, three saddles: '+', '.join(f'{v:.0f}' for v in pv)+' kN')
    check('all feet pressed down at rest', f'{min(W+WV):.0f} kN', min(W+WV) > 0); FEET, CONN, ENV, MASS, HIT = [], [], [], [], []; PL = []; MET = []; TODO, BODY = [], []
    sh = lambda q: (q[0]+GL.SHIFT, *q[1:]); CN = [(nm, q, d, dn, f"{C['m']:.0f} kg/s, {GL.STATE[k][0]:.2f} MPa, {GL.STATE[k][1]:.0f} K", 'new; no line in any set yet') for nm, q, d, dn, k in GL.CONN]+[(f'Sodium {k}', (GL.NAF[k][0], *GL.NAE), (0, 1, 0), 200, f"{GL.NA['q']:.0f} L/s, {GL.NA[k]:.0f} K, up to {GL.NA['bar']:.0f} bar", 'loop NAL of set M') for k in ('hot', 'cold')]+[('Sodium relief', (GL.NAR, *GL.NAE), (0, 1, 0), 80, 'after the burst disc, 26 bar', 'to the catch tank, set M')]+[(nm, sh(q), *z_) for nm, q, *z_ in [('Generator cooler, oil in', (.95, 1.05, 2.25), (0, 1, 0), 100, '8.6 L/s', 'oil loop DN125 of set M, 243 kW for one set; pipe to the wall of the cell in generator_cell.step'), ('Generator cooler, oil out', (1.45, 1.05, 2.25), (0, 1, 0), 100, '8.6 L/s', 'oil loop DN125 of set M, 243 kW for one set; pipe to the wall of the cell in generator_cell.step'), ('Lubricating oil to and from a cooler outside the room', (-1.15, .95, .25), (0, 1, 0), 80, f'{KW*.017/(2.0*10)/.865:.1f} L/s', 'oil loop DN125 of set M; pipe to the wall of the cell in generator_cell.step'), ('13.8 kV cables, 3 x 1C 750 kcmil', (2.42, 0, 2.55), (0, 0, 1), 100, f'{amps:.0f} A', 'set E'), ('Neutral, NGR 10 A', (1.90, -1.09, 1.10), (0, -1, 0), 40, '10 A', 'set E')]]
    HM = hall_model(); BX = [(CE.A[0]-.16, CE.B[0]+.16, CE.A[1]-.16, CE.B[1]+.24, CE.TOP+.01), (GL.XT-.38, GL.XT+GL.JOG+.43, GL.YT, -2.87, 2.0), (GL.XR-.35, GL.XR+GL.JOG+.40, GL.YR, -2.87, 2.0)]
    for tag, r in SITES.items():
        t, u, n, p0 = place(r); PL.append((tag, t)); g = lambda q: (p0[0]+u[0]*q[0]+n[0]*q[1], p0[1]+u[1]*q[0]+n[1]*q[1], p0[2]+q[2]); d3 = lambda q: (u[0]*q[0]+n[0]*q[1], u[1]*q[0]+n[1]*q[1], q[2])
        import numpy as np; d = HM-np.array(p0); W3 = np.stack([d[..., 0]*u[0]+d[..., 1]*u[1], d[..., 0]*n[0]+d[..., 1]*n[1], d[..., 2]], -1); lo, hi = W3.min(1), W3.max(1); far = []
        for x0, x1, y0, y1, z1 in BX:                                                      # the envelope against every triangle of the hall, seen from above; floor and step left out
            k = (lo[:, 2] < z1) & (hi[:, 2] > .06) & (lo[:, 0] < x1+4) & (hi[:, 0] > x0-4) & (lo[:, 1] < y1+4) & (hi[:, 1] > y0-4) & ~((y1 < 0) & (z1 == 2.) & (hi[:, 2] < 1.1)); R_ = Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]); from shapely.geometry import MultiPoint
            far.append(min((R_.distance(MultiPoint(v[:, :2]).convex_hull) for v in W3[k]), default=4.))
        check(f'{tag}: way between the cell and what stands in the hall', f'{far[0]:.2f} m; hot ducts end {min(far[1:]):.2f} m from the reactor', far[0] > 1. and .05 < min(far[1:]) < .6)
        over = (lo[:, 2] >= CE.TOP) & (lo[:, 0] < BX[0][1]) & (hi[:, 0] > BX[0][0]) & (lo[:, 1] < BX[0][3]) & (hi[:, 1] > BX[0][2]); check(f'{tag}: free height over the hood of the cell', f'{lo[over, 2].min()-CE.TOP:.1f} m', lo[over, 2].min() > 6)
        cg = g(c); MASS.append([tag, f'{m:.1f}', *(f'{q:.2f}' for q in cg), f'{sum(p.m*len(p.at) for p in L if p.name.startswith("Generator, rotor")):.1f}', 'one lift of the generator without the cooler: '+f'{sum(p.m*len(p.at) for p in L if p.name.startswith(("Generator", "Exciter"))):.1f} t'])
        for i, ((x, y), w) in enumerate(zip(PTS, W)): FEET.append([tag, i+1, *(f'{q:.3f}' for q in g((x, y, 0))), '0.30 x 0.30', f'{w:.0f}', f'{DF if x > GL.SHIFT-.7 else 0:.0f}', f'{w*.5/G9:.1f}'])
        for i, ((x, y), w) in enumerate(zip(PV, WV)): FEET.append([tag, f'V{i+1}', *(f'{q:.3f}' for q in g((x, y, 0))), '0.30 x 0.30', f'{w:.0f}', '0', f'{w*.5/G9:.1f}'])
        for nm, q, d, dn, fl_, src in CN: CONN.append([tag, nm, *(f'{v:.3f}' for v in g(q)), *(f'{v:.3f}' for v in d3(d)), dn, fl_, src])
        ENV.append([tag, 'reactor hall', *(f'{v:.3f}' for v in p0), f'{math.degrees(math.atan2(u[1], u[0])):.2f}', f'{e[3]-e[0]:.2f}', f'{e[4]+1.95:.2f}', f'{e[5]:.2f}', f'from {e[0]:.2f} to {e[3]:.2f} along the shaft; without the hot ducts']); body = compound([p.all() for p in L if not p.name.startswith(('Generator, stator', 'Generator, rotor'))]); body = moved(body, t); BODY.append(body); BB = Polygon([g((x, y, 0))[:2] for x, y in ((-3., -6.1), (9.8, -6.1), (9.8, 2.), (-3., 2.))]).buffer(.4).bounds
        for s in 'PMEFT':
            for q in json.load(open(f'{HERE}/../routes/{s}.json')):
                D = q.get('d') or max(q['w'], q['h'])
                for a_, b_ in zip(q['pts'], q['pts'][1:]):
                    if math.dist(a_, b_) < .01 or any(max(a_[k], b_[k]) < BB[k] or min(a_[k], b_[k]) > BB[k+2] for k in (0, 1)) or max(a_[2], b_[2]) < p0[2]-.0 or min(a_[2], b_[2]) > p0[2]+4: continue
                    TODO.append((tag, s, q['tag'], q['sys'], a_, b_, (q.get('d') or min(q['w'], q['h']))/2, len(BODY), min((math.dist(z, [float(v) for v in c_[2:5]]), c_[1]) for z in (a_, b_) for c_ in CONN if c_[0] == tag)))
    from multiprocessing import get_context
    with get_context('fork').Pool(4) as pool: HIT = pool.map(near, TODO, chunksize=4)
    kp = mf+mv; print(f'   {kp*G9/(12.76*2.65):.0f} kPa on the area under the set, {(kp+mc)*G9/(14.6*6.15):.0f} on the area of the cell'); check('floor of the hall, taken as 25 kPa by set S', '', kp*G9/(12.76*2.65) < 25); HIT.sort(key=lambda q: float(q[-1])); ON = [q for q in HIT if q[4][0] < .25]; OFF = [q for q in HIT if q[4][0] >= .25]; [print('      ends at a flange:', *q[:4], f'{q[4][0]:.2f} m from {q[4][1]}') for q in ON]; [print('      near the set:', *q[:4], f'{q[-1]} m; {q[4][0]:.2f} m from {q[4][1]}') for q in OFF]; check('no other pipe, duct or cable of the ship nearer than 0.1 m', f'{len(OFF)} pieces above or beside, nearest {OFF[0] if OFF else "-"}', not OFF or float(OFF[0][-1]) > .1)
    CP = []
    for tag, n in SITES.items():
        t, u, n, p0 = place(n); g = lambda x, y: (f'{p0[0]+u[0]*x+n[0]*y:.3f}', f'{p0[1]+u[1]*x+n[1]*y:.3f}'); w = CE.T
        CP += [[tag, k, *g(x, y), z, no] for k, x, y, z, no in [(f'outside corner {i+1}', x, y, -32, '') for i, (x, y) in enumerate(((CE.A[0]-w, CE.A[1]-w), (CE.B[0]+w, CE.A[1]-w), (CE.B[0]+w, CE.B[1]+w), (CE.A[0]-w, CE.B[1]+w)))]+[(k, x, CE.B[1]+w, -32, f'clear {CE.DW:.2f} x {CE.DH:.2f}, sill {CE.SILL:.2f}, opens outwards') for x, k in CE.DOORS]+[('hole for argon in', CE.ARGON[0], CE.B[1]+w, round(-32+CE.ARGON[1], 2), 'round 0.15')]+[(f'opening for {k}', x, CE.B[1]+w, f'{-32+z:.2f}', f'{2*a:.2f} x {2*b:.2f}') for x, z, a, b, k in CE.WALLO]+[('hood, middle of its top', 3.4, (CE.A[1]+CE.B[1])/2, f'{-32+CE.TOP:.2f}', 'top of the hood with the second row of blades; gas leaves upwards over the whole roof'), ('inside height', 3.4, 0, -32+CE.H, 'roof panels and beams above, top at -27.84')]]
    table('generator_cell_place', ['tag', 'what', 'x', 'y', 'z', 'note'], CP)
    table('generators_feet', ['tag', 'foot', 'x', 'y', 'z', 'size m', 'kN weight, 1 g', 'kN up and down more, short circuit', 'kN sideways at 0.5 m/s2'], FEET); table('generators_connections', ['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'DN', 'flow each', 'source'], CONN); table('generators_envelope', ['tag', 'room', 'x', 'y', 'z floor', 'shaft to the exciter, deg from +x', 'length', 'width', 'height', 'service space m'], ENV); table('generators_place', ['tag', 't', 'cog x', 'cog y', 'cog z', 't rotor of the generator', 'note'], MASS)
    if not os.environ.get('NOSTEP') and not BAD: print(write('turbine_generator', build(), PL)); print(write('generator_cell', CE.build(), PL))      # built anew: the checks above loosen the tolerances of the solids
    print('failed:', BAD or 'none'); sys.exit(bool(BAD))
