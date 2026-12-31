"""Cistern after a dump of lead: floor of two kinds of brick, heat of floor, roof and walls, lead that floats, the bare hull in normal service. Sheet M-268.   run: python mech_cist.py out.pdf"""
import sys, math, functools, numpy as np
from types import SimpleNamespace as N
from sheet import Sheet, draw, label, leader, line, dim, INK, load
from shapely.geometry import box
RED, BL, OR, GR = '#b3261e', '#1f5f99', '#c7761a', '#5f6b73'
SB, A_, M_, T0 = 5.67e-8, 9500., 25000e3, 1560.; MG, IB, OLD = (.1, 4., 3.0e6), (.3, .3, .9e6), (.2, 4., 3.0e6)      # floor m2, lead kg, K; layers: m, W/mK, J/m3K
LIN, FL_, HU_, RO_ = .4, 350., 300., 900.; TT, HH = [300, 600.6, 601.6, 1600], [0, 300.6*130, 300.6*130+23e3, 300.6*130+23e3+998*146]      # lining of roof and walls m; steel kg/m2 of floor, hull, roof; heat of lead J/kg over K
JET, PL = .5e6, .06                                    # N, one dump pipe; m, splash plate, M-260
@functools.lru_cache(None)
def dump(lay=(MG, IB), hullU=3., Ur=5., M=M_/A_, days=30):
    """lead on the floor, one-dimensional, no heat made in it: rows (day, lead, floor steel, hull, roof steel degC, W/m2 into the reactor hall), most of each"""
    dx = .01; k, c = [], []
    for d, kk, cc in lay: n = max(1, round(d/dx)); k += [kk]*n; c += [cc*dx]*n
    n = len(k); k, c = np.array(k), np.array(c); T = np.full(n, 313.); m = round(LIN/dx); Tc = np.full(m, 313.); cr = .8e6*dx; Ts, Th, Tr = 313., 300., 313.; H = M*np.interp(T0, TT, HH); dt = min(40., .4*min(c)*dx/max(k)); R = N(rows=[], floor=0., hull=0., roof=0., hall=0.); nx = 0
    for i in range(int(days*86400/dt)+1):
        t = i*dt/86400; TL = float(np.interp(H/M, HH, TT))
        if t >= nx: R.rows.append((t, TL-273, Ts-273, Th-273, Tr-273, Ur*(Tr-313))); nx += .25
        q = np.empty(n+1); q[0] = (TL-T[0])/(dx/2/k[0]+.002); q[1:-1] = (T[:-1]-T[1:])/(dx/2/k[:-1]+dx/2/k[1:]); q[-1] = (T[-1]-Ts)/(dx/2/k[-1]+.005); qt = .5*SB*(TL**4-Tc[0]**4); p = np.empty(m+1); p[0] = qt; p[1:-1] = (Tc[:-1]-Tc[1:])*.3/dx; p[-1] = (Tc[-1]-Tr)*.3/dx*2/1.1
        rad = .7*SB*(Ts**4-Th**4)+2.*(Ts-Th); H -= (q[0]+qt)*dt; T += (q[:-1]-q[1:])/c*dt; Tc += (p[:-1]-p[1:])/cr*dt; Tr += (p[-1]-Ur*(Tr-313))/(RO_*600)*dt; Ts += (q[-1]-rad)/(FL_*600)*dt; Th += (rad-hullU*(Th-255))/(HU_*500)*dt; R.floor, R.hull, R.roof, R.hall = max(R.floor, Ts-273), max(R.hull, Th-273), max(R.roof, Tr-273), max(R.hall, Ur*(Tr-313))
    return R
