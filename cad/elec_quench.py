"""E-199F, by the lead: heaters that make both coils of the jump drive warm at once if one place loses its cold. First count.   run: python elec_quench.py out.pdf"""
import math, functools, numpy as np
from scipy.special import ellipk, ellipe
MU, R1, R2, KN, E0, E28, I0 = 4e-7*math.pi, 27.5, 34., .654, .17e12, .28e12, 193e3          # radii of both windings, turns of the outer one to the inner one, J in a jump, J built for, A of a lead
M1, MT, DEN, FC, TH0, TB0 = 1661e3, 2700e3, 8500., .35, 40., 60.       # kg of the inner and of both windings, kg/m3, copper in the winding (assumed), K where a warm place starts, K to which the heaters bring all
VH, NG = 50e3, 4                                                    # V over the heaters; groups in series
TT = np.array([4, 10, 20, 30, 50, 75, 100, 150, 200, 300, 400, 600.]); CP = np.array([.1, .9, 7.5, 27, 99, 173, 254, 313, 356, 385, 397, 420.]); TR = np.array([4, 20, 50, 77, 100, 150, 200, 250, 300, 400, 600.]); RH = np.array([3.1, 3.3, 8, 23, 38, 72, 105, 140, 172, 240, 380])*1e-10      # copper, RRR 50
c_ = lambda t: float(np.interp(t, TT, CP)); r_ = lambda t: float(np.interp(t, TR, RH))
def heat(a, b): x = np.linspace(a, b, 400); y = np.interp(x, TT, CP); return float(((y[1:]+y[:-1])/2*np.diff(x)).sum())
def _m(a, b): k2 = 4*a*b/(a+b)**2; k = math.sqrt(k2); return MU*math.sqrt(a*b)*((2/k-k)*ellipk(k2)-2/k*ellipe(k2))
LE = MU*R1*(math.log(8*R1/1.2)-1.75)+KN**2*MU*R2*(math.log(8*R2/.8)-1.75)-2*KN*_m(R1, R2); NI = math.sqrt(2*E0/LE); J = NI/(M1/DEN/(2*math.pi*R1))
@functools.lru_cache(None)
def run(th, f=1., e0=E0, dt=.01):
    """one warm place from t 0, the part f of the windings normal from t th on; heat stays where it is made. Gives end of the windings, of the warm place, highest volts of resistance, curves"""
    E, h, b, t, v, C = e0, TH0, TB0, 0., 0., []
    while t < 300 and E > 1e-3*e0:
        q = lambda T: r_(T)*J*J*E/E0/FC/DEN; P = q(b)*MT*f if t >= th else 0.; C.append((t, h, b if t >= th else 20., math.sqrt(E/e0)))
        if t >= th: b += q(b)/c_(b)*dt
        h += q(h)/c_(h)*dt; v = max(v, P/(I0*math.sqrt(E/E0))); E -= P*dt; t += dt
    return b, h, v, C
