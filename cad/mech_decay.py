"""Heat of the reactor after it stops, taken by loops without pumps into the shield tank: sheet M-249. Designed as if the reactor were a fission one, the worst case; the ship's papers name no type. First order.   run: python mech_decay.py [out.pdf]"""
import math, functools, numpy as np; from sheet import *; from types import SimpleNamespace as N; from scipy.optimize import brentq
from shapely.geometry import box, Point; from shapely import affinity
P0 = 3276.                                # MW, charging the wheels for a jump: the most the reactor ever gives, taken as if it had run so for ever
TANK = N(t=167170., T0=18., Tmax=30., z=(36., 56.)); Q1 = 50.          # t of water, normal and highest allowed degC before a start of the reactor; MW that one group must take alone
RHO = ((50, 994.), (100, 965.), (150, 925.), (200, 875.), (250, 811.), (300, 726.)); H_ = ((50, 222.), (100, 430.), (150, 641.), (200, 859.), (250, 1087.), (300, 1338.))          # water at 15 MPa, kg/m3 and kJ/kg, steam tables
rho = lambda T: float(np.interp(T, *zip(*RHO))); h = lambda T: float(np.interp(T, *zip(*H_))); G9 = 9.81
LOOPS, DI, ZH, ZC, L_, ZETA, TH = 4, .1937-2*.0142, 2., 41., 130., 22., 300.     # loops of a group; inside m of DN200, 15 MPa; middle of the cooler in the reactor and of the exchanger in the tank; m of pipe in a loop; bends, valves and exchangers in velocity heads; hottest water in the loop degC
U, TUBE = 1.0, N(d=.025, l=3.0)            # kW/m2K, water in tubes to boiling or stirred water outside; m
def heat(t): return P0*.066*t**-.2         # MW, t s after the stop, long run before
def joule(t): return P0*.066/.8*t**.8/1e3  # GJ since the stop
def loop(A, Tw, Th=TH):
    """a group with A m2 in water of Tw: (MW, coldest water degC, kg/s of the group, m/s hot, driving pressure kPa)"""
    ap = math.pi/4*DI**2*LOOPS
    def m_(Tc): dp = (rho(Tc)-rho(Th))*G9*(ZC-ZH); rm = (rho(Tc)+rho(Th))/2; f = .017*L_/DI+ZETA; return ap*math.sqrt(2*rm*dp/f), dp
    def bal(Tc): m, _ = m_(Tc); return m*(h(Th)-h(Tc))-U*A*((Th-Tw)-(Tc-Tw))/math.log((Th-Tw)/(Tc-Tw))
    Tc = brentq(bal, Tw+.5, Th-1.); m, dp = m_(Tc); return m*(h(Th)-h(Tc))/1e3, Tc, m, m/rho(Th)/ap, dp/1e3
@functools.lru_cache(None)
def size():
    o = N(); D30 = 30*86400.; o.warm = TANK.Tmax+joule(D30)*1e3/(TANK.t*4.18); o.A = math.ceil(brentq(lambda A: loop(A, o.warm)[0]-Q1*1.1, 20, 4000)/10)*10; o.n = math.ceil(o.A/(math.pi*TUBE.d*TUBE.l)); o.hot, o.cold = loop(o.A, o.warm), loop(o.A, TANK.T0)
    o.t1 = (P0*.066/Q1)**5; o.t2 = (P0*.066/2/Q1)**5; o.rest = joule(o.t1)-Q1*o.t1/1e3; o.mass = 1000.; o.dT = o.rest*1e6/(o.mass*1e3*.5)
    o.dV = TANK.t*(rho_w(o.warm)**-1-rho_w(TANK.Tmax)**-1)*1e3; o.rise = o.dV/(114*78.)
    # without gravity: pumps on a battery, in the loop and in the water of the tank
    m = o.hot[2]; o.p1 = m/800*30e3/.55/1e3; o.mt = Q1*1e3/4.18/25; o.p2 = o.mt/990*20e3/.6/1e3; o.kw = o.p1+o.p2; o.kwh = o.kw*sum(max(.25, min(1., heat(s)/Q1)) for s in range(1800, 72*3600, 3600))/.8
    o.steam = heat(D30)*1e3/2400.*86.4; o.fc = N(kw=8673., h=72.); o.fc.h2 = o.fc.kw/.5/120e3*3600*o.fc.h/1e3; o.fc.o2 = o.fc.h2*7.94; return o
