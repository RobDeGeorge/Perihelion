"""Lead loops in the heat exchanger halls: pipes from the burst discs and from the catch pans to the cistern, air valves, heat of vessels, pipes and pump motors. Sheet M-267.   run: python mech_loops.py [out.pdf]"""
import math, functools, numpy as np, mech_big as BG, halls as HL; from sheet import *; from types import SimpleNamespace as N
HX, CI = HL.HEAT, HL.CIST; RED, BL, GRN, OR, GR, LEAD = '#b3261e', '#1f5f99', '#2f7d4f', '#c7761a', '#6b7680', '#d99a52'; pi = math.pi
# ---------------------------------------------------------------- bodies of the 3D CAD set, equipment/lead_exchangers.py, starboard
RV, RP, RC, RT = [1.90, 2.00, 2.20, 2.28, 2.65, 2.68], [.60, .65, .85, .90, 1.27, 1.30], [.89, .95, 1.15, 1.21, 1.62, 1.65], [1.30, 1.36, 1.56, 1.62, 2.03, 2.06]; ZH, ZC, ZN1, ZN0 = 13.15, -17.45, 4.35, -7.05
LOOP = dict(fore=N(v=((51., -324.8), (69., -324.8)), col=(47., -341.), hot=[(39., -341., ZH), (42.4, -341., ZH), (42.4, -337.6, ZH), (60., -337.6, ZH), (60., -324.8, ZH), (60., -324.8, ZN1)], cold=[(60., -324.8, ZN0), (60., -336.8, ZN0), (47., -336.8, ZN0), (47., -341., ZN0)], gas=-345.6),
            aft=N(v=((53.5, -361.2), (69.5, -361.2)), col=(47., -360.), hot=[(39., -360., ZH), (42.4, -360., ZH), (42.4, -363.4, ZH), (61.5, -363.4, ZH), (61.5, -361.2, ZH), (61.5, -361.2, ZN1)], cold=[(61.5, -361.2, ZN0), (61.5, -357.1, ZN0), (47., -357.1, ZN0), (47., -360., ZN0)], gas=-354.4))
def bodies():
    """[(name, a, b, outside diameter)]"""
    o = []
    for b, q in LOOP.items():
        cx, cy = q.col; o += [(f'{b} column', (cx, cy, -23.9), (cx, cy, 14.75), 3.30), (f'{b} column, top', (cx, cy, 14.75), (cx, cy, 23.75), 4.12), (f'{b} shaft of the pump', (cx, cy, 24.), (cx, cy, 26.4), .6), (f'{b} pump drive', (cx, cy, 26.4), (cx, cy, 31.3), 1.84), (f'{b} column, pan', (cx, cy, -23.94), (cx, cy, -23.6), 4.8), (f'{b} cold pipe to the reactor', (cx, cy, ZC), (39., cy, ZC), 2.6)]
        for i, (x, y) in enumerate(q.v): o += [(f'{b} exchanger {i+1}', (x, y, -12.4), (x, y, 9.8), 5.36), (f'{b} exchanger {i+1}, frame', (x, y, -23.9), (x, y, -12.4), 5.0)]+[(f'{b} exchanger {i+1}, gas pipe', (x, y, z), (x, q.gas, z), 2.5) for z in (9.6, -12.2)]
        for nm, P, z in (('hot pipe', q.hot, ZN1), ('cold pipe', q.cold, ZN0)): o += [(f'{b} {nm}', a, c, 2.6) for a, c in zip(P, P[1:])]+[(f'{b} {nm}', (q.v[0][0], q.v[0][1], z), (q.v[1][0], q.v[1][1], z), 2.6)]
    return o
# ---------------------------------------------------------------- our pipes, starboard; port is the mirror image
BORE, OUT = .60, .82      # disc pipe: clear, outside; 100 mm of fibre with a lining of silicon carbide inside a steel pipe of 10 mm
Z_R, Z_M = 25.05, -38.0      # height in the roof, between its two plates; mouths in the cistern
DISC = dict(fore=[(47.704, -340.519, 23.75), (47.704, -340.519, Z_R), (48.35, -341.2, Z_R), (48.35, -344.75, Z_R-.15), (48.35, -344.75, Z_M)], aft=[(47.704, -359.519, 23.75), (47.704, -359.519, Z_R), (47.704, -355.6, Z_R-.15), (44.7, -355.6, Z_R-.25), (44.7, -355.6, -26.6), (48.2, -355.6, -29.0), (48.2, -355.6, Z_M)])      # aft: in the hall between plate stacks and cold lead pipe, then clear of the pillar of the cistern at x 45
AIR = dict(fore=[(46.229, -340.636, 23.75), (46.45, -340.2, 24.7), (46.45, -338.2, 24.7), (46.45, -338.2, 22.4)], aft=[(46.229, -359.636, 23.75), (46.3, -360.1, 24.7), (46.3, -362.8, 24.7), (46.3, -362.8, 22.4)])
DR_ = dict(fore=((51., -324.8), (69., -324.8), (48.95, -341.)), aft=((53.5, -361.2), (69.5, -361.2), (48.95, -360.)))
def drain(x, y): return [(x, y, -24.6), (x, y, Z_M)] if x < 58 else [(x, y, -24.6), (x, y, -27.4), (57.4, y, -27.4-(x-57.4)*math.tan(math.radians(15))), (57.4, y, Z_M)]
@functools.lru_cache(None)
def pipes():
    """[(system, tag, points, d)]"""
    o = []
    for k, s in ((1, 'S'), (-1, 'P')):
        X = lambda P: [(k*x, y, z) for x, y, z in P]
        for b, c in (('fore', 1), ('aft', 2)):
            o += [('lead relief to the cistern', f'LRV-{s}{c}', X(DISC[b]), OUT), ('air to a lead loop', f'LAV-{s}{c}', X(AIR[b]), .508)]+[('lead drain', f'LPD-{s}{c}{"ABC"[i]}', X(drain(*p)), .324) for i, p in enumerate(DR_[b])]
        o += [(n, f'{t}-{s}', X(P), d) for n, t, P, d in room()+under()]
    return o
