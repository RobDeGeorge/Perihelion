"""The cooler of the reactor cooling stands in molten lead: what freezes on its tubes in 30 days, and what hot lead does to the tubes in the first minutes. Sheet M-258. Hand calculation, first order.   run: python mech_freeze.py [out.pdf]"""
import math, functools, mech_decay as DC; from sheet import *; from types import SimpleNamespace as N; from scipy.optimize import brentq
TF, KS, KL, HL, LAT = 600.6, 30., 17., 4000., 23.0      # K; W/mK solid and liquid lead; W/m2K from moving lead to a wall, Nusselt 8 on 34 mm; kJ/kg
TB = N(d0=.020, d1=.025, d2=.0251, d3=.030, k=22., hw=2.0e4, hg=5000., n=100, L=4., p=.060)      # double tube: bore, inner tube, gap of helium 0.05 mm, outer tube, m; W/mK of alloy 690 when hot; water, gap W/m2K; tubes of a loop, length, pitch
GAP, E_, AL, NU = .30, 1.75e11, 15.5e-6, .30      # m of open lead between bundle and vessel; Pa, 1/K, alloy 690 at 500 degC
RW = 1/(math.pi*TB.d0*TB.hw); R1 = math.log(TB.d1/TB.d0)/2/math.pi/TB.k; RG_ = 1/(math.pi*TB.d1*TB.hg); R2 = math.log(TB.d3/TB.d2)/2/math.pi/TB.k; RT = RW+R1+RG_+R2      # mK/W
RB = math.sqrt(TB.n*.866*TB.p**2/math.pi); NO = int(2*math.pi*RB/TB.p); VES = 2*(RB+GAP)      # m radius of the bundle, tubes in its outer row, m inside of the vessel
@functools.lru_cache(None)
def water(q, Tw=40.):
    """mean temperature of the water in a loop that carries q MW into a tank of Tw, K"""
    f = lambda Th: DC.loop(Tw, Th)[0]-q
    if f(300.) < 0: Th = 300.
    elif f(60.) > 0: Th = 60.
    else: Th = brentq(f, 60., 300., xtol=.5)
    return (Th+DC.loop(Tw, Th)[1])/2+273.15, Th
def skin(Q):
    """Q MW in one loop -> state of the bundle"""
    o = N(); o.Tw, o.Th = water(Q); q = Q*1e6/TB.n/TB.L; ro = TB.d3/2; o.q = q; To = o.Tw+q*RT
    if To >= TF: o.s, o.kind, o.Tb = 0., 'clean', To+q/(2*math.pi*ro*HL); return o
    r = ro*math.exp(2*math.pi*KS*((TF-o.Tw)/q-RT)) if (TF-o.Tw)/q-RT < .05 else 9.
    if r < .5*TB.p: o.s, o.kind, o.Tb = r-ro, 'skin', TF+q/(2*math.pi*r*HL); return o
    qo = Q*1e6/NO/TB.L; g = lambda z: qo*(RT+math.log(2*TB.p/math.pi/TB.d3*math.sinh(2*math.pi*z/TB.p))/2/math.pi/KS)-(TF-o.Tw); lo = TB.p/2
    if g(lo) > 0: o.s, o.kind, o.Tb = lo-ro, 'partly', TF+qo/(TB.p*HL); return o      # the outer rows still carry it
    z = brentq(g, lo, 6.); o.s, o.kind, o.Tb = z, 'block', TF+Q*1e6/(2*math.pi*(RB+z)*TB.L*HL); return o
def shock(T, hl=HL, Q=None):
    """lead of T K on a tube that carries water of 250 degC -> kW/m, K at the outer face, K across both walls, MPa from heat in both, MW/m2 in the bore"""
    Tw = 523.; q = (T-Tw)/(RT+1/(math.pi*TB.d3*hl)); s = lambda d: E_*AL*d/2/(1-NU)/1e6; a, b = q*R1, q*R2; return q/1e3, T-q/(math.pi*TB.d3*hl), a, b, s(a), s(b), q/math.pi/TB.d0/1e6
HRS = (1, 3, 6, 12, 24, 72, 168, 336, 720)
@functools.lru_cache(None)
def table(): return [(h, DC.heat(h*3600.), *(skin(min(DC.heat(h*3600.)/n/4, 14.)) for n in (2, 1))) for h in HRS]
def checks():
    t = table(); return [('Reactor cooler in lead: the frozen block stays inside its vessel for 30 days, both groups and one', max(q.s for r in t for q in r[2:] if q.kind == 'block') < GAP-.05, f'at most {1e3*max(q.s for r in t for q in r[2:] if q.kind == "block"):.0f} of {GAP*1000:.0f} mm'), ('Reactor cooler in lead: lead over 610 K melts, reactor stays cooled', max(q.Tb for r in t for q in r[2:]) < 1000, f'lead at the bundle at most {max(q.Tb for r in t for q in r[2:]):.0f} K')]
