"""Ends of the spine, twist, docking (step 25, sheet S-150). The tube of the spine sits in a collar at each end, joined by webs and two ring plates.   run: python struct_ends.py"""
import math, numpy as np, struct_ship as W
from struct_big import head, say, check, CHECKS, LINES
N0 = len(CHECKS); FV = W.FH/math.sqrt(3); R = W.SR; TSR = 1+W.ls1(55.)[0]/(800*55.)
END = dict(aft=dict(y0=-190., y1=-170., rc=(33.8, 26.6), n=16, tw=50., td=60., tc=35., tt=55.), fore=dict(y0=152., y1=128., rc=(40., 25.4), n=8, tw=30., td=30., tc=25., tt=38.))       # housing side and spine side of the joint, radius (half width) of the collar there, webs, plates mm: web, ring, collar, tube
def bend(y): return max(abs(W.cut(i, 'one', y)[1])*W.DAF for i in (0, 1))
RES = {}
head('25  Ends of the spine, twist, docking (S-150)')
say('The spine is 50 m across. At the reactor housing it meets the jump drive hall, which is hollow and 76 m wide, so the walls of the spine cannot simply go on. Between y -190 and -170 the ship has nothing but the main corridor and its pipes. There the tube sits in a wider collar, the outer skin of the ship model: a cone of eight sides, 26.6 m from the axis at y -170 and 33.8 at y -190 (measured). The same at the tower: 25.4 m at y 128, 40 at y 152. Nothing changes outside.')
for n, e in END.items():
    L = abs(e['y0']-e['y1']); M = max(bend(e['y0']), bend(e['y1'])); rm = sum(e['rc'])/2; sg = max(W.DAF*abs(W.cut(i, 'one', y)[1])/W.ZSP(y)/1e6+W.DAF*W.cut(i, 'one', y)[0]/W.ASP(y)/1e6 for i in (0, 1) for y in (e['y0'], e['y1']))
    P = sg*e['tt']/1e3*TSR*W.PER/e['n']; tau = P/(L*e['tw']/1e3)                       # MN one web moves from the tube to the collar, MPa
    F = M*(rm-R)/R/L/1e6; q = F/(math.pi*R); td = q/(e['td']/1e3); sc = M/1e6/(math.pi*e['rc'][0]**2*e['tc']/1e3); scr = 5.34*math.pi**2*W.E/12/(1-W.NU**2)*(e['tw']/(1.6e3))**2
    RES[n] = dict(L=L, M=M/1e9, sg=sg, P=P, tau=tau, F=F, q=q, td=td, sc=sc, scr=scr); nm = {'aft': 'Aft end', 'fore': 'Fore end'}[n]
    check(f'{nm}: web of the joint', 'shear, one drive fails', tau, min(FV, scr/1.1), 'MPa'); check(f'{nm}: ring plate at the tube', 'shear, one drive fails', td, FV, 'MPa'); check(f'{nm}: collar', 'bending, one drive fails', sc, W.ls1(e['tc'])[1], 'MPa')