def runs(run): return [run(n, t, P, dia=d) for n, t, P, d in pipes()]
def holes():
    """rows for set S, one side: what, x, y, z, clear hole mm"""
    o = []
    for b, m, f in (('fore', 'XR1', 'XF1'), ('aft', 'XR2', 'XF2')):
        D, A, zb = DISC[b], AIR[b], -24.-(2.4 if b == 'fore' else 2.0); H_ = D[4] if b == 'aft' else D[-1]
        o += [(f'Roof {m}, lower plate', 'LRV up from the lid', *D[0][:2], '24.0', 1000), (f'Roof {m}, lower plate', 'LRV down', *H_[:2], '24.0', 1000), (f'Roof {m}, web', 'LRV', D[2][0] if b == 'fore' else D[1][0], 'web', '25.0', 1000), *([('Roof XR2, second web', 'LRV', 'web', -355.6, '24.9', 1000)] if b == 'aft' else []), (f'Roof {m}, lower plate', 'LAV up from the lid', *A[0][:2], '24.0', 650), (f'Roof {m}, lower plate', 'LAV down', *A[-1][:2], '24.0', 600), (f'Roof {m}, web', 'LAV', A[2][0], 'web', '24.7', 600),
              ('Platform in the hall', 'LRV', *H_[:2], '0.0', 1000), (f'Floor {f}, both plates', 'LRV', *H_[:2], f'-24.0 and {zb:.1f}', 1000), ('Roof of the cistern', 'LRV', *D[-1][:2], '-36.0', 1000)]
        for i, p in enumerate(DR_[b]): q = drain(*p); o += [(f'Floor {f}, both plates', f'LPD-{"ABC"[i]}', *p, f'-24.0 and {zb:.1f}', 400), ('Roof of the cistern', f'LPD-{"ABC"[i]}', *q[-1][:2], '-36.0', 400)]
    return o
# ---------------------------------------------------------------- gas of a broken tube
@functools.lru_cache(None)
def gas():
    o = N(m=5.4, T=1560., p=150e3, M=.040); R = 8.314; o.rho = o.p*o.M/R/o.T; o.q = o.m/o.rho; o.v = o.q/(pi/4*BORE**2); L = max(sum(math.dist(a, b) for a, b in zip(P, P[1:])) for P in DISC.values()); o.L = L; o.dp = (.025*L/BORE+4*.5+1.5)*o.rho*o.v**2/2; V = (CI['hx']*2)*(CI['y1']-CI['y0'])*(CI['z1']-CI['z0']); o.V = V
    o.rise = o.m/o.M*R*600./V; o.t115 = 13.7e3/o.rise/60; g = 1.4; Ta = 1000.; psi = math.sqrt(g*(2/(g+1))**((g+1)/(g-1))); o.vent = .95*3*.62*psi*math.sqrt(8.314/.029*Ta)      # three of four discs of S-162, m3/s of the hot air of the cistern, sonic
    o.need = 2.7/2.85*o.vent; o.add = o.m/o.M*R*1000./130e3; o.use = (o.need+o.add)/o.vent; o.kgm = pi*(OUT-.01)*.01*7850+pi/4*((OUT-.02)**2-(BORE+.02)**2)*130+pi*(BORE+.01)*.01*3100; o.t = o.kgm*L/1e3; o.ts = 313+(o.T-313)*(1/12.)/(1/12.+.1/.22); o.grow = 49*12.5e-6*(o.ts-300)*1e3; return o
# ---------------------------------------------------------------- heat
T_AIR, HO, K_F = 313., 10., .13; K_B = 1.5      # K, W/m2K, W/mK of the fibre and of the dense brick as in equipment/lead_dump.py
def wall(R, T, kb=K_B, kf=K_F, hold=None):
    """(W/m into the hall, K of the steel, W/m that reach the steel, W/m that must be taken from it) of a round wall; hold: steel held at this temperature"""
    rb = (math.log(R[2]/R[1])/kb+math.log(R[1]/R[0])/35)/2/pi; rf = math.log(R[4]/R[3])/2/pi/kf+1/(HO*2*pi*R[5])
    if hold: a, b = (T-hold)/rb, (hold-T_AIR)/rf; return b, hold, a, a-b
    q = (T-T_AIR)/(rb+rf); return q, T-q*rb, q, 0.
def parts(b):
    """[(name, radii, metres, K of the lead)] of one loop"""
    q = LOOP[b]; L = lambda P: sum(math.dist(a, c) for a, c in zip(P, P[1:])); s = q.v[1][0]-q.v[0][0]-5.4
    return [('hot pipes', RP, L(q.hot)+s+5., 1560.), ('cold pipes', RP, L(q.cold)+s+8.+5., 1200.), ('exchangers, upper half', RV, 2*11.+2*2.1, 1470.), ('exchangers, lower half', RV, 2*11.+2*2.1, 1290.), ('column', RC, 34., 1200.), ('column, top', RT, 8.+1.5, 1200.)]
@functools.lru_cache(None)
def heat():
    o = N(); f = lambda j, **k: {b: sum(wall(R, T, **k)[j]*l for _, R, l, T in parts(b))/1e3 for b in LOOP}
    o.free = f(0); o.held = f(0, hold=750.); o.inn = f(2, hold=750.); o.take = f(3, hold=750.); o.rows = [(n, l, T, *wall(R, T)[:2], *wall(R, T, hold=750.)[::2]) for n, R, l, T in parts('fore')]
    o.side = lambda d: d['fore']+d['aft']; o.in3 = f(2, hold=750., kb=.3); o.t3 = max(wall(R, T, kb=.3)[1] for b in LOOP for _, R, l, T in parts(b)); o.tmax = max(wall(R, T)[1] for b in LOOP for _, R, l, T in parts(b)); o.tcold = min(wall(R, T)[1] for b in LOOP for _, R, l, T in parts(b))
    o.motor = 1900*(.04+.015)+12.; o.water = o.motor/4.18/10; o.m2 = 2*o.motor; return o      # motor 96 %, gear 98.5 %, flywheel and seal 12 kW: assumed