@functools.lru_cache(None)
def touch(M=5000., back=0., days=10):
    """lead that floats lies on the lining: hours until the steel behind passes 100, 200, 350 degC, and its most; M kg/m2 of lead, back W/m2K to air behind the steel"""
    dx, k, c = .01, .3, .9e6; n = round(LIN/dx); T = np.full(n, 313.); Ts, H = 313., M*np.interp(T0, TT, HH); dt = .4*c*dx*dx/k; o = {}; m = 0.
    for i in range(int(days*86400/dt)):
        TL = float(np.interp(H/M, HH, TT)); q = np.empty(n+1); q[0] = (TL-T[0])*k/(dx/2); q[1:-1] = (T[:-1]-T[1:])*k/dx; q[-1] = (T[-1]-Ts)*k/(dx/2); T += (q[:-1]-q[1:])/(c*dx)*dt; Ts += (q[-1]-back*(Ts-313))/(FL_*500)*dt; H -= q[0]*dt; m = max(m, Ts-273); [o.setdefault(v, i*dt/3600) for v in (100, 200, 350) if Ts-273 > v]
    return o, m
@functools.lru_cache(None)
def cold(q_sun, Tc=293.):
    """normal service, hull bare inside: degC of floor steel and hull, W/m2 lost, degC of the walking surface; q_sun W/m2 that the white hull takes from the sun"""
    from scipy.optimize import fsolve; R = MG[0]/MG[1]+IB[0]/IB[1]+.01; f = lambda v: ((Tc-v[0])/(R+1/7)-(.74*SB*(v[0]**4-v[1]**4)+.5*(v[0]-v[1])), (Tc-v[0])/(R+1/7)+q_sun-.85*SB*v[1]**4); s, h = fsolve(f, (260, 220)); q = (Tc-s)/(R+1/7); return s-273, h-273, q, Tc-273-q/7
def shut():
    """degC of the cistern air and W/m2 lost if nothing heats it: heat comes only through roof and walls from the halls at 20 degC"""
    from scipy.optimize import brentq; U = 1/(LIN/.3+.25); T = brentq(lambda t: U*(293-t)*(A_+4800.)/A_-cold(90., t)[2], 200, 292.9); return T-273, cold(90., T)[2]
@functools.lru_cache(None)
def stay(th, Tb=313., days=25, steel=350.):
    """lead th m thick that stays against floor, wall or roof: 50 mm dense and 350 mm insulating brick, steel, radiation to Tb K behind it (0: nothing behind) -> degC of the steel at most, day of it, hours until 350 degC"""
    dx = .01; k = np.r_[[2.5]*5, [.3]*35]; c = np.r_[[3e6]*5, [.9e6]*35]*dx; T = np.full(40, 313.); Ts = 313.; M = th*9900; H = M*np.interp(T0, TT, HH); g = np.r_[1/(dx/2/k[0]+.002), 1/(dx/2/k[:-1]+dx/2/k[1:]), 1/(dx/2/k[-1]+.005)]; dt = .4*min(c)/max(g); m, d, h = 0., 0., None
    for i in range(int(days*86400/dt)):
        q = -g*np.diff(np.r_[np.interp(H/M, HH, TT), T, Ts]); H -= q[0]*dt; T += (q[:-1]-q[1:])/c*dt; Ts += (q[-1]-(SB*(Ts**4-Tb**4)/1.5 if Tb else 0.))/(steel*550)*dt
        if Ts > m: m, d = Ts, i*dt/86400
        if h is None and Ts > 623: h = i*dt/3600
    return m-273, d, h
COLS = (('CC4, 500 x 25', .5, 373.), ('CC5, 1500 x 70', 1.5, 3144.))      # columns of set S, struct_big.py: side m, kg/m
@functools.lru_cache(None)
def column(b, w, L=LIN):
    """column in lead as the floor pool, nothing cool behind: degC of its steel at most, day"""
    R = dump().rows; t_, TL = [r[0]*86400 for r in R], [r[1]+273 for r in R]; n = 40; dx = L/n; r = b/2*1.13; e = r+dx*np.arange(n+1)[::-1]; k = np.r_[[2.5]*5, [.3]*35]; a = 2*math.pi*(e[:-1]-dx/2)*dx*np.r_[[3e6]*5, [.9e6]*35]; G = 2*math.pi*e*np.r_[1/(dx/2/k[0]+.002), 1/(dx/2/k[:-1]+dx/2/k[1:]), 1/(dx/2/k[-1]+.005)]; dt = .3*min(a)/max(G); T = np.full(n, 313.); Ts = 313.; m = d = t = 0.
    while t < 25*86400:
        q = -G*np.diff(np.r_[np.interp(t, t_, TL), T, Ts]); T += (q[:-1]-q[1:])/a*dt; Ts += q[-1]/(w*600)*dt; t += dt
        if Ts > m: m, d = Ts, t/86400
    return m-273, d