a, f = RES['aft'], RES['fore']
say(f'Aft end: {a["M"]:.0f} GNm. Sixteen webs of 50 mm, every 10 m round the tube, each move {a["P"]:.0f} MN from the tube to the collar over 20 m. At the narrow end a web is 1.6 m deep, at the wide end 8.8 m. The collar is wider, so the force sits farther out; two ring plates of 60 mm between tube and collar, at y -190 and -170, hold the balance with {a["F"]:,.0f} MN across the ship. The collar has 35 mm and stiffeners LS1. Fore end: {f["M"]:.0f} GNm, eight webs of 30 mm, rings of 30 mm.')
DF, TF_, WF = 3.5, 60., 50.; _r = END['aft']['rc'][0]; N_F = a['M']*1e3/(math.pi*_r**2); E_F = 40.4-_r; M_F = N_F*E_F; T2_ = 25.; V_F = N_F*3./(DF*WF/1e3)
check('Front wall FW1 of the jump drive hall', f'{N_F:.1f} MN/m from the collar, {E_F:.1f} m out to walls, floor and roof', M_F/(DF*TF_/1e3), FV*math.sqrt(3), 'MPa'); check('Front wall FW1, webs', 'every 3.0 m, shear', V_F, FV, 'MPa'); check('Front wall FW1', 'air on one side, 36 m from the corridor to the walls', .152*36**2/8/(DF*T2_/1e3), FV*math.sqrt(3)*.8, 'MPa')
say(f'At y -190 the collar ends 33.8 m from the axis, but the side walls, floor and roof of the jump drive hall lie 38 to 44 m out. So the front wall of the hall is a stiff ring, FW1: two plates of {TF_:.0f} mm, {DF} m apart, y -190 to -193.5, from the collar out to walls, floor and roof, and 25 mm inside the collar right to the box of the main corridor, so that it also closes the hall to the spine, with webs of {WF:.0f} every 3.0 m; the sixteen webs WJ1 run on through it. It takes the pull of the collar, {N_F:.1f} MN a metre, {E_F:.1f} m outward, and holds the air of the hall. The ways out of the main corridor at y -195 stay free; pipes pass between its webs with sleeves. About 4,600 t.')
say('Clear of the wall, checked: ring and coils (32 m away), flywheels (in the nacelles), cold boxes (y -259), doors at y -195 (0.7 m), rails JR1 (end at y -198). Has to give way: seven coolant tanks at y -193.6 (to -195.4), the fore end of the walkway (it stays 7.0 m wide), the crane beams (end at y -193.7), four risers at (±33.5, -192.2), fire main, hydrants, cameras and speakers on the old wall. No walk gets longer. The field of both coils there is 0.01 to 0.09 T: it pulls the wall aft with 1 MN at most, and the arms of the coils hold 11.')
HB = max(bend(y) for y in (-190., -226., -262., -302.)); SH0 = HB/1e6/(math.pi*43**2*.035); check('Hull round the jump drive hall', 'plate 35 with LS1, y -302 to -190', SH0, W.ls1(35.)[1], 'MPa')
say(f'Behind the joint the hull round the jump drive hall takes over, eight sides 86 m across. It needs 35 mm and stiffeners LS1 from y -190 to the wall at y -302, in place of 25 mm: with 25 mm between ring frames 1.60 m apart {SH0*35/25:.0f} MPa would meet {W.SCR0:.0f}.')
# hull aft of the wall at y -302: live and dead nacelle hand their push over at the pylons; outline measured in the ship model at y -320, -350, -412: 620 m round, section modulus 25,700 m3 for 1 m of plate
ZH, PH = 25700., 620.; XH_ = W.XR
def aft_hull(i, y):
    """largest bending and push in the hull between the pylons, factor for the sudden stop included: from the bow to y, less what the fore pylons bring in; the nacelles as rigid weights, shared between the pylons as in struct_ship"""
    n, m, v = W.cut(i, 'one', y); f = W.C2['fore'][0]; a_ = W.C2['aft'][0]; tot = abs(f['V'])*XH_+abs(f['M'])+abs(a_['V'])*XH_+abs(a_['M']); return abs(m)*W.DAF*(1-(abs(f['V'])*XH_+abs(f['M']))/tot), n*W.DAF