# ---------------------------------------------------------------- pump motors: water, shield tank, air of their room
SK = N(at=(51.5, -374.0), z=26.45, size=(3.2, 1.8, 1.9), t=2.6); T0_, T1_, BURN, SPARE = 18., 30., 30., 275.      # exchanger with four pumps, middle, floor, size, t; tank as a rule, most at the start of a burn (Captain), days of a burn (Captain), kW the aft radiators have to spare
MZ, AZ, AL_, AX = 29.6, 33.6, .25, (41.0, 42.0); AIR_L = 100.      # height of the water; of the air ducts; duct; x of supply and return; L/s a side
@functools.lru_cache(None)
def water():
    import mech_jump as MJ, mech_lead as LD; h = heat(); o = N(kw=4*h.motor, side=2*h.motor); m = MJ.size().X.m; o.day = o.kw*86400e3/(m*4186); o.rise = o.day*BURN; o.end = T1_+o.rise; cop = .6*(273+15)/(50-15); o.out = SPARE/(1+1/cop); o.back = BURN*o.kw/o.out; o.back2 = BURN*o.kw/(o.out+500.); o.lim = MJ.SH_MAX; o.toc = (o.end-o.lim)*m*4186/86400e3/o.out
    o.q = o.side/4.18/10; o.qs = o.side/4.18/8; o.v, o.vs = (q/1000/(pi/4*.0779**2) for q in (o.q, o.qs)); o.t = (o.end+3, o.end+13); d1, d2 = o.t[1]-o.end-8, 3.; o.A = o.side*1000/3000/((d1-d2)/math.log(d1/d2)); o.p, o.ps = 150., 80.; o.kp, o.kps = o.q*o.p/1000/.6, o.qs*o.ps/1000/.6
    o.dump = LD.STOCK/LD.md(3)/60; f = lambda kb: ((1560-750)/((math.log(RP[2]/RP[1])/kb+math.log(RP[1]/RP[0])/35)/2/pi)-(750-T_AIR)/(math.log(RP[4]/RP[3])/2/pi/K_F))/(pi*(RP[3]**2-RP[2]**2)*7750*650)*3600; o.k3, o.k15 = f(.3), f(1.5); o.long = lambda T, e=.3: max(0., (o.lim-e-T)/o.day); import mech_decay as DC, mech_safe as SF; from scipy.optimize import brentq; C_ = SF.HALF['A'].t*4.18*DC.size().part; o.boil = brentq(lambda t: DC.joule(t)*1e3/C_-(103.-o.end), 60, 1e8)/86400; return o      # K an hour of the steel when its gas stops; days until the aft half of the tank boils if a stop follows a burn, as M-255
def room():
    """[(system, tag, points, d)] of the motor rooms, starboard"""
    x, y = SK.at; o = []
    for i, (n, e) in enumerate((('flow', 0.), ('return', .35))):
        X = 50.0+e; o += [(f'motor water {n}', 'LMW', [(X, y+.9, MZ), (X, -341.-.2+2*e, MZ), (48.1, -341.-.2+2*e, MZ)], .089), (f'motor water {n}', 'LMW', [(X, -360.-.2+2*e, MZ), (48.1, -360.-.2+2*e, MZ)], .089)]
    o += [('shield water flow', 'LMS', [(47., -378., 28.0), (47., -376.4, 28.0), (x-.6, -376.4, 28.0), (x-.6, y-.9, 28.0)], .089), ('shield water return', 'LMS', [(55., -378., 28.0), (55., -376.6, 28.0), (x+.6, -376.6, 28.0), (x+.6, y-.9, 28.0)], .089)]
    return o+[('supply air', 'LMA', [(AX[0], -390., AZ), (AX[0], -343., AZ), (AX[0], -343., 30.5)], AL_), ('return air', 'LMA', [(AX[1], -343., 27.0), (AX[1], -382., 27.0), (AX[1], -382., AZ), (AX[1], -390., AZ)], AL_)]
US, UH, UQ = N(v=44000., x=(40.2, 41.0), z=-30.5), N(v=11000., x=82.4, z=(-27.2, -37.)), 250.      # space of the lead drains and space of the hydrogen line under a hall, inside and outside of the walls HL1 and HL2 of S-157: m3, place of the ducts; L/s of each
def under():
    a, b = US.x; h = UH.x
    return [('supply air', 'LAU', [(a, -390., US.z), (a, -308., US.z), (a, -308., -34.6)], .315), ('return air', 'LAU', [(b, -390., US.z), (b, -382., US.z), (b, -382., -26.9), (62., -382., -26.9)], .315), ('hydrogen space, air in a circle', 'LHU', [(h, -384., UH.z[0]), (h, -309., UH.z[0])], .315), ('hydrogen space, air in a circle', 'LHU', [(h, -307., UH.z[0]), (h, -305.5, UH.z[0]), (h-1.6, -305.5, UH.z[0]), (h-1.6, -305.5, UH.z[1])], .315)]