def open_points():
    a = shock(1560); b = shock(950); return [('LIFE SAFETY, for the maker of the reactor: cooler RCL in molten lead', f'Lead of 1,560 K heats the outer tube to {a[1]:.0f} K: no steel or nickel alloy holds 15 MPa there. The lead that reaches the tubes must be 950 K at most, {b[1]:.0f} K in the tube. Recommended: the cooler draws from the cold side, and a jet pump mixes its own cooled lead into the inlet. M-258', 'Owner; maker of the reactor'), ('Cooler RCL freezes to one block of lead within days', f'That is allowed. The block grows {1e3*max(q.s for r in table() for q in r[2:] if q.kind == "block"):.0f} mm over the bundle in 30 days, so {GAP*1000:.0f} mm of open lead have to stay round it. Its pipes for lead need heaters on the life safety supply. M-258', 'Maker of the reactor; electrical')]
def sheet(no, pdf):
    from mech_draw import wrap_text
    s = Sheet(no, 'Reactor cooling: frozen lead on the cooler, hot lead on the tubes', '1:20, 1:1', 'Cooler of one loop in its own vessel of molten lead. Hand calculation', where=(0, box(-15, -359, 15, -329))); RED, BL, GR, LD, SO = '#b3261e', '#1f5f99', '#6b7680', '#c9ced2', '#7d868d'; t = table(); zb = t[-1][2].s
    a = s.view(24, 400, 150, 140, -1.5, -1.4, 20); s.t(24, 556, '1  Cooler of one loop, cut, 1:20', 10, w='bold'); draw(a, Point(0, 0).buffer(VES/2+.03), '#5d6a75', INK, .6, 1); draw(a, Point(0, 0).buffer(VES/2), '#f3d9c0', INK, .4, 2); draw(a, Point(0, 0).buffer(RB+zb), LD, SO, .7, 3)
    P = [(i*TB.p+(j % 2)*TB.p/2, j*TB.p*.866) for i in range(-9, 10) for j in range(-10, 11)]; P = sorted(P, key=lambda p: math.hypot(*p))[:TB.n]
    for p in P: draw(a, Point(p).buffer(TB.d3/2), 'w', BL, .4, 5)
    leader(a, (RB+zb-.02, .1), (.95, .95), f'solid lead after 30 days,\nboth groups: {zb*1000:.0f} mm', 2.2, SO, 'left'); leader(a, (0, -(RB+GAP-.05)), (.55, -1.25), 'open lead, flows round the block', 2.2, RED, 'left'); leader(a, (-.1, .1), (-1.4, .95), f'{TB.n} double tubes,\n{TB.L:.0f} m long', 2.2, BL, 'left'); dim(a, (-VES/2, -1.32), (VES/2, -1.32), 0, 6); s.bar(24, 390, 20)
    b = s.view(200, 430, 100, 100, -.05, -.05, 1); s.t(200, 556, '2  One tube with its skin, 1:1', 10, w='bold'); draw(b, Point(0, 0).buffer(TB.p/2), LD, SO, .7, 1); draw(b, Point(0, 0).buffer(TB.d3/2), '#c8a26b', INK, .5, 2); draw(b, Point(0, 0).buffer(TB.d2/2), 'w', RED, .5, 3); draw(b, Point(0, 0).buffer(TB.d1/2), '#d9b27c', INK, .5, 4); draw(b, Point(0, 0).buffer(TB.d0/2), '#dcebf5', BL, .5, 5); label(b, 0, 0, 'water\n15 MPa', 2.2, BL, 9); leader(b, (.0135, .004), (.032, .030), 'outer tube 30 x 2.5,\nholds 15 MPa', 2.1, INK, 'left'); leader(b, (-.0088, -.0089), (-.046, -.036), 'gap with helium,\nalarm on pressure', 2.1, RED, 'left'); leader(b, (0, .024), (-.046, .040), 'solid lead', 2.1, SO, 'left'); s.p.add_patch(plt.Rectangle((200, 424), 50, 1.8, fc=INK, ec=INK, lw=.6)); s.t(225, 419, '50 mm', 7, ha='center')
    K = {'clean': 'nothing frozen', 'skin': 'skin on each tube', 'partly': 'inner rows closed', 'block': 'one block'}; c = lambda q: (f'{q.q/1e3:.1f}', K[q.kind], f'{q.s*1000:.0f}', f'{q.Tb:.0f}')
    y = s.table(24, 366, [('After a stop, h', 30, 'r'), ('Heat MW', 24, 'r'), ('Both groups: kW/m', 34, 'r'), ('state', 44, 'l'), ('mm', 16, 'r'), ('lead K', 20, 'r'), ('One group: kW/m', 34, 'r'), ('state', 44, 'l'), ('mm', 16, 'r'), ('lead K', 20, 'r')], [(f'{h:,}', f'{H:.0f}', *c(p), *c(q)) for h, H, p, q in t], 7.2, head='3  Skin and block of solid lead on the cooler, tank at 40 degC')
    y2 = s.table(24, y-18, [('Lead at the tubes, K', 44, 'r'), ('kW/m', 24, 'r'), ('Outer tube, K', 34, 'r'), ('Across inner / outer wall, K', 58, 'r'), ('Stress from heat, MPa', 50, 'r'), ('Heat in the bore, MW/m2', 54, 'r'), ('Holds', 18, 'l')], [(f'{T:,}', f'{v[0]:.0f}', f'{v[1]:,.0f}', f'{v[2]:.0f} / {v[3]:.0f}', f'{v[4]:.0f} / {v[5]:.0f}', f'{v[6]:.2f}', 'yes' if v[1] < 925 and v[6] < 1.5 else 'NO') for T in (700, 900, 950, 1200, 1380, 1560) for v in (shock(T),)], 7.2, head='4  First minutes: hot lead on a tube with water of 250 degC')
    x0, w_, h_, yb = 345, 320, 150, 390; T0, T1 = math.log10(1), math.log10(720); X = lambda h: x0+w_*(math.log10(h)-T0)/(T1-T0); Y = lambda v: yb+h_*v/300.; s.t(345, 556, '5  Thickness of solid lead over the bundle, mm', 10, w='bold')
    for v in range(0, 301, 50): s.p.plot([x0, x0+w_], [Y(v)]*2, color='#d5dadd', lw=.5); s.t(x0-3, Y(v)-1, f'{v}', 6.5, ha='right')
    for h in HRS: s.p.plot([X(h)]*2, [yb, yb+h_], color='#e6e9eb', lw=.5); s.t(X(h), yb-6, f'{h} h' if h < 24 else f'{h//24} d', 6.5, ha='center')
    s.p.plot([x0, x0+w_], [Y(GAP*1000)]*2, color=RED, lw=1.2, ls='--'); s.t(x0+4, Y(GAP*1000)+2, f'wall of the vessel, {GAP*1000:.0f} mm', 7, c=RED)
    for k, col, m in ((2, BL, 'both groups'), (3, '#c7761a', 'one group')): V = [(X(r[0]), Y(r[k].s*1000 if r[k].kind == 'block' else 0)) for r in t]; s.p.plot(*zip(*V), color=col, lw=1.6); s.t(V[-1][0]-4, V[-1][1]+4, m, 7.5, c=col, ha='right')
    v = shock(1560); u = shock(950)
    wrap_text(s, 345, 366, ['#Does cooling go on when the lead freezes', f'Yes, if {GAP*1000:.0f} mm of open lead stay round the bundle. As the heat falls, the tubes get colder than {TF:.0f} K outside and lead freezes on them. After some hours the gaps between the inner tubes are closed, with both groups after about a week the bundle is one block. Solid lead conducts well, so the outer row of tubes takes the heat through the block. The block grows only until its face passes as much heat as arrives. If more heat comes, the lead gets warmer and melts it back. No valve and no power is needed for that.', '#What must not freeze', 'The two lead pipes from the reactor to the cooler and back, and the open ring round the block. Heaters on them, life safety supply. If they freeze, this loop is lost.', '#To melt the block', 'With heaters from the free surface down, never from inside with hot water: melting lead needs 3.6 % more room and would press on the tubes.'], 330, 8.8, low=20)
    wrap_text(s, 24, y2-14, ['#Hot lead on the tubes', f'Lead of 1,560 K heats the outer tube to {v[1]:,.0f} K and the bore to {v[6]:.1f} MW/m2. Alloy 690 has almost no strength there and the water may boil dry at the wall. So the cooler must never get lead straight from the hot side. With 950 K at most the outer tube stays at {u[1]:.0f} K, the stress from heat at {u[4]:.0f} MPa.', '#Recommended to the maker', 'The cooler draws from the cold side of the reactor. A jet pump without moving parts mixes cooled lead from its own outlet into the inlet until the mixture is under 950 K. In normal running the lead in the vessel stands at about 650 K, held by heaters.'], 300, 8.8, low=20)
    s.key([(LD, SO, None, 'Solid lead'), ('#f3d9c0', INK, None, 'Liquid lead'), ('line', BL, '-', 'Both groups', 1.6), ('line', '#c7761a', '-', 'One group', 1.6)], 566)
    s.notes(['#Status', 'Concept for the maker of the reactor. The cooler is not designed. The 3D CAD set hangs it in the lead of the reactor, without a vessel of its own: then 300 mm have to stay free there.', '#Assumed', f'{TB.n} tubes a loop, pitch {TB.p*1000:.0f} mm, helium gap 0.05 mm. Moving lead gives {HL:,.0f} W/m2K to a wall.', '#Method', 'Steady heat flow at each time. Heat of freezing is left out, and so is the help of the inner tubes when the block is closed. Mean water temperature from M-249.', '#Not checked', 'Limit of heat in the bore, 1.5 MW/m2, is from memory. Lead attacks nickel alloys: coating or iron alloy outside. Flow of the lead by its weight alone.', '#See', 'M-249, M-251, M-260.'], 500); s.save(pdf)
JOBS = [('M-258', sheet, ('M-258',))]
if __name__ == '__main__':
    for r in table(): print(r[0], round(r[1], 1), *[(q.kind, round(q.s*1000), round(q.Tb), round(q.q), round(q.Tw)) for q in r[2:]])
    for T in (700, 900, 950, 1200, 1560): print(T, [round(v, 2) for v in shock(T)])
    print(RB, NO, VES, RT, checks())