MB = max(aft_hull(i, -302.)[0] for i in (0, 1)); NB = max(aft_hull(i, -350.)[1] for i in (0, 1)); SB_ = (MB/(ZH*.025)+NB/(PH*.025))/1e6; S_F = max(abs(W.cut(i, 'one', -302.)[1]) for i in (0, 1))*W.DAF/(24900*.025)/1e6
L25 = W.ls1(25.); check('Hull from y -412 to -302', 'plate 25 with LS1, one drive fails', SB_, L25[1], 'MPa')
say(f'Aft of y -302 the hull is 198 m wide and 620 m round. There the fore pylons take a part of the bending away, {MB/1e9:.0f} GNm stay between the pylons and {SB_:.0f} MPa in 25 mm of plate. That is little, but plate without stiffeners gives way at {W.SCR0:.0f}. So stiffeners LS1 run on to y -412, the end of the aft pylon; the plate stays 25 mm. Behind it only the rear engines push (S-153); LS1 run on for them to y -468, about 1,700 t more.')
AO = .5*abs(sum(p[0]*q[1]-q[0]*p[1] for p, q in zip(W.OCT, W.OCT[1:]+W.OCT[:1]))); T_ = 2e9; tt = T_/(2*AO*.035)/1e6; check('Spine', 'twist of 2 GNm, assumed', tt, FV, 'MPa')
say(f'Twist: no drive twists the ship, both push in one plane. What can twist it are the rear engines, swung against each other, and thrusters. Taken: 2 GNm, about 50 MN on a lever of 40 m. The tube sees {tt:.0f} MPa. The hatches do not change that, their frames give back the cut plate.')
def push(i, y0, F=1e6):
    """F N across the ship at y0: largest bending in the spine over what a section takes at 80 % of its limit"""
    M, cg, J, al = W.rigid(i); m, Y = W.W[i], W.Y; a0 = F/M; aa = F*(y0-cg)/J; o = 0
    for y in np.arange(-185., 131., 5.): k = Y >= y; b = (F*(y0-y) if y0 > y else 0.)-(m[k]*(a0+aa*(Y[k]-cg))*(Y[k]-y)).sum(); o = max(o, abs(b)*W.DAF/W.ZSP(y)/1e6/(.8*W.ls1(W.tsp(y))[1]))
    return o
DOCK = {n: 1/max(push(i, y) for i in (0, 1)) for n, y in (('hangar, y 217', 217.), ('bow, y 480', 480.), ('stern, y -480', -480.))}; FD = min(DOCK.values()); V_ = .1; ST = .5; MD = FD*1e6*.5*ST*2/V_**2/1e3
say(f'Docking: a push across the ship may reach '+', '.join(f'{v:.0f} MN at the {n}' for n, v in DOCK.items())+f', factor 2.0 for the sudden start included. A visitor with {V_} m/s that is stopped over {ST} m by dampers could weigh {round(MD, -5):,.0f} t. So the ship as a whole is not the limit: the ring of the dock and the deck behind it are.')
MSA = 7.85*PH*110*L25[0]/1e6/.8; MSE = 7.85*sum(e['n']*RES[n]['L']*(sum(e['rc'])/2-R)*e['tw']/1e3*1.25+2*math.pi*((sum(e['rc'])/2)**2-R*R)*e['td']/1e3*1.2 for n, e in END.items())+7.85*2*math.pi*43*132*(.010+W.ls1(35.)[0]/1e6/.8); say(f'The joints and the hull ahead of y -302 add about {round(MSE, -2):,.0f} t, the stiffeners aft of it about {round(MSA, -2):,.0f} t.')
# ends of the tie TB1: welds and fatigue
FT = W.FF_/1e6; TB = W.TBT/1e3; ln = 2*W.TBH; nrm = max(abs(c['fore'][0]['M']) for c in (W.C1,))/(W.YW['W4']-W.YW['W3'])/1e6/W.GF/(ln*TB)
check('Tie TB1: butt welds at both ends', 'full depth, one drive fails', W.sg, W.FH, 'MPa'); NST = 2e4; SFT = 71*(2e6/NST)**(1/3)/1.35; NMX = 2e6*(71/1.35/nrm)**3; check('Tie TB1: welds', f'{NST:,.0f} starts of the drives, fatigue', nrm, SFT, 'MPa')
say(f'Tie TB1 between the hydrogen tanks: plates welded through at both ends to a ring frame in the hull and to the double wall, tested with ultrasound. A normal burn gives {nrm:.0f} MPa in the plates; a welded cross joint of class 71 stands that {round(NMX, -4):,.0f} times. Taken as life of the ship: {NST:,.0f} starts, about two a day for 27 years.')
say('Not covered: the main corridor and its pipes through the joint are free, but the way for people into the ring space is not drawn; the joint of the webs with the corners of the octagon; the hydrogen and oxygen lines run outside the collar and need no sleeves in it. All weights are estimates.')
MYE = CHECKS[N0:]; bad = [c for c in MYE if c[2] > c[3]]
if __name__ == '__main__':
    i = next(i for i, l in enumerate(LINES) if l.startswith('#25')); print('\n'.join(LINES[i:])); [print(f'{a:36s} {b:46s} {d:8.0f} {c:8.0f} {u:5s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYE]; print(RES, DOCK, MSE, MSA)