# ---------------------------------------------------------------- test
@functools.lru_cache(None)
def clash():
    import mech_guard as G, mech_cond as MC, mech_lines as LI; bad = []; A, B, W, I = MC.segs(); W = np.asarray(W).reshape(len(A), -1).max(1); own = ('LRV', 'LAV', 'LPD', 'LMW', 'LMS', 'LMA', 'LAU', 'LHU')
    def runs_(a, b, d, tag, tol):
        a, b = np.array(a, float), np.array(b, float)
        for i in np.flatnonzero(((np.minimum(A, B)-d/2-.6 < np.maximum(a, b)) & (np.maximum(A, B)+d/2+.6 > np.minimum(a, b))).all(1)):
            g = LI.seg(a, b, A[i], B[i])-W[i]/2-d/2
            if tag[:3] == 'LMS' and I[i][2][:3] == 'JSW': continue      # they join there
            if g < tol and I[i][2][:3] not in own and not (I[i][2][:4] == 'LAR-' and 'top' in tag): bad.append((tag, ' '.join(map(str, I[i][:3])), round(float(g), 2)))
    BO = bodies(); T = {'S': ('heat_s', 1), 'P': ('heat_p', -1)}
    for k in (1, -1):
        for n, a, b, d in BO: runs_((k*a[0], *a[1:]), (k*b[0], *b[1:]), d, 'loop: '+n, .05)
    for s, t, P, d in pipes():
        k = 1 if t[4] == 'S' else -1; hm = 'heat_s' if k > 0 else 'heat_p'
        for a, b in zip(P, P[1:]):
            runs_(a, b, d, t, .05)
            for n, p, q, e in BO:
                lid = t[:3] == 'LMW' and 'drive' in n or t[:3] in ('LRV', 'LAV') and ('top' in n or 'drive' in n) and a[2] >= 23.7; pan = t[:3] == 'LPD' and ('pan' in n or 'frame' in n)
                g = LI.seg(np.array(a), np.array(b), np.array((k*p[0], *p[1:])), np.array((k*q[0], *q[1:])))-d/2-e/2; g < .1 and not lid and not pan and bad.append((t, 'loop: '+n, round(float(g), 2)))
            lo, hi = np.minimum(a, b)-d/2, np.maximum(a, b)+d/2
            if abs(a[0]-b[0]) > 1 and t[:3] not in ('LMW', 'LMS', 'LMA', 'LAU', 'LHU'): continue
            for m, z0, z1 in ((hm, -23.9, 23.6), ('cistern', -48., -36.8)) if t[:3] not in ('LMW', 'LMS', 'LMA', 'LAU', 'LHU') else (('cistern', -60., -26.5), (hm, -60., -26.5)) if t[:3] in ('LAU', 'LHU') else ((hm, 26.45, 36.), ('shield', 26.45, 36.), *([('plant_u', 32.1, 36.)] if max(a[1], b[1]) < -388.7 else [])): u, v = max(lo[2], z0), min(hi[2], z1); n = sum(G.inside(m, (*lo[:2], u_), (*hi[:2], v_)) for u_, v_ in ((u, min(v, -.35)), (max(u, .05), v)) if v_-u_ > .05); n and bad.append((t, m, n, [round(float(q), 1) for q in (*lo, *hi)]))
    x, y = SK.at; lx, ly, lz = SK.size
    for k, m in ((1, 'heat_s'), (-1, 'heat_p')): lo, hi = (min(k*(x-lx/2), k*(x+lx/2)), y-ly/2, SK.z), (max(k*(x-lx/2), k*(x+lx/2)), y+ly/2, SK.z+lz); q = G.inside(m, lo, hi), G.inside('shield', lo, hi), [v for v in G.near(lo, hi) if v[2][:3] != 'LMW' and v[2][:3] != 'LMS']; any(q) and bad.append(('skid LMX', *map(str, q)))
    return sorted(set(map(str, bad)))
def checks():
    c = clash(); g = gas(); mine = [q for q in c if not q.startswith("('loop")]; return [('Lead loops: pipes from discs, pans and air valves clear ship model, loops and runs of all sets', not mine, f'{len(pipes())} pipes {mine[:4] or ""}'), ('Lead loops: runs of all sets clear the bodies of the 3D CAD set', len(c) == len(mine), f'{[q for q in c if q not in mine][:4] or "none in the way"}'), ('Gas of a broken tube through DN600', g.v < 80 and g.dp < 10e3, f'{g.v:.0f} m/s, {g.dp/1e3:.1f} kPa over {g.L:.0f} m'), ('Motor water: tank after a burn of 30 days from the most it may have', water().rise < 2., f'{water().end:.1f} degC'), ('Three of four discs of the cistern carry the full dump and this gas together', g.use < 1.05, f'{100*g.use:.0f} %')]
def coolers():
    """side by side: what the hall coolers take today and what is asked, kW a side"""
    import mech_plant as MP; h = next(q for q in MP.design().halls if q.k == 'HEH'); return N(now=h.cool1, room=h.sens, n=h.units, duty=h.duty)
