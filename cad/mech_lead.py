"""Sheet M-260: molten lead as coolant of the reactor, first count: flow, stock, pumps with the brake of the magnets, heating from cold, freezing, burst water tube, dump. Captain, 31 December.   run: python mech_lead.py"""
import math
P = 3276e6; TH, TC = 1560., 1200.; TM_ = (TH+TC)/2; TF = 600.6; HF = 23.0e3; NL = 4
cp = lambda T: 175.1-4.961e-2*T+1.985e-5*T**2-2.099e-9*T**3-1.524e6/T**2; rho = lambda T: 11441-1.2795*T; pv = lambda T: 5.76e9*math.exp(-22131/T); mu = lambda T: 4.55e-4*math.exp(1069/T); se = lambda T: 1/((66.6+.0479*T)*1e-8)
M = P/(cp(TM_)*(TH-TC)); Q = M/rho(TM_); STOCK = 25000e3
R = []                                      # (group, what, number, unit, how)
def put(g, a, v, u, h=''): R.append((g, a, v, u, h)); return v
put('Flow', 'Lead through the reactor', f'{M/1e3:,.1f}', 't/s', f'3,276 MW, {cp(TM_):.0f} J/kgK, 360 K'); put('Flow', 'the same in a minute', f'{M*.06:,.0f}', 't/min', ''); put('Flow', 'Volume', f'{Q:.2f}', 'm³/s', f'{rho(TM_):,.0f} kg/m³ at {TM_:.0f} K'); put('Flow', 'Vapour pressure, hot side', f'{pv(TH)/1e3:.1f}', 'kPa', 'boils at 2,020 K')
D = 1.2; v = Q/NL/(math.pi*D*D/4); LP = 140.; f = .013; dpp = f*LP/D*rho(TM_)*v*v/2+6*.5*rho(TM_)*v*v/2
put('Loops', 'Loops, one to each part of the exchanger halls', NL, '', 'fore and aft, port and starboard'); put('Loops', 'Speed in pipes of 1.2 m clear', f'{v:.2f}', 'm/s', 'lead wears the wall over 2 m/s')
VP = NL*LP*math.pi*D*D/4; ST = [('reactor', 7700e3/rho(TM_)), ('four loops with exchangers and pump columns (3D CAD set)', 14100e3/rho(TM_))]; VS = sum(q for _, q in ST); put('Stock', 'Count: '+', '.join(f'{n} {q:,.0f}' for n, q in ST), f'{VS*rho(TM_)/1e6:,.1f}', 'thousand t', 'm³ each; cistern, dump and heaters are made for 25'); put('Stock', 'In the cistern, at most', f'{STOCK/rho(TM_):,.0f}', 'm³', f'{STOCK/rho(TM_)/9500:.2f} m deep')
BF, a_, vc_, Lc = 5., .1, .5, 20.; s = se(TM_); Ha = BF*a_*math.sqrt(s/mu(TM_)); g_i = s*vc_*BF**2/Ha*Lc; Nst = s*BF**2*a_/rho(TM_)/vc_; g_b = 4*.25*Nst*rho(TM_)*vc_**2/2; cw = .05; g_c = s*vc_*BF**2*cw/(1+cw)*Lc
put('Brake of the magnets', 'Channels with a lining that insulates, 20 m', f'{g_i/1e3:.0f}', 'kPa', f'field 5 T, 0.5 m/s, 0.2 m wide: assumed; Hartmann number {Ha:,.0f}'); put('Brake of the magnets', 'four places where the lead enters, leaves or turns', f'{g_b/1e3:.0f}', 'kPa', '0.25 x interaction number, each'); put('Brake of the magnets', 'the same with bare metal walls', f'{g_c/1e6:.1f}', 'MPa', 'not possible: lining is a must')
DPX = 200e3; DPT = g_i+g_b+dpp+DPX; PP = DPT*Q/.70; put('Pumps', 'Pressure in all', f'{DPT/1e3:.0f}', 'kPa', f'pipes {dpp/1e3:.0f}, exchangers {DPX/1e3:.0f} (assumed)'); put('Pumps', 'Power, all four', f'{PP/1e6:.1f}', 'MW', '70 %; from the reactor turbines, never from the ship\'s sets'); put('Pumps', 'Power at a tenth of the flow, for the start', f'{(g_i+g_b)*.1*Q*.1/.7/1e3+(dpp+DPX)*.01*Q*.1/.7/1e3:.0f}', 'kW', 'from the ship\'s sets')
DPH = rho(TM_)*1700*v; TR = 10.; put('Pumps', 'If a pump stopped at once', f'{DPH/1e6:.0f}', 'MPa', 'blow of the moving lead: no quick valve in a loop'); put('Pumps', f'Flywheel, run down in {TR:.0f} s', f'{rho(TM_)*LP*v/TR/1e6:.2f}', 'MPa', 'accepted')
EH = STOCK*(130*(TF-300)+HF+147*(650-TF))*1.5; DAYS = 14; AL = (NL*LP*math.pi*1.4+4*300+1500); QL = AL*100*1.2; put('Start from cold', 'Heat to 650 K, structure half as much again', f'{EH/1e12:.1f}', 'TJ', ''); put('Start from cold', f'Heaters for {DAYS} days, with losses', f'{(EH/DAYS/86400+QL)/1e6:.1f}', 'MW', 'one ship\'s set alone for it, in port from the shore'); QHOLD = QL; put('Start from cold', 'To keep it liquid', f'{QL/1e6:.2f}', 'MW', f'{AL:,.0f} m² at 100 W/m²')
QD = lambda h: 3276*.066*(h*3600)**-.2; tk = 355.
def lead(q): tw = tk+(573-tk)*(q/56)**(2/3); return tw, tw+327*q/56
h = 1.
while lead(QD(h))[1] > 640: h *= 1.02
HF_ = h; put('After a stop', 'Heat left after 1 h, 1 day, 30 days, as if fission', ' / '.join(f'{QD(x):.0f}' for x in (1, 24, 720)), 'MW', '0.066 t^-0.2'); put('After a stop', 'Lead comes down to 640 K after about', f'{HF_:.0f}', 'h', f'cooling water then {lead(QD(HF_))[0]:.0f} K, heat {QD(HF_):.0f} MW; 900 K at 56 MW assumed')
GC = 68e3; dt = .025; ms = 2*GC*math.pi*dt*dt/4; vs = .55; DB = .6; put('Burst water tube', 'Steam from a bore of 25 mm, both ends', f'{ms:.0f}', 'kg/s', '15 MPa, 300 °C'); put('Burst water tube', 'Speed in a relief pipe of 0.6 m at 1 MPa', f'{ms*vs/(math.pi*DB*DB/4):.0f}', 'm/s', 'accepted'); put('Burst water tube', 'Pressure in the cistern after 4 t of steam', f'{4000/.018*8.314*600/115200/1e3:.0f}', 'kPa', 'small')
HD = 50.; vd = .41*math.sqrt(2*9.81*HD); Dd = .4; md = lambda n: n*math.pi*Dd**2/4*vd*rho(TM_); put('Dump', 'Bore of each of the four pipes', f'{Dd:.2f}', 'm', 'decided by the Captain; outside 2.6 m, valves for 6 MPa'); put('Dump', 'Four pipes open, three pipes open', f'{md(4)*.06:,.0f} / {md(3)*.06:,.0f}', 't/min', '50 m of lead over the valve, 5 MPa; losses by the 3D CAD set'); put('Dump', 'Time for 25,000 t with three', f'{STOCK/md(3)/60:.0f}', 'min', 'the last part slower')
vf = math.sqrt(vd**2+2*9.81*11); put('Dump', 'Push of one jet on the floor, at most', '0.5', 'MN', f'{md(1)*vf/1e6:.2f} at {vf:.0f} m/s; more if the pipe is short of losses'); put('Dump', 'Gas that has to flow into the reactor', f'{md(4)/9500:.0f}', 'm³/s', 'argon from the tanks with free surface'); put('Dump', 'Frozen without heaters after', '68', 'h', '3D CAD set; magnets let go after 48 h')
air = 115200*1.2; hq = 10*9500*2*900; dT = hq/air/718; PV = 150e3; need = air*dT/293/(.0404*PV/math.sqrt(400)); put('Dump', 'Air of the cistern warms by', f'{dT:.1f}', 'K/s', 'over 25,000 t of hot lead'); put('Dump', 'Left closed, its pressure would reach', f'{101*1000/293:.0f}', 'kPa', 'at 1,000 K: FL7 is made for 152 with factor'); put('Dump', 'Relief to space, open at 130 kPa', f'{need:.1f}', 'm²', 'three of four discs of 1.1 m = 2.9 m²')
def _P(i):
    """argon that pushes the lead when there is no gravity: bar absolute in all vessels when empty, 5,046 kg of bottles at 900 K; t a minute through three pipes against 1 bar in the cistern; minutes for half of the lead"""
    p = 5046*208.13*900/(STOCK/rho(TM_)); v = .41*math.sqrt(2*(p-1e5)/rho(TM_)); q = md(3)*v/vd*.06; return (p/1e5, q, STOCK/2e3/q)[i]