def splash():
    """MPa on the brick under the 60 mm plate: plate on elastic ground, load of the jet in the middle"""
    D = 170e9*PL**3/12/.91; ks = 1.5e9/IB[0]; l = (D/ks)**.25; return JET/(8*l*l)/1e6, l
def checks():
    d, s = dump(), splash(); return [('Cistern floor after a dump: steel stays cool enough for set S', d.floor <= 110, f'{d.floor:.0f} degC, hull {d.hull:.0f}; as it was {dump((OLD,), .3).floor:.0f}'), ('Lead that stays on a wall: steel behind 0.4 m of lining under 160 degC with something at 40 degC behind it', stay(2.6)[0] < 160, f'{stay(2.6)[0]:.0f} degC with 2.6 m of lead, set S counts 140')]
def open_points():
    d, w, e = dump(), cold(0.), cold(90.); return [
        ('Roof of the cistern after a dump', f'Through {LIN:g} m of lining heat goes up into floor FL7, up to {d.hall*A_/1e6:.1f} MW on day 3 to 4. If the reactor hall takes it, the steel of FL7 gets {d.roof:.0f} degC; with less air more, without any {dump(Ur=0.).roof:.0f}. The hall coolers cannot take that: hall shut and left warm. Lining 0.4 m, FL7 holds at 140 degC (S-156)', 'Structure, Captain'),
        ('Lining all round the cistern, 0.4 m', f'Lead that stays against it: steel {stay(.27)[0]:.0f} to {stay(2.6)[0]:.0f} degC (0.27 to 2.6 m thick) if the steel sees something at 40 degC, no power needed. Not so where nothing cool stands behind: columns CC4 {column(*COLS[0][1:])[0]:.0f} degC and CC5 {column(*COLS[1][1:])[0]:.0f} in lead up to 3 m, and FL7 up to 200 under a lump of 2.6 m (S-156: it holds). The forward wall has the lower oxygen room behind it: 150 degC, its insulation has to stand that', 'Structure, plumbing'),
        ('Space under the cistern in normal service', f'Hull bare inside: in the shade floor steel {w[0]:.0f}, hull {w[1]:.0f} degC, on average {e[0]:.0f} and {e[1]:.0f}. All water in its air freezes on the hull. So: tight, dry nitrogen, sensor for the dew point, hull and frames of nickel steel X8Ni9, floor S690QL1 (S-133), and the floor shrinks by about 50 mm at the sides. Cistern floor {w[3]:.0f} to {e[3]:.0f} degC: sweats if the air is damp', 'Structure, 3D CAD set'),
        ('Heat lost through the cistern floor', f'{e[2]*A_/1e3:.0f} kW on average, {w[2]*A_/1e3:.0f} in the shade. That is heat the ship has too much of. Decided by the Captain: it cools the shield tank. Nitrogen of the space goes round through a heater in the lower engine plant, drawn next. It needs two valves that shut: without the reactor {e[2]*A_*365*86.4e3/1e3/167170e3/4.186/1e3*1e3:.0f} K a year would go out of the tank. If it is shut and nothing else heats, the cistern falls to {shut()[0]:.0f} degC over weeks: nothing in it freezes to harm, but nobody goes in, and the floor steel gets colder. So an electric heater or warm air is needed only before people go in', 'Captain'),
        ('Splash plates under the dump pipes', f'Same bricks below, 3 x 3 m. The jet of 0.5 MN presses with about {splash()[0]:.1f} MPa on the brick: there a stronger insulating brick, 5 MPa, 0.5 W/mK. Steel has no strength at 1,560 K: 100 mm of silicon carbide blocks on the plate of 60', '3D CAD set, structure')]