def open_points():
    g, h, c = gas(), heat(), coolers(); return [
        ('Lead loops: pipes at vessels that slide', f'Hot, exchangers and columns stand up to {move().x} m along x and {move().y} m along y from their cold place, lids {move().z} m higher (cad/equipment/lead_growth.csv, friction under 7 %). Disc pipes LRV, air pipes LAV and argon at the lids get three bellows with hinges each, so that no pipe holds a vessel; not drawn, because the vessels change again. M-267 is not final', '3D CAD set, mechanical'),
        
        ('Lead loops: steel of the shells', f'Counted with the 3D CAD set\'s own figures (dense brick {K_B:g}, fibre {K_F:g} W/mK) the steel is not at 750 K but at {h.tcold:,.0f} to {h.tmax:,.0f} K: the brick lets far more heat in than the fibre lets out. At that heat 9Cr steel has no strength. To hold 750 K, {h.side(h.take)/1e3:.0f} MW a side would have to be taken from the steel. Recommended: insulating brick of 0.3 W/mK that carries 4 MPa, and, agreed, gas from the compressor outlet (663 K, 4 MPa) in channels on the steel, about {(h.side(h.in3)-h.side(h.held))/1e3:.1f} MW a side that stay in the loop. If that gas stops the steel of the pipes warms by about {water().k3:.0f} K an hour, by our count; the dump takes {water().dump:.0f} minutes. Reactor stays off until this is drawn', '3D CAD set, maker'),
        ('Heat into the heat exchanger halls', f'{h.side(h.free):,.0f} kW a side as drawn, {h.side(h.held):.0f} kW a side if the steel is held at 750 K. The hall coolers take {c.now:.0f} kW a side today. New coolers wait for the answer above', 'Captain, 3D CAD set'),
        ('Pump motors of the lead: heat into the shield tank', f'Decided by the Captain. {water().kw:.0f} kW warm the tank by {water().rise:.1f} K in a burn of {BURN:.0f} days; a burn starts only at {T1_:.0f} degC or less. Back again with the {SPARE:.0f} kW the aft radiators have to spare: {water().back:.0f} days. While the reactor is off the reactor loops give nothing to the heat pump SHP-29-1; with that room too {water().back2:.0f} days', 'Control'),
        ('Shield tank warmer than 24 degC', f'M-243 counts with at most {water().lim:.0f} degC for charging the jump drive. At {T1_:.0f} degC and more its cooling water gets 6 to 8 K warmer than designed. Decided by the Captain: no charging over {water().lim:.0f} degC until the electrical set proves more; first cool, then charge. With {SPARE:.0f} kW alone that takes {water().toc:.0f} days after a long burn from {T1_:.0f} degC. A burn from 18 degC ends under 20: then no wait. Recommended: start long burns at 22 degC or less if a jump is to follow. If the reactor has to be cooled by the tank right after a burn, the aft half boils after {water().boil:.1f} days, from 30 degC after 16.2, M-255', 'Captain, Electrical'),
        ('Room of the pump motors', 'z 26.4 to 36: cabin air at all times, tight against the hall. Our supply and return come from the upper engine plant, sensors for argon and xenon over the floor. Wanted: way in, hoist for 10 t, kerb of 100 mm round each shaft hole, so that no water can run down onto the lid of the lead', 'Architecture, structure'),
        ('Spaces under the heat exchanger halls', f'Two on each side, parted by HL1 and HL2 (S-157). Lead drains: about {US.v:,.0f} m3, {UQ:.0f} L/s from and to the lower engine plant at x {US.x[0]} and {US.x[1]}, z {US.z}: the ducts run in the depth of the floor between engine halls and lower plant, z -32 to -28; tight valves shut on argon, dust or heat. Hydrogen line: about {UH.v:,.0f} m3, no duct to any other space; {UQ:.0f} L/s go in a circle, from under the hall floor over a catalyst that burns hydrogen at room heat, and back below. No air is lost to space. Nobody works in either while the reactor runs or LH-31 is cold. Wanted: hole 400 with a ring twice a side in each web of that floor they cross, and at y -388, a hatch from the hall into each', 'Structure, fire protection, architecture'),
        ('Lids of the pump columns', 'Flanges end 250 mm under the ceiling. Pipes DN500 and DN600 go on inside the roof between its two plates; webs need holes. Simpler: necks out of the side of the column over the lead, z 22.6', '3D CAD set, structure')]
def move():
    """3D CAD set 079e998: exchangers and columns slide 0.25 to 0.4 m when hot and grow 0.26 m upwards"""
    return N(x=.4, y=.2, z=.26)
def loads():
    w = water(); mt = lambda k: next(q for q in (1.1, 1.5, 2.2, 3., 4., 5.5) if q >= 1.15*k); return [(f'LMP-26-{s}{i+1}', 'Water pump of the lead pump motors'+', standby'*(i == 1), w.kp, 'AB'[i]) for s in 'SP' for i in (0, 1)]+[(f'LMP-26-{s}{i+3}', 'Shield water pump of the exchanger LMX'+', standby'*(i == 1), w.kps, 'AB'[i]) for s in 'SP' for i in (0, 1)]+[(f'LMF-32-{s}{i+1}', 'Supply fan of the motor room'+', standby'*(i == 1), AIR_L/1000*250/.5/1000, 'AB'[i]) for s in 'SP' for i in (0, 1)]+[(f'LUF-32-{s}{i+1}', 'Supply fan of the space under the heat exchanger hall'+', standby'*(i == 1), UQ/1000*400/.5/1000, 'AB'[i]) for s in 'SP' for i in (0, 1)]+[(f'LHF-29-{s}{i+1}', 'Fan of the hydrogen space, no sparks, over the catalyst'+', standby'*(i == 1), UQ/1000*900/.5/1000, 'AB'[i]) for s in 'SP' for i in (0, 1)]
def points(): return [(f'LMX-26-{s}', f'Exchanger of the lead pump motors, {n}: flow, water in and out', 'L/s, degC', 'Alarm at 48 degC; no water: pumps of the lead run down') for s, n in (('S', 'starboard'), ('P', 'port'))]+[(f'AQ-26-{s}{i+1}', f'Oxygen, argon and xenon over the floor of the motor room, {n}', '%', 'Under 19.5 % oxygen or 1 % argon or xenon: alarm, supply stays on, return shuts, nobody goes in') for s, n in (('S', 'starboard'), ('P', 'port')) for i in range(2)]+[(f'AH-29-{s}{i+1}', f'Hydrogen under the hall floor, {n}, highest point', '% of the lower limit', '10: alarm; 25: LH-31 shuts and empties, nobody in; both spaces have it') for s, n in (('S', 'starboard'), ('P', 'port')) for i in range(4)]+[(f'AP-29-{s}', f'Argon, xenon, lead dust and heat at the drains, {n}', '%, mg/m3, degC', 'Alarm; supply and return shut') for s, n in (('S', 'starboard'), ('P', 'port'))]+[('TT-15-LM', 'Shield tank before a burn', 'degC', f'Over {T1_:.0f}: no permit for a burn'), ('IL-LM-1', 'Length of a burn', 'days', f'Alarm at {BURN-2:.0f}, end at {BURN:.0f}')]
def write():
    write_csv('M_lead_points', ['tag', 'what', 'range', 'does'], points())
    write_csv('M_lead_holes', ['part', 'pipe', 'x', 'y', 'z', 'clear hole mm', 'sides'], [(*h, 'starboard, port mirrored') for h in holes()])