def sheet(no, pdf):
    from sheet import Sheet, draw, label, dim, INK
    from shapely.geometry import box, Point
    RED, BLUE, ORA, SOFT, GRN = '#b3261e', '#1f5f99', '#c7761a', '#5f6b73', '#2f7d4f'
    s = Sheet(no, 'Coolant of the reactor: molten lead', 'none, 40', '25,000 t, 1,200 K in, 1,560 K out; first count for a development item', where=(-32, box(-83, -384, 83, -304)))
    a = s.view(24, 330, 420, 226, 0, 0, 1000); s.t(26, 566, 'A  One of four loops, cooling and dump, no scale', 10, w='bold'); L = lambda p, c, w=2.2, ls='-': a.plot(*zip(*p), color=c, lw=w, ls=ls, solid_joinstyle='miter', zorder=4)
    draw(a, box(150, 70, 230, 180), '#e4e7ea', INK, 1., 3); label(a, 190, 125, 'reactor\n7,700 t of lead\nmagnets, 5 T assumed\nchannels lined\nwith SiC', 2.3, INK, 9, box_=False)
    draw(a, box(320, 95, 380, 165), '#f6e2cf', INK, 1., 3); label(a, 350, 130, 'heat exchanger\nlead to gas\n1,500 K out,\n1,157 K back', 2.2, INK, 9, box_=False)
    L([(230, 160), (320, 160)], RED); label(a, 275, 166, '1,560 K, bore 1.2 m, 1.5 m/s', 2.1, RED, 9); L([(320, 102), (290, 102)], BLUE); draw(a, Point(280, 102).buffer(10), 'w', BLUE, 1.4, 5); L([(270, 102), (230, 102)], BLUE); label(a, 280, 86, 'pump with flywheel,\n10 s to stop', 2.1, BLUE, 9); label(a, 306, 109, '1,200 K', 2.1, BLUE, 9)
    draw(a, box(262, 178, 298, 192), 'w', SOFT, .8, 5); L([(280, 178), (280, 160)], RED, 1.2); label(a, 280, 199, 'tank with free surface, argon over it', 2.1, SOFT, 9)
    draw(a, box(90, 100, 130, 160), '#dcebf5', INK, 1., 3); label(a, 110, 130, 'cooler\nRCL, lead\noutside,\nwater in\ndouble tubes', 2.1, INK, 9, box_=False); L([(150, 150), (130, 150)], RED, 1.4); L([(130, 110), (150, 110)], BLUE, 1.4); L([(104, 160), (104, 200)], ORA, 1.4); L([(116, 160), (116, 200)], BLUE, 1.4); label(a, 110, 206, 'water 15 MPa, to the shield tank (M-251)', 2.1, INK, 9)
    L([(90, 118), (60, 118), (60, 30)], GRN, 1.8); draw(a, box(56, 74, 64, 77), 'w', GRN, 1.2, 6); label(a, 36, 76, 'disc 0.6 m, at the\ntop, 1.0 MPa', 2.1, GRN, 9)
    for x in (165, 182, 199, 216):
        L([(x, 70), (x, 30)], INK, 2.4); [draw(a, box(x-3.6, z, x+3.6, z+4), 'w', RED, 1.1, 6) for z in (60, 50)]
    label(a, 262, 55, 'four dump pipes, two valves each,\nheld shut by current, open by weight', 2.1, RED, 9)
    draw(a, box(24, 6, 400, 30), '#f2f3f4', INK, 1., 2); draw(a, box(24, 6, 400, 11), '#c9ced2', 'none', .1, 3); label(a, 215, 20, 'cistern: 25,000 t = 2,580 m³, 0.27 m deep; floor 100 magnesia, 300 insulating brick, steel: M-268', 2.3, INK, 9, box_=False); L([(372, 30), (372, 60), (410, 60)], GRN, 1.8); draw(a, box(368, 42, 376, 45), 'w', GRN, 1.2, 6); label(a, 372, 68, 'four discs 1.1 m to space, 130 kPa', 2.1, GRN, 9)
    b = s.view(460, 430, 220, 126, -2.6, -1.55, 40); s.t(462, 566, 'B  Dump pipe, cut, 1:40', 10, w='bold')
    for r, c, n in ((1.3, '#e4e7ea', None), (1.27, '#f4ead9', None), (.62, '#f3c9a5', None), (.5, '#8a8f94', None), (.2, 'w', None)): draw(b, Point(-1, 0).buffer(r), c, INK, .6, 4+int(20*(1.4-r)))
    for t_, y in (('bore 0.40 m', 1.15), ('silicon carbide and graphite, 300 mm', .7), ('heaters, two circuits, always on, 120 mm', .25), ('insulation 650 mm', -.2), ('second wall, steel 30 mm, leak sensor in the gap', -.65), ('outside 2.60 m, as in the 3D model', -1.1)): b.text(.65, y, t_, fontsize=7, va='center', color=INK, zorder=30)
    g = ''; rows = []
    for q in R: rows.append((q[0] if q[0] != g else '', q[1], str(q[2]), q[3], q[4])); g = q[0]
    s.table(24, 312, [('Part', 36, 'l'), ('What', 98, 'l'), ('Number', 28, 'r'), ('Unit', 20, 'l'), ('How', 104, 'l')], rows, 6.6, head='First count')
    s.table(326, 312, [('No.', 9, 'r'), ('Before the reactor runs', 80, 'l'), ('Answer', 262, 'l')], [
        ('1', 'Lead freezes at 600.6 K round the water tubes', 'About 11 h after a stop a skin of solid lead grows on the tubes. Solid lead conducts well (30 W/mK), so cooling goes on while the skin is thin; M-251 has to prove it. To melt it: from the free'),
        ('', '', 'surface down only, never from inside. Under 640 K in the bulk: heaters on, or drain. The cooler has its own vessel, so nothing else freezes.'),
        ('2', 'A water tube bursts in the lead', 'Double tubes, gap with helium, alarm on pressure in the gap; the outer tube holds 15 MPa. If both fail: steam 67 kg/s, disc 0.6 m at 1.0 MPa to the cistern.'),
        ('', '', 'The disc sits at the top of the vessel, over the lead: lower down the lead alone presses with up to 4 MPa. Vessel and pumps are made for 5 MPa.'),
        ('3', 'Start from cold', '14 days with 2.8 MW, then 0.6 MW to stay liquid. No room for it in the balance with one set lost: from the shore, or with all four sets and crop lights off.'),
        ('4', 'Dump valves', 'Two in a row on each pipe, shut by current, open by weight. Heated always, 8 x 20 kW. Magnets on batteries for 48 h, then they let go, while the lead is still liquid (68 h).'),
        ('', '', 'The room between two valves is full of lead on purpose, through a hole of 5 mm: no hammer. Leak sensor at the foot of the second wall. By hand: pin at the valve. Melting link too.'),
        ('5', 'Three of four pipes are enough', f'{md(3)*.06:,.0f} t a minute with three, {STOCK/md(3)/60:.0f} minutes; with all four {STOCK/md(4)/60:.0f}. Splash plate of 60 mm with 100 mm of silicon carbide under each, 0.5 MN, M-268.'),
        ('', 'Field plates fail while it runs, at half time', f'No weight drives the lead any more. Argon pushes it on: 5.0 t of the bottles, warmed to 900 K, give {_P(0):.1f} bar in the empty vessels.'),
        ('', '', f'That is {_P(1):,.0f} t a minute through three pipes, {_P(2):.0f} minutes for the half that is left. But gas also breaks through beside the lead: a part stays, not counted.'),
        ('', '', 'What stays is cooled by RCL into the shield tank, with its pumps: without gravity nothing rises by itself. So the field plates need their own supply for 15 minutes.'),
        ('6', 'Weight and thrust', 'S-156: 82 % with 7,700 t of lead on top of the heaviest reactor. 24 MN along the ship from the drives. Pumps run down in 10 s: a quick stop would give 25 MPa.'),
        ('7', 'Brake of the magnets', 'About 0.5 MPa and 7 MW of pumps with a lining that insulates; 9 MPa without. Field and speed are assumed.'),
        ('8', 'Air of the cistern', 'Hot lead heats it by 1.7 K a second. Four discs of 1.1 m to space, 130 kPa. F: way to the hull, outside push in balance.'),
        ('9', 'Maker\'s item', 'Silicon carbide and carbon composite at 1,560 K in lead for years: no one has built this. Parts of steel stay outside, under 700 K.')], 6.9, head='Conditions of the Captain, 31 December')
    s.key([('line', RED, '-', 'Lead, hot', 2), ('line', BLUE, '-', 'Lead or water, cold', 2), ('line', GRN, '-', 'Relief', 2)], 566)
    s.notes(['#Why lead', 'Only lead fits the gas at 1,500 K, does not burn, can be caught in a cistern and shields as well. The dump gives 3,750 t a minute, the sign in the cistern says 4,000.', '#Poison', 'Dust and vapour of lead: closed loops, argon over every surface, extract with filter, cistern shut.', '#Rule for the loops', 'No quick valve in a lead loop. Nobody in the reactor hall unless all is at rest.', '#How far to trust it', 'Hand calculation. No design of the reactor exists.', '#See', 'M-251 cooling after a stop, S-156 floor, S-154 cistern.'], 505, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    for r in R: print(f'{r[0]:22s} {r[1]:75s} {r[2]!s:>16s} {r[3]:10s} {r[4]}')
    import sys
    if len(sys.argv) > 1:
        from sheet import load; from matplotlib.backends.backend_pdf import PdfPages
        load(); p = PdfPages(sys.argv[1]); sheet('M-260', p); p.close()