EH = heat(20, TB0)*MT; PH = VH*I0; TT_ = EH/PH; DET, SWI, DIF = .30, .05, .50; T1 = DET+SWI+TT_/2+DIF; T2 = DET+SWI+TT_+DIF; MS = EH/heat(20, 400)
LIM = 353.; TMAX = next(x/10 for x in range(10, 200) if run(x/10)[1] > LIM)-.1
def sheet(no, pdf):
    from sheet import Sheet, draw, label, dim, INK
    from shapely.geometry import box, Point
    RED, BLUE, ORA, SOFT, GRN = '#b3261e', '#1f5f99', '#c7761a', '#5f6b73', '#2f7d4f'; y0, y1 = -230, -222
    s = Sheet(no, 'Jump drive: heaters that spread a quench', 'none, 24', 'Both coils, 24 segments each. Life safety. First count, for the maker', where=(0, Point(0, -226).buffer(36)))
    a = s.view(24, 330, 390, 226, 0, 0, 1000); s.t(26, 566, 'A  Circuit, one side drawn, no scale', 10, w='bold'); L = lambda p, c=INK, w=2., ls='-': a.plot(*zip(*p), color=c, lw=w, ls=ls, solid_joinstyle='miter', zorder=4)
    L([(20, 190), (70, 190)]); L([(20, 40), (70, 40)]); label(a, 22, 199, 'lead from the wheels +', 2.2, INK, 9); label(a, 22, 31, 'lead -', 2.2, INK, 9)
    L([(70, 40), (70, 190), (350, 190), (350, 160)]); L([(350, 60), (350, 40), (70, 40)]); draw(a, box(63, 100, 77, 130), 'w', GRN, 1.4, 6); label(a, 100, 115, 'bypass of the\nswitch room', 2.2, GRN, 9)
    for z, n in ((135, 'outer coil,\n24 segments'), (85, 'ring,\n24 segments')): draw(a, box(336, z-22, 364, z+22), '#e6ddea', INK, 1.2, 6); label(a, 376, z, n, 2.2, INK, 9)
    for zl, z, c, n, sw in ((190, 150, RED, 'A', ('S1', 'S2')), (40, 80, ORA, 'B', ('S3', 'S4'))):
        L([(130, zl), (130, z), (320, z), (320, zl)], c); [draw(a, box(140+i*46, z-6, 172+i*46, z+6), 'w', c, 1.4, 6) for i in range(4)]; [label(a, 156+i*46, z, f'{n}{i+1}', 2.3, c, 9, box_=False) for i in range(4)]
        [draw(a, box(x-9, zl-5, x+9, zl+5), 'w', BLUE, 1.6, 7) for x in (200, 250)]; [label(a, x, zl+(11 if zl > 100 else -11), m, 2.2, BLUE, 9) for x, m in zip((200, 250), sw)]; label(a, 228, z+(-14 if n == 'A' else 14), f'heater circuit {n}: four groups in series, {VH/NG/1e3:.1f} kV each, each in all 48 segments', 2.2, c, 9)
    label(a, 220, 115, 'S1 to S4 carry the current of the coils past the strips. When they open and the\nbypass is shut, it has to go through the strips: no other power is needed.', 2.4, BLUE, 9)
    b = s.view(428, 446, 104, 108, -1.25, -1.32, 24); s.t(430, 566, 'B  Winding of a segment, cut, 1:24', 10, w='bold'); draw(b, Point(0, 0).buffer(1.2), '#e6ddea', INK, .8, 3)
    for i in range(12): r0 = .15+.17*(i//2); t = [(r0+.012)*math.cos(x) for x in np.linspace(0, 2*math.pi, 60)], [(r0+.012)*math.sin(x) for x in np.linspace(0, 2*math.pi, 60)]; i % 2 or (b.plot(*t, color=RED if i % 4 else ORA, lw=1.4, zorder=6))
    label(b, 0, -1.27, 'strips A and B by turns between the layers', 2., INK, 9)
    k = s.f.add_axes([548/841, 452/594, 118/841, 98/594]); s.t(540, 566, 'C  Temperature after the start', 10, w='bold'); _, _, _, C = run(round(T2, 2)); t, h_, b_, i_ = zip(*C); k.plot(t, h_, color=RED, lw=1.6); k.plot(t, b_, color=BLUE, lw=1.6); k.axhline(LIM, color=SOFT, lw=1, ls='--'); k.set_xlim(0, 50); k.set_ylim(0, 400); k.tick_params(labelsize=6); k.set_xlabel('s', fontsize=7); k.set_ylabel('K', fontsize=7); [k.spines[q].set_visible(False) for q in ('top', 'right')]; k.text(49, LIM+8, 'limit of the resin, 80 °C', fontsize=6.5, ha='right', color=SOFT); k.text(26, h_[2600]-24, 'first warm place', fontsize=6.5, color=RED); k.text(4.5, 175, 'all the rest', fontsize=6.5, color=BLUE)
    f = lambda v, n=0: f'{v:,.{n}f}'; d = lambda t_, q=1., e=E0: run(round(t_, 2), q, e)
    s.table(24, 308, [('What', 112, 'l'), ('Number', 24, 'r'), ('Unit', 16, 'l'), ('How', 92, 'l')], [('Energy in a jump, in both coils', f(E0/1e12, 2), 'TJ', 'decided'), ('Ampere-turns of the ring', f(NI/1e6), 'MA', 'two round coils, one against the other'), ('Current over the whole winding', f(J/1e6), 'A/mm²', '1,661 t in the ring'), ('Winding of both coils', f(MT/1e3), 't', f'{FC:.0%} copper, assumed'), (f'Heat to bring all of it from 20 to {TB0:.0f} K', f(EH/1e9, 1), 'GJ', f'{EH/E0*100:.0f} % of the energy in the coils'), ('Volts over one circuit', f(VH/1e3), 'kV', 'both in series 100, for which the leads are made'), ('Power of the heaters', f(PH/1e9, 1), 'GW', f'{I0/1e3:.0f} kA of the coils'), ('Time with one circuit; with both, each has half to do', f'{TT_:.2f}; {TT_/2:.2f}', 's', ''), ('Strips, stainless steel, for each circuit', f(MS/1e3), 't', 'not over 400 K')], 7., head='1  Heaters')
    s.table(290, 308, [('Step', 60, 'l'), ('s', 14, 'r'), ('How', 84, 'l')], [('Found', f'{DET:.2f}', 'volts of neighbours compared, glass fibre as second way'), ('Bypass shuts, S1 to S4 open', f'{SWI:.2f}', 'by a charge, 193 kA pass into the strips'), ('Strips give their heat', f'{TT_:.2f}', 'one circuit alone'), ('Heat passes the insulation', f'{DIF:.2f}', '1 mm of resin, assumed'), ('All windings normal, one circuit', f'{T2:.1f}', ''), ('All windings normal, both', f'{T1:.1f}', ''), ('Longest that is allowed', f'{TMAX:.1f}', 'first warm place reaches 80 °C')], 7., head='2  Time')
    s.table(468, 308, [('Case', 92, 'l'), ('Winding, K', 26, 'r'), ('Warm place, K', 28, 'r'), ('kV inside', 22, 'r')], [(n, f(q[0]), f(q[1]), f(q[2]/1e3)) for n, q in ((f'Both circuits, {T1:.1f} s', d(T1)), (f'One circuit, {T2:.1f} s', d(T2)), ('3 s, the first demand', d(3.)), ('Only half of the winding gets warm', d(T2, .5)), ('0.28 TJ, one circuit: not allowed', d(T2, 1., E28)))], 7., head='3  What it leads to')
    s.notes(['#How it works', 'A coil that loses its cold in one place puts all its energy there, unless the whole winding turns warm with it. The coils do this with their own current: switches S1 to S4 carry it, and when they open it can only go on through steel strips between all layers of all 48 segments. No battery, no wheel is needed.', '#Two circuits', 'Each one alone warms every segment in time. The bypass must shut first: there is one in each switch room, one is enough.', '#If something fails', 'S1 to S4 are held shut from two sides. If both are lost they open. That ends the jump and costs the cold of both coils, but hurts nobody.', '#Lock', 'No jump unless both circuits are measured whole, all four switches answer and both holding currents flow (C).', '#Never', '0.28 TJ: the coils may not be filled over 0.17.', '#Not proven', f'No one has opened {I0/1e3:.0f} kA at {VH/1e3:.0f} kV by one charge: two in series share it, {VH/2e3:.0f} kV each. The maker has to test a segment. Copper share, insulation and the strips are assumed. Steel of the ship is not counted.', '#After it', 'All 436 kg of helium warm at once: up to 4.8 MPa in the coils, 90 % out to space after 5 s, M-241. The channels must hold 26 MPa, which they see if the vent stays shut. Then the drive is dead until it is filled again. Nobody is in these halls in a jump.', '#See', 'S-141, E-199E, M-241, C-724.'], 566, size=7.6, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages; from sheet import load
    print(NI/1e6, J/1e6, EH/1e9, PH/1e9, TT_, T1, T2, TMAX, MS/1e3); [print(x, [round(v) for v in run(x)[:3]]) for x in (1.5, 2., 3., 5.)]
    if len(sys.argv) > 1: load(); p = PdfPages(sys.argv[1]); sheet('E-199F', p); p.close()