def sheet(no, pdf):
    from mech_draw import wrap_text; g, h, c = gas(), heat(), coolers(); s = Sheet(no, 'Lead loops: relief, drains, heat', '1:250, 1:400', 'Heat exchanger halls, starboard; port is the mirror image', where=[(-24., box(k*37, -384, k*83, -304)) if k > 0 else (-24., box(-83, -384, -37, -304)) for k in (1, -1)])
    s.t(24, 566, '1  Hall from above, bodies of the 3D CAD set and our pipes, 1:250', 10, w='bold'); a = s.view(24, 356, 332, 200, -386, -84.5, 250, z=-24.); draw(a, T2(box(37, -384, 83, -354.4)), '#f6f7f8', INK, .7, 1); draw(a, T2(box(37, -345.6, 83, -304)), '#f6f7f8', INK, .7, 1); label(a, *t2((60, -350)), 'pylon spar', 2.1, GR, 9, box_=False)
    for n, p, q, d in bodies():
        if 'pan' in n or 'frame' in n: continue
        dx, dy = q[0]-p[0], q[1]-p[1]; col = '#f3d9b8' if 'gas' not in n else '#dfe5ea'
        if abs(dx)+abs(dy) < .1: draw(a, T2(Point(p[0], p[1]).buffer(d/2)), '#efc793' if 'exch' in n or 'column' in n else '#cfd4d8', INK, .6, 5 if 'exch' in n else 6)
        else: draw(a, T2(LineString([p[:2], q[:2]]).buffer(d/2, cap_style=2)), col, GR, .35, 3 if 'cold' in n else 4)
    line(a, [t2((79, -386)), t2((79, -302))], '#5b3f8c', 1.4, 2, '--'); label(a, *t2((79, -322)), 'liquid hydrogen,\nz -30', 2., '#5b3f8c')
    for n, t, P, d in pipes():
        if t[4] != 'S' or t[:3] in ('LMW', 'LMS', 'LMA', 'LAU', 'LHU'): continue
        cl = {'LRV': RED, 'LAV': BL, 'LPD': GRN}[t[:3]]; line(a, [t2(q[:2]) for q in P], cl, 1.5, 8); [draw(a, T2(Point(*P[i][:2]).buffer(d/2)), 'w', cl, .9, 9) for i in (0, -1)]; e = P[-1] if t[:3] != 'LPD' else P[0]
        ox = {'LRV-S1': (2.2, 0), 'LRV-S2': (3.1, 1.), 'LAV-S1': (-2.6, 2.), 'LAV-S2': (-2.6, -2.)}.get(t, (4.0, 1.5 if t[-1] != 'C' else -4.4)); label(a, *t2((e[0]+ox[0]*(1 if t[:3] != 'LPD' or t[-1] != 'C' else .9), e[1]+(ox[1] if t[-1] != 'C' or t[:3] != 'LPD' else 0.))), t, 2.1, cl)
    for b, q in LOOP.items(): [label(a, *t2((x, y)), f'exchanger {i+1}', 2., INK, 9, box_=False) for i, (x, y) in enumerate(q.v)]; label(a, *t2(q.col), 'pump\ncolumn', 1.9, INK, 9, box_=False)
    s.bar(24, 346, 250); s.bow(150, 347)
    s.t(372, 566, '2  Along the hall at x 48, looking to port, 1:400', 10, w='bold'); b = s.view(372, 346, 210, 212, -386, -50, 400, kind='section'); [draw(b, box(*q), '#f6f7f8', INK, .7, 1) for q in ((-384, -24, -354.4, 24), (-345.6, -24, -304, 24))]; draw(b, box(-384, -48, -304, -36), '#f3f1ea', INK, .7, 1); [draw(b, box(y0, z0, y1, z1), '#d5d9dd', INK, .4, 2) for y0, y1, d in ((-384, -354.4, 2.0), (-345.6, -304, 2.4)) for z0, z1 in ((24, 24+d), (-24-d, -24))]
    label(b, -330, -42, 'cistern, z -48 to -36', 2.1, GR); line(b, [(-386, -30), (-304, -30)], '#5b3f8c', 1.2, 3, '--'); label(b, -318, -30, 'liquid hydrogen, x 79', 1.9, '#5b3f8c')
    for n, p, q, d in bodies():
        if 'exchanger' in n or 'pan' in n: continue
        if abs(p[2]-q[2]) > .1: draw(b, box(p[1]-d/2, min(p[2], q[2]), p[1]+d/2, max(p[2], q[2])), '#efc793' if 'hot' not in n and 'cold' not in n else '#f3d9b8', INK, .5, 4)
        elif abs(p[1]-q[1]) > .1: draw(b, box(min(p[1], q[1]), p[2]-d/2, max(p[1], q[1]), p[2]+d/2), '#f3d9b8', GR, .35, 3)
    for n, t, P, d in pipes():
        if t[4] == 'S' and t[:3] in ('LRV', 'LAV', 'LPD') and (t[:3] != 'LPD' or t[-1] == 'C'): line(b, [(q[1], q[2]) for q in P], {'LRV': RED, 'LAV': BL, 'LPD': GRN}[t[:3]], 1.8, 8)
    leader(b, (-344.75, 6), (-333, 8), f'LRV, bore 600,\noutside {OUT*1000:.0f}', 2., RED, 'left'); leader(b, (-338.2, 23), (-330, 19), 'LAV, air DN500', 2., BL, 'left'); leader(b, (-341, 30), (-331, 31), 'motor 1,900 kW', 2., INK, 'left'); leader(b, (-341, -33), (-333, -33.5), 'LPD, drain DN300', 2., GRN, 'left'); s.bar(372, 338, 400)
    y = s.table(24, 330, [('Wall of a fore loop', 46, 'l'), ('m', 12, 'r'), ('Lead K', 15, 'r'), ('W/m into the hall', 28, 'r'), ('Steel K', 16, 'r'), ('W/m if held at 750 K', 32, 'r'), ('W/m to take off', 26, 'r')], [(n, f'{l:.0f}', f'{T:,.0f}', f'{q0:,.0f}', f'{t:,.0f}', f'{q1:,.0f}', f'{u-q1:,.0f}') for n, l, T, q0, t, q1, u in h.rows]+[('One side of the ship, kW', '', '', f'{h.side(h.free):,.0f}', '', f'{h.side(h.held):,.0f}', f'{h.side(h.take):,.0f}')], 7.2, head='3  Heat through the walls as the 3D CAD set drew them')
    s.table(24, y-14, [('One broken tube, and the cistern', 128, 'l'), ('', 47, 'r')], [('Helium and xenon, kg/s at K', f'{g.m:g} at {g.T:,.0f}'), ('In the pipe, m3/s and m/s', f'{g.q:.1f} and {g.v:.0f}'), (f'Loss over {g.L:.0f} m, kPa', f'{g.dp/1e3:.1f}'), ('Cistern, shut: rises by, Pa/s', f'{g.rise:.0f}'), ('Until its valves shut at 115 kPa, min', f'{g.t115:.0f}'), ('Three discs of the cistern, full dump and this gas, of what they carry', f'{100*g.use:.0f} %'), ('Weight of one pipe, t', f'{g.t:.0f}'), ('Steel of the pipe while hot gas flows, K', f'{g.ts:.0f}'), ('Growth of the pipe over the hall floor, mm', f'{g.grow:.0f}')], 7.4, head='4  Relief')
    H = holes(); s.table(222, 330, [('Hole for set S, starboard', 48, 'l'), ('Pipe', 28, 'l'), ('x', 14, 'r'), ('y', 24, 'r'), ('z', 28, 'r'), ('mm', 13, 'r')], [(p, t, f'{x:g}' if not isinstance(x, str) else x, f'{y:g}' if not isinstance(y, str) else y, z, f'{d:,}') for p, t, x, y, z, d in H], 6.4, head='5  Holes, port mirrored; list M_lead_holes.csv')
    wrap_text(s, 396, 322, ['#Shells: gas along the steel, not yet drawn', f'The steel "kept at 750 K" is not kept there by anything. With dense brick of {K_B:g} W/mK inside and fibre of {K_F:g} outside it goes to {h.tcold:,.0f} to {h.tmax:,.0f} K, and steel of 9 % chromium has no strength there. Brick of 0.3 W/mK alone does not help enough: up to {h.t3:,.0f} K.', f'Agreed with the 3D CAD set: brick of 0.3 W/mK that carries 4 MPa, and part of the gas from the compressor outlet, 663 K, in channels on the steel, {(h.side(h.in3)-h.side(h.held))/1e3:.1f} MW a side. The heat stays in the loop, no radiator. The set draws it; a maker has to confirm.', '#Hall air', f'Coolers today: {c.now:.0f} kW a side for lamps, fans and 150 kW of machines. Needed: {h.side(h.held):.0f} kW more with steel at 750 K. Not drawn before the shells are settled.', '#If the gas along the steel stops', f'The steel of the pipes then warms by about {water().k3:.0f} K an hour with brick of 0.3 W/mK, {water().k15:.0f} with the dense brick. The dump takes {water().dump:.0f} minutes with three pipes, 25,000 t. So there is time to stop and dump. The 3D CAD set has to confirm it for its shells.'], 285, 8, low=24)
    wrap_text(s, 396, 158, ['#Relief pipes LRV', 'From the disc up into the roof, over and down through hall, floor and roof of the cistern, never to space. Lead drops that come along fall back into the column or on into the cistern. No valve, open at the end. Cistern pressure of 130 kPa can stand behind the disc: it needs a back support. Fixed at the hall floor, bellows under the ceiling. Aft it bends under the hall floor, clear of a pillar of the cistern. The line of liquid hydrogen no longer runs under this hall, set P: x 79, z -30, behind the wall HL1.', '#Drains LPD', 'Straight down; from the outer exchanger 15 degrees down to x 57.4. At the mouth a flap that 50 mm of lead push open and the pressure of the cistern pushes shut, so no hot gas blows back into the hall. Second wall of steel under the floor. A small leak freezes in the pan and stays there.', '#Air valves LAV', 'They let hall air in only if the argon fails: air burns silicon carbide and makes lead oxide.'], 285, 8, low=24)
    w = water(); s.t(24, 186, '6  Motor room starboard from above, z 26.4 to 36, 1:400', 10, w='bold'); v = s.view(24, 62, 220, 118, -390.8, -84, 400, z=26.4); draw(v, T2(box(37, -384, 83, -304)), '#f6f7f8', INK, .7, 1); draw(v, T2(box(37, -391.5, 44, -388)), '#e6eaee', GR, .5, 1); label(v, *t2((47.6, -386.5)), 'upper\nplant', 1.9, GR)
    for b_, q in LOOP.items(): draw(v, T2(Point(q.col).buffer(.92)), '#cfd4d8', INK, .7, 6); label(v, *t2((q.col[0]-3.0, q.col[1])), f'motor {b_}', 2., INK)
    draw(v, T2(box(SK.at[0]-SK.size[0]/2, SK.at[1]-SK.size[1]/2, SK.at[0]+SK.size[0]/2, SK.at[1]+SK.size[1]/2)), '#f5c78f', INK, .8, 6); leader(v, t2((53.2, -373.6)), t2((61, -370)), 'LMX-26-S, exchanger\nand four pumps', 2., INK, 'left')
    for n, t, P, d in room(): line(v, [t2(q[:2]) for q in P], {'LMW': BL, 'LMS': GRN, 'LMA': OR}[t], 1.1, 5, '--' if 'return' in n else '-')
    label(v, *t2((52.4, -349)), 'motor water DN80, z 29.6', 1.9, BL); label(v, *t2((39.3, -330)), 'air 250 round', 1.9, OR); [draw(v, T2(Point(x_, -378).buffer(.26)), 'w', GRN, 1., 7) for x_ in (47., 55.)]; label(v, *t2((57.8, -379)), 'shield water JSW', 1.9, GRN); s.bar(24, 50, 400); s.bow(150, 51)
    s.table(250, 190, [('Motors, shield tank, air', 108, 'l'), ('', 34, 'r')], [('Heat of four motor sets, kW', f'{w.kw:.0f}'), (f'Tank warms in a burn of {BURN:.0f} days, K', f'{w.rise:.1f}'), (f'Tank after it, from {T1_:.0f} degC', f'{w.end:.1f}'), (f'Longest burn from 22 / 23 / 24 degC that ends at {w.lim:.0f}, gauge 0.3 K, days', f'{w.long(22):.0f} / {w.long(23):.0f} / none'), (f'Heat pump takes out with {SPARE:.0f} kW to spare, kW', f'{w.out:.0f}'), ('Days until the tank is back', f'{w.back:.0f}'), ('the same, with the share of the reactor loops too', f'{w.back2:.0f}'), ('Motor water a side, L/s, degC', f'{w.q:.1f}, {w.t[0]:.0f}/{w.t[1]:.0f}'), ('Shield water a side, L/s, m/s', f'{w.qs:.1f}, {w.vs:.1f}'), ('Exchanger, m2', f'{w.A:.0f}'), ('Pumps, each 1 of 2: motor water / shield water, kW', f'{w.kp:.1f} / {w.kps:.1f}'), ('Air a side, L/s', f'{AIR_L:.0f}')], 7.2, head='7  Water and air for the motors')
    wrap_text(s, 250, 98, ['#Limits for a burn, Captain', f'Longest burn {BURN:.0f} days without a break. It starts only with the shield tank at {T1_:.0f} degC or less, the next long one only when it is back there.', '#Jump drive, Captain', f'After a long burn first cool, then charge: no charge with the tank over {water().lim:.0f} degC. With the {SPARE:.0f} kW alone that takes {water().toc:.0f} days from {water().end:.0f} degC.', '#Water over lead', 'No pipe over a shaft hole, kerb 100 mm round it, tray under the exchanger: water on the lead would flash to steam.', '#Heavy gas', 'Argon and xenon lie on the floor: the return takes air there.'], 142, 7.4, low=20)
    s.t(396, 92, '8  Under the hall at y -345, looking to the bow, 1:800', 10, w='bold'); e = s.view(396, 34, 110, 54, 20, -61, 800, kind='section'); HUL = [(20, -57.7), (50, -57.7), (60, -53.), (65, -50.5), (72, -47.2), (78, -44.3), (82, -42.4), (86, -37.9), (88, -26)]
    line(e, HUL, INK, 1.6, 6); draw(e, box(37, -26, 87.5, -24), '#d4d8dc', INK, .5, 4); draw(e, box(20, -48, 60, -36), '#f3f1ea', INK, .6, 3); draw(e, box(74, -46.2, 75.2, -26), '#b08a5a', INK, .5, 5); label(e, 40, -42, 'cistern', 1.9, GR); label(e, 66.5, -37, 'lead\ndrains', 1.9, GRN); draw(e, Point(79, -30).buffer(.45), 'w', '#5b3f8c', 1., 7); leader(e, (79, -30), (92, -33), 'LH-31', 1.9, '#5b3f8c', 'left'); leader(e, (74.6, -45), (80, -52), 'HL1', 1.9, INK, 'left')
    for n, t, P, d in under(): draw(e, Point(P[0][0], P[0][2]).buffer(.45), 'w', OR, 1., 7)
    leader(e, (UH.x, UH.z[0]), (92, -22), 'air in a circle', 1.9, OR, 'left'); leader(e, (US.x[0], US.z), (28, -29), 'supply, return,\naft in the depth\nof the floor', 1.9, OR); s.bar(396, 26, 800)
    s.key([('line', RED, '-', 'Gas and lead drops to the cistern', 2), ('line', GRN, '-', 'Drain of a catch pan', 2), ('line', BL, '-', 'Air into the column', 2), ('line', '#5b3f8c', '--', 'Liquid hydrogen, set P', 1.4), ('line', OR, '-', 'Air of the motor room', 1.2), ('#efc793', INK, None, 'Vessels with lead'), ('#f3d9b8', GR, None, 'Lead pipes')], 566); s.notes(['#NOT FINAL', 'The 3D CAD set is making the exchangers longer and changes the lids of the columns. Disc, air and argon lines, coolers and insulation here belong to the old vessels.', '#Status', 'Concept. Condition: the reactor stays off until the gas along the shells is drawn.', '#From others', 'Bodies, flanges and gas flow: 3D CAD set, lead_exchangers.', '#Assumed', 'Hall 40 degC. Inside of the relief pipe: 100 mm fibre, lining of silicon carbide.', '#Checked', 'Pipes against the ship model as it is seen, the bodies and all runs, both sides.', '#Not checked', 'Heat from the hall through its roof into the motor room. Growth of the lead pipes, supports of our pipes, webs in the roof (places not known), hammer when a disc breaks.', '#See', 'M-251, M-260, M-263, S-155, S-162.'], 470, size=7.8, width=62); s.save(pdf)
JOBS = [('M-267', sheet)]
if __name__ == '__main__':
    import sys, mech_plant
    if len(sys.argv) > 1:
        from sheet import load; from matplotlib.backends.backend_pdf import PdfPages
        load(); p = PdfPages(sys.argv[1]); sheet('M-267', p); p.close()
    else:
        g = gas(); h = heat(); print({k: round(v, 3) for k, v in vars(g).items()}); [print(*(round(q, 1) if isinstance(q, float) else q for q in r)) for r in h.rows]; [print(q) for q in checks()]; [print(q) for q in clash()]