rho_w = lambda T: float(np.interp(T, (20, 30, 40, 60, 80, 90), (998.2, 995.7, 992.2, 983.2, 971.8, 965.3)))
RC_ = (0., -344.); PLACE = {'North': (12.5, -334.6), 'South': (-12.5, -361.)}; NAME = {'North': 'RCL-N, bow side', 'South': 'RCL-S, stern side'}
def checks():
    o = size(); return [('One group alone, tank after 30 days', o.hot[0], Q1, 'MW', 1), ('Coolest place in the loop, water at 18 degC, must not freeze or boil', o.cold[1], 100., 'degC', 1), ('Tank after 30 days, start at 30 degC', o.warm, 90., 'degC', -1), ('Water that the tank needs room for', o.dV, 0., 'm3', 0)]
def sheet(no, pdf):
    from mech_draw import wrap_text; o = size(); RED, BL, TEAL, OR, SO_ = '#b3261e', '#1f5f99', '#2b8a78', '#c7761a', '#6b7680'
    s = Sheet(no, 'Reactor: cooling after it stops', '1:300, 1:300', 'Loops without pumps from the reactor into the shield tank. Designed as if fission', where=(0, box(-20, -365, 20, -325)))
    # A section along the ship, both groups turned into the plane
    a = s.view(24, 190, 250, 360, -377., -38., 300 if False else 300); s.t(26, 558, 'A  Section along the ship, bow to the right, 1:300. Both groups turned into the plane', 9.5, w='bold')
    draw(a, box(-377, 36, -311, 56), '#d3ece7', TEAL, .5, 1); label(a, -318, 53, 'shield tank\n167,170 t', 2.4, TEAL, 9); line(a, [(-377, 36), (-311, 36)], INK, 1.2, 4); line(a, [(-377, -32), (-311, -32)], INK, 1., 4); draw(a, Point(-345, 36).buffer(8).intersection(box(-360, 36, -330, 50)), 'w', SO_, .5, 3); label(a, -345, 39.5, 'glass dome', 2., SO_, 9)
    y0 = RC_[1]; draw(a, box(y0-13.6, -31.4, y0+13.6, -29), '#dfe4e8', INK, .4, 2); draw(a, box(y0-13.2, 28.6, y0+13.2, 36), '#dfe4e8', INK, .4, 2); draw(a, box(y0-10.3, -29, y0+10.3, 28.6), '#eef1f4', INK, .4, 2); draw(a, box(y0-5.2, -23.4, y0+5.2, 25), '#f6d9d5', RED, .5, 3); label(a, y0, 0, 'core\nby its maker', 2.4, RED, 9)
    for k in (1, -1):
        X = lambda u: y0+k*u; draw(a, box(*sorted((X(5.6), X(6.5)))[:1], -20, sorted((X(5.6), X(6.5)))[1], 22), '#f3c99a', OR, .4, 4)
        line(a, [(X(6.5), 21), (X(12.), 21), (X(12.), 40.6), (X(12.6), 40.6)], RED, 1.6, 6); line(a, [(X(15.4), 40.6), (X(15.8), 40.6), (X(15.8), 34.6), (X(12.8), 34.6), (X(12.8), -18.5), (X(6.5), -18.5)], BL, 1.6, 6)
        draw(a, box(*(lambda p, q: (p, 39.3, q, 41.9))(*sorted((X(12.6), X(15.4))))), 'w', INK, .6, 7); label(a, X(14), 44, f"{'RCX-N' if k > 0 else 'RCX-S'}", 2.3, INK, 9); line(a, [(X(11.3), -21), (X(11.3), 36)], SO_, .5, 5, '--'); line(a, [(X(13.6), -21), (X(13.6), 36)], SO_, .5, 5, '--')
    dim(a, (-374.5, 2.), (-374.5, 41.), 0, 8); label(a, y0+17.5, -8, 'closed steel\nshaft', 2.1, SO_, 9); label(a, y0-17.5, -8, 'closed steel\nshaft', 2.1, SO_, 9); label(a, -317, -29.5, 'floor -32', 2., SO_, 9)
    # B plan at the tank floor
    b = s.view(300, 402, 190, 148, -28.5, -366.5, 300 if False else 300); s.t(300, 558, 'B  Plan on the tank floor, z 41, bow up, 1:300', 9.5, w='bold'); draw(b, box(-28.5, -366.5, 28.5, -322.2), '#d3ece7', 'none', 0, 1)
    draw(b, Point(0, -345).buffer(8), 'w', SO_, .5, 3); label(b, 0, -345, 'dome', 2.2, SO_, 9); draw(b, box(15.3, -366.5, 17.7, -322.2), 'w', SO_, .5, 3); label(b, 21.5, -350, 'dry tunnel', 2., SO_, 9)
    for y in (-363, -357, -354, -336, -333, -327): line(b, [(-28.5, y), (28.5, y)], '#8aa0b0', .5, 2, '-.')
    draw(b, Point(0, -344).buffer(13.2), 'none', INK, .4, 4); label(b, -20, -344, 'reactor below', 2., INK, 9)
    for n, (x, y) in PLACE.items(): draw(b, box(x-1.5, y-1.2, x+1.5, y+1.2), 'w', RED, .8, 6); label(b, x-7 if x > 0 else x+8.5, y+(1 if x > 0 else -1.2), 'RCX-'+n[0], 2.4, RED, 9)
    label(b, 23, -334, 'trusses\nof S-132', 2., '#5b7285', 9)
    # C heat against time
    ax = s.f.add_axes([318/841, 226/594, 165/841, 138/594]); t = np.geomspace(60, 90*86400, 300); s.t(300, 378, 'C  Heat after the stop, and the tank', 9.5, w='bold'); ax.loglog(t/3600, heat(t), color=RED, lw=1.6); ax.axhline(Q1, color=BL, lw=1., ls='--'); ax.set_ylim(5, 200); ax.set_xlim(1/60, 2160); ax.set_xticks([1/60, 1, 24, 168, 720, 2160]); ax.set_xticklabels(['1 min', '1 h', '1 day', '1 week', '30 days', '90'], fontsize=6.5); ax.set_yticks([5, 10, 20, 50, 100, 200]); ax.set_yticklabels(['5', '10', '20', '50', '100', '200'], fontsize=6.5); ax.minorticks_off(); ax.grid(color='#dde3e8', lw=.4); ax.set_ylabel('MW', fontsize=7)
    ax.text(.02, 130, 'heat of the reactor', color=RED, fontsize=6.5); ax.text(30, 55, 'one group takes', color=BL, fontsize=6.5); ax2 = ax.twinx(); ax2.plot(t/3600, TANK.Tmax+joule(t)*1e3/(TANK.t*4.18), color=TEAL, lw=1.4); ax2.set_ylim(20, 200); ax2.set_yticks([20, 40, 60, 80, 100]); ax2.tick_params(labelsize=6.5); ax2.text(40, 62, 'tank, degC', color=TEAL, fontsize=6.5, ha='right')
    f = lambda v, n=0: f'{v:,.{n}f}'
    y = s.table(508, 552, [('After the stop', 34, 'l'), ('Heat MW', 26, 'r'), ('Sum GJ', 26, 'r'), ('Tank degC', 28, 'r')], [(n, f(heat(q)), f(joule(q)), f(TANK.Tmax+joule(q)*1e3/(TANK.t*4.18), 1)) for n, q in (('1 minute', 60), ('25 minutes', 1500), ('1 hour', 3600), ('1 day', 86400), ('3 days', 259200), ('10 days', 864000), ('30 days', 2592000))], 7, head='Heat that must go')
    y = s.table(508, y-12, [('One group of two, four loops', 84, 'l'), ('Tank 18', 30, 'r'), (f'Tank {o.warm:.0f}', 30, 'r')], [('Takes, MW', f(o.cold[0]), f(o.hot[0])), ('Water back to the reactor, degC', f(o.cold[1]), f(o.hot[1])), ('Flow by weight alone, kg/s', f(o.cold[2]), f(o.hot[2])), ('Speed in the hot pipe, m/s', f(o.cold[3], 1), f(o.hot[3], 1)), ('Push from the weight, kPa', f(o.cold[4]), f(o.hot[4]))], 7, head='Loops without pumps, hottest water 300 degC')
    y = s.table(508, y-12, [('Part', 58, 'l'), ('Size', 96, 'l')], [('Pipes, 2 x 4 loops', 'DN200, 193.7 x 14.2 steel, 15 MPa, all welded'), ('RCX-N, RCX-S', f'{o.n:,} tubes 25 mm, 3.0 m long, {o.A:,} m² each'), ('Cooler in the reactor', 'by its maker, 50 MW for each group'), ('RCP-N, RCP-S', f'battery pumps, {o.kw:.0f} kW for each group'), ('Battery, one for each group', f'{math.ceil(o.kwh/50)*50:,} kWh, 72 h')], 7, head='Parts')
    wrap_text(s, 300, 196, ['#How it starts', 'The loops are full and open all the time. No valve, no signal and no person is needed. While the reactor runs, the cooler in it stands behind its heat shield and loses some heat; how much is for its maker. At full load the tubes in the tank give 150 kW/m² and may boil the water beside them; the cold tank turns that steam back to water.', '#The first 25 minutes', f'Until {o.t1/60:.0f} minutes after the stop the reactor makes more than one group takes. {o.rest:.0f} GJ stay in it: 1,000 t of steel would warm by {o.dT:.0f} K. With both groups this ends after {o.t2:.0f} s. The mass of the reactor is not known.', '#Without gravity', f'Hot water does not rise then. A pump in each loop and one in the water of the tank, {o.p1:.0f} and {o.p2:.0f} kW, run from a battery beside the group. The field plates under reactor and tank also hang on the life safety supply. Either one is enough.', '#Fuel cells', f'{o.fc.h:.0f} h at {o.fc.kw/1e3:.1f} MW use {o.fc.h2:.0f} t of hydrogen and {o.fc.o2:.0f} t of oxygen. Proposed: {math.ceil(o.fc.h2*1.2/5)*5} t and {math.ceil(o.fc.o2*1.2/10)*10} t stay in marked tanks for nothing else.'], 190)
    wrap_text(s, 508, y-14, ['#What the warm tank does', f'The water grows by {f(o.dV)} m³, {o.rise*1e3:.0f} mm of level: it must run off through the overflow SW-15, not into the cistern. Water is {100*(1-rho_w(o.warm)/rho_w(TANK.Tmax)):.0f} % thinner, so it shields a little less. Tunnel and dome are shut to people over 40 degC. The steel of the tank grows by {114*1.2e-5*(o.warm-TANK.Tmax)*1e3:.0f} mm over its width; set S has to check that.', '#Highest temperature before a start', f'{TANK.Tmax:.0f} degC. Over it the reactor may not start and no wheel may be charged.', '#After 30 days', f'The heat is still {heat(2592000):.0f} MW. The generator radiator has no reserve for it. Boiling tank water off into space takes {o.steam:.0f} t a day, {100*o.steam/TANK.t:.2f} % of the tank. That works for months.'], 190)
    s.key([('line', RED, '-', 'Hot water up', 1.4), ('line', BL, '-', 'Cool water down', 1.4), ('line', SO_, '--', 'Closed shaft, a fire zone of its own', .8), ('line', '#8aa0b0', '-.', 'Truss of the tank', .8)], 566)
    s.notes(['#Status', 'Concept, first order. A condition before the reactor runs.', '#Assumed', f'{P0:,.0f} MW as if it had run so for ever; heat 0.066 t^-0.2 of it (Way and Wigner). Tube wall {U:.0f} kW/m²K.', '#No mixing', 'Loop water touches neither the inside of the reactor nor the tank: a wall on each side.', '#Two groups', 'On opposite sides, each in its own shaft. No sodium pipe comes nearer than 18 m to a shaft.', '#Not checked', 'Beams under the roof, crane and the walkway round the core. Cooler in the reactor. Pressure relief of the loops.', '#See', 'M-227 and M-243 use the same tank. S-132 the tank.'], 500); s.save(pdf)
JOBS = [('M-249', sheet)]
if __name__ == '__main__':
    import sys; o = size(); print(vars(o)); print(checks())
    if len(sys.argv) > 1: from matplotlib.backends.backend_pdf import PdfPages; load(); p = PdfPages(sys.argv[1]); sheet('M-249', p); p.close()