def sheet(no, pdf):
    from mech_draw import wrap_text; d, old = dump(), dump((OLD,), .3); s = Sheet(no, 'Cistern after a dump of lead', '1:10, none', 'Floor, roof, walls; the space under the floor on every day', where=[(-48., box(-60, -384, 60, -304))])
    s.t(24, 560, '1  Floor, cut, 1:10', 10, w='bold'); a = s.view(24, 446, 170, 106, -.2, -.55, 10, kind='section'); Z = [(.0, .27, '#b9bec6', 'lead, 0.27 m, 2.6 t/m2'), (-.01, 0., '#4c5560', '10 mm 316L, polished'), (-.11, -.01, '#e9d7b0', '100 mm magnesia brick'), (-.41, -.11, '#f3e6da', '300 mm insulating brick,\n0.3 W/mK, 0.35 MPa'), (-.45, -.41, '#8a8f94', 'steel floor, webs under it')]
    for z0, z1, c, n in Z: draw(a, box(-.1, z0, .75, z1), c, INK, .5, 3); leader(a, (.72, (z0+z1)/2), (.86, (z0+z1)/2+(.03 if z0 == -.01 else 0)), n, 2.1, INK, 'left')
    for x in (.12, .35, .58): line(a, [(x, -.11), (x, -.01)], GR, .4, 4)
    for x in (.0, .23, .46, .69): line(a, [(x, -.41), (x, -.11)], GR, .4, 4)
    for x in (.1, .4, .7): draw(a, box(x-.008, -.55, x+.008, -.45), '#8a8f94', INK, .4, 3)
    s.bar(24, 438, 10); s.t(210, 560, '2  Under a dump pipe, cut, 1:20', 10, w='bold'); b = s.view(210, 446, 190, 106, -1.9, -.6, 20, kind='section'); draw(b, box(-1.9, -.01, 1.9, 0), '#4c5560', INK, .3, 3); draw(b, box(-1.9, -.11, 1.9, -.01), '#e9d7b0', INK, .4, 2); draw(b, box(-1.9, -.41, 1.9, -.11), '#f3e6da', INK, .4, 2); draw(b, box(-1.5, -.41, 1.5, -.11), '#dcc3a8', INK, .6, 3); draw(b, box(-1.9, -.45, 1.9, -.41), '#8a8f94', INK, .5, 3); draw(b, box(-1.5, 0, 1.5, PL), '#7d8791', INK, .5, 4); [draw(b, box(-1.5+.3*i, PL, -1.2+.3*i, PL+.1), '#3b3f45', 'w', .4, 4) for i in range(10)]
    [draw(b, box(x-.02, .8, x+.02, 1.5), '#4c5560', INK, .3, 4) for x in (-.22, .22)]; draw(b, box(-.2, .16, .2, 1.5), '#f3c9a5', RED, .4, 3); label(b, 0, 1.0, '0.5 MN', 2.1, RED); leader(b, (1.2, .11), (1.0, .55), 'blocks of silicon\ncarbide, 100', 2.1); leader(b, (-1.2, .03), (-1.1, .5), 'steel plate 60,\n3 x 3 m', 2.1); label(b, 0, -.26, 'stronger insulating brick, 5 MPa, 0.5 W/mK', 2.1); s.bar(210, 438, 20)
    g = s.axes(438, 450, 230, 98) if hasattr(s, 'axes') else None; s.t(430, 560, '3  Heat after the dump, degC over days', 10, w='bold'); from mech_draw import Dia; D = Dia(s); X, Y = lambda t: 446+t*7.2, lambda T: 452+T*.1
    for T in (0, 200, 400, 600, 800): D.line([(446, Y(T)), (662, Y(T))], '#d5dade', .3); D.text(441, Y(T), str(T), 6.2, ha='right')
    for t in (0, 5, 10, 15, 20, 25, 30): D.line([(X(t), 452), (X(t), 450)], INK, .3); D.text(X(t), 446.5, str(t), 6.2)
    for R, j, c, ls, n, at in ((d, 1, RED, '-', 'lead', (2.6, 440)), (d, 2, OR, '-', 'steel of the floor', (9., 30)), (d, 4, BL, '-', 'steel of the roof', (17., 85)), (old, 2, OR, '--', 'floor steel with 200 mm magnesia alone', (9.6, 262))): D.line([(X(r[0]), Y(min(r[1+j-1], 900))) for r in R.rows], c, 1.2, ls); D.text(X(at[0]), Y(at[1]), n, 6.6, c, ha='left')
    f = lambda v: f'{v:,.0f}'; pick = lambda R, t: min(R.rows, key=lambda r: abs(r[0]-t)); y = s.table(24, 420, [('After a dump, degC', 92, 'l'), ('Day 1', 22, 'r'), ('3', 22, 'r'), ('10', 22, 'r'), ('30', 22, 'r'), ('Most', 22, 'r')], [(n, *(f(pick(R, t)[j]) for t in (1, 3, 10, 30)), m) for n, R, j, m in (('Lead', d, 1, '1,287'), ('Steel of the floor', d, 2, f(d.floor)), ('Hull under it, inside', d, 3, f(d.hull)), ('Steel of the roof, floor FL7', d, 4, f(d.roof)), ('Heat into the reactor hall, W/m2', d, 5, f(d.hall)), ('Floor steel if the blanket outside stays', dump(hullU=.5), 2, f(dump(hullU=.5).floor)), ('Before: 200 magnesia, insulated hull: floor steel', old, 2, f(old.floor)))], 7.4, head='4  After a dump: 25,000 t at 1,560 K')
    C = [('In the shade', cold(0.)), ('Mean of sun and shade', cold(90.)), ('Sun on the belly', cold(181.))]; y2 = s.table(24, y-16, [('Every day, cistern 20 degC', 92, 'l'), ('Walking floor', 28, 'r'), ('Floor steel', 28, 'r'), ('Hull', 26, 'r'), ('Lost kW', 28, 'r')], [(n, f(v[3]), f(v[0]), f(v[1]), f(v[2]*A_/1e3)) for n, v in C], 7.4, head='5  Space under the cistern in normal service, degC')
    y3 = s.table(24, y2-16, [('Steel behind 0.4 m of lining, no power, degC', 118, 'l'), ('Most', 28, 'r'), ('Day', 28, 'r'), ('Lead m', 28, 'r')], [(n, f(stay(t, b)[0]), f(stay(t, b)[1]), f'{t:g}') for n, t, b in (('Something at 40 degC behind it', .27, 313.), ('the same', 1., 313.), ('the same', 2.6, 313.), ('Something at 100 degC behind it', 2.6, 373.))]+[(f'Column {n}, nothing cool behind', f(column(w, k)[0]), f(column(w, k)[1]), 'pool') for n, w, k in COLS], 7.4, head='6  Lead that stays against wall, roof or column, no field plates')
    e, w = cold(90.), cold(0.); wrap_text(s, 250, 420, ['#Floor', 'Decided by the Captain. Walking level 200 mm higher than before. All feet of columns have the same bricks round them to 0.6 m. The 10 mm sheet buckles in a dump and is lost; brick and freezing hold the lead: it goes solid at 327 degC inside the insulating brick, so it cannot reach the steel.', '#No blanket outside', f'The hull under the cistern has no insulation inside and no blanket outside; the plate against debris stays. With the blanket the floor steel gets about {dump(hullU=.5).floor:.0f} degC, not {d.floor:.0f}. Second count, set S: 195 and 93.', '#Escape with full push', 'Brick of the floor carries 0.35 MPa.', '#Lining all round', 'Decided by the Captain: walls, columns and roof up to the top, 50 mm dense and 350 mm insulating brick. Never insulate the cold side of the steel, S-133: it has to give its heat away. Columns have nothing cool behind them: 50 mm of microporous board on their steel and cold nitrogen inside them, next issue.', '#Roof', f'Heat goes up too: {d.hall*A_/1e6:.1f} MW into the reactor hall on day 3 to 4, and FL7 gets {d.roof:.0f} degC. Without air over it {dump(Ur=0.).roof:.0f}. Set S has calculated FL7 with 140 degC.', '#What holds the lining', 'Insulating brick in courses of 230, hung on anchors of alumina, one for each 0.3 x 0.3 m, on hooks of heat resisting steel in the cool half. Weight 0.4 t/m2: 0.8 kN an anchor with 1.1 g and factor 2. Lead only presses it on. First 50 mm: magnesia or high alumina brick, because lead oxide eats silica.', '#Lead that floats', 'Drops and lumps freeze from outside. They stay where they touch and fall when gravity comes back: nobody and nothing under them. The four relief discs: three are enough for a full dump, but only just. In front of each a basket of silicon carbide, holes 100 mm, 0.5 m from the disc and three times its area, so lead freezes on the basket and gas goes round it. No fifth disc.'], 200, 8.4, low=150)
    wrap_text(s, 466, 420, ['#Space under the cistern on every day', f'The hull has no insulation inside there, so that heat gets out after a dump. The price: hull {w[1]:.0f} degC in the shade, {e[1]:.0f} on average; floor steel {w[0]:.0f} and {e[0]:.0f}. Water in the air freezes on the hull. So the space is tight and full of dry nitrogen, with a sensor for the dew point. It is a room without air to breathe: sign, lock, permit.', '#Cistern floor', f'{w[3]:.0f} to {e[3]:.0f} degC on top. It sweats when the air of the cistern has a dew point over {w[3]:.0f}: supply air at most 8 degC dew point.', '#Heat lost', f'{e[2]*A_/1e3:.0f} kW on average, {w[2]*A_/1e3:.0f} in the shade. The ship has heat to spare. The Captain wants it as cooling of the shield tank. Nitrogen of the space goes round through a heater in the lower engine plant: no water near hull or lead. Next issue. Shut and without other heat the cistern falls to ' f'{shut()[0]:.0f} degC over weeks.', '#Order after a dump', 'Oxygen lines LO-31 shut and emptied. No thrust for ten days: 0.5 m/s2 would push all lead to the aft wall. Reactor hall shut.'], 200, 8.4, low=150)
    s.key([('#e9d7b0', INK, None, 'Magnesia brick'), ('#f3e6da', INK, None, 'Insulating brick'), ('#b9bec6', INK, None, 'Lead'), ('#3b3f45', INK, None, 'Silicon carbide')], 566); s.notes(['#Status', 'Build-up decided by the Captain, 31 December. The rest is a proposal.', '#How', 'Layers one over the other, step by step in time. No heat made in the lead.', '#Assumed', 'Steel 350 kg/m2 in the floor, 900 in FL7. 4 W/mK for magnesia. Hall takes 5 W/m2K. White hull takes 181 W/m2 in the sun.', '#Accuracy', 'About 30 K for the steel, 50 for the old floor.', '#Not checked', 'Walls beside the cistern, corners, feet. Chemistry of brick and lead oxide: from memory, no maker asked. Dose in the lead.', '#See', 'M-260, M-266, S-133, S-156.'], 470); s.save(pdf)
JOBS = [('M-268', sheet, ('M-268',))]
if __name__ == '__main__':
    load(); [print(q) for q in checks()]; print(dump().roof, dump(Ur=0.).roof, splash(), cold(0.), cold(90.), touch(), touch(back=5.))
    if len(sys.argv) > 1:
        from matplotlib.backends.backend_pdf import PdfPages
        with PdfPages(sys.argv[1]) as p: sheet('M-268', p)
