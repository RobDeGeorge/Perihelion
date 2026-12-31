"""Step 29, sheet S-154: floors under the hydrogen and oxygen tanks and of the reactor hall. Field plates pull up what the feet press down, as in struct_jfloor.py.   run: python struct_floor.py"""
import math, numpy as np, struct_big as B, struct_gen as G, struct_calc as Q
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
N0 = len(CHECKS); NU = .3; H = B._H
def plate(LA, LB, loads, uni, nx=61, ny=61, n_=60):
    """hinged plate on four sides (Navier): moments and shear per metre, MN; loads (MN, x, y, side of the square)"""
    X, Y = np.linspace(0, LA, nx), np.linspace(0, LB, ny); m = np.arange(1, n_); a, b = m*math.pi/LA, m*math.pi/LB; C = np.zeros((n_-1, n_-1)); o = m % 2 == 1; C += 16*uni/(math.pi**2*np.outer(m, m))*np.outer(o, o)
    for F, x, y, l in loads: C += 16*F/l/l/(math.pi**2*np.outer(m, m))*np.outer(np.sin(a*x)*np.sin(a*l/2), np.sin(b*y)*np.sin(b*l/2))
    A2, B2 = np.meshgrid(a*a, b*b, indexing='ij'); k = C/(A2+B2); w = k/(A2+B2); sx, sy, cx, cy = np.sin(np.outer(X, a)), np.sin(np.outer(Y, b)), np.cos(np.outer(X, a)), np.cos(np.outer(Y, b)); f = lambda c, p, q: p@c@q.T
    return f(w*(A2+NU*B2), sx, sy), f(w*(B2+NU*A2), sx, sy), np.hypot(f(k*a[:, None], cx, sy), f(k*b[None, :], sx, cy))
def run(name, LA, LB, feet, d, t, tw, sp, l=2.):
    """feet (MN, x, y) with 1.35; worst of: air on both sides, air above only, air below only (hall empty)"""
    up = -sum(F for F, *_ in feet)/LA/LB; r = [plate(LA, LB, [(F, x, y, l) for F, x, y in feet], up+q) for q in (0., PD, -PD)]; s = max(float(np.sqrt((a := x/d/t*1e3)**2-a*(b := y/d/t*1e3)+b*b).max()) for x, y, _ in r); v = max(float(q.max()) for *_, q in r)*sp/(d*tw)*1e3
    lam = sp*1e3/t; cr = 4*math.pi**2*E/12/.91/(500./t)**2/1.1
    check(f'{name}, plates {t:.0f}', f'{d:.1f} m apart, feet, air above or below', s, min(FH, cr), 'MPa'); vc = 5.34*math.pi**2*E/12/.91*(tw/1000.)**2/1.1
    check(f'{name}, webs {tw:.0f}', f'shear, every {sp:.1f} m, stiffener every 1.0 m', v, min(FH/math.sqrt(3), vc), 'MPa'); return dict(LA=LA, LB=LB, d=d, t=t, tw=tw, sp=sp, up=-up*1e3, sig=s, W=(2*t*7.85/1e3+tw*7.85/1e3*d*2/sp)*LA*LB*1.15)
P = H.PROP; O = H.OXY; yp0, yp1 = P['outer'][1][1], P['outer'][-1][1]; x0 = P['x0']
LEGS = [(q['N']/1.25/1e3, q['x']+(q['r']-.2)*math.cos(2*math.pi*(n+.5)/q['legs']), q['y']+(q['r']-.2)*math.sin(2*math.pi*(n+.5)/q['legs'])) for q in B.PT for n in range(q['legs'])]
head('29  Floors under the tanks and of the reactor hall (S-154)')
say('The field plates in a floor pull the weight on it down and are pulled up by the same force. So a floor does not need columns for the weight. It has to lead the few hard points under the feet out to all of its plates. On top it must hold cabin air, 152 kPa with the factor, from above or from below, if one side is empty.')
DF, TF, TWF, SPF = 2.4, 25., 20., 2.
FP_ = run('Floor FL4 under the hydrogen', 80.5-x0, yp1-yp0, [(F, x-x0, y-yp0) for F, x, y in LEGS], DF, TF, TWF, SPF)
nD = [14.5*i for i in range(-2, 3)]; CR_ = 1.35*B.md*9.81*B.MD_/2/1e3; YO = B.RACKY; ox = [(CR_/2, 39+x+s*2.2, y-O['y0']) for x in nD for y in YO for s in (1, -1)]+[(B.NR/1.25/1e3, 39+x, y-O['y0']) for x in B.RACKX for y in YO]
FO1 = run('Floor FL5 under the oxygen drums', 78., 22., ox, 2.4, 25., 20., 2.)
RBL = 8.62; bl = [(B.Nb/1.25/1e3, 39+c+RBL*math.cos(2*math.pi*(i+.5)/10), 11.4-.0+RBL*math.sin(2*math.pi*(i+.5)/10)) for c in (-26., 0., 26.) for i in range(10)]
FO2 = run('Floor FL6 under the oxygen balls', 78., 22., bl, 1.8, 25., 16., 2.)
for n, F, t in (('Leg of a hydrogen tank on two webs', 5.23, TWF), ('Post of the drum rack on two webs', B.NR/1e3, 20.), ('Leg of an oxygen ball on two webs', B.Nb/1e3, 16.)): Lw = 2*(.6 if n[0] == 'L' else .8)+4*.05*2; check(n, 'pressed under the foot, both ways, with 25 % for uneven', F/(Lw*t)*1e3, FH, 'MPa')
def trim():
    """hole of 1.9 x 1.9 m in the reactor hall floor: one beam FB1 is cut, trimmers hand it to its neighbours"""
    w = (1.35*31+7.5)*G.SPB; L = 10.; P_ = w*L/2*1.0; M = w*L*L/8+P_/2*3.; return M*1e6/G.I(800, 0, 14, 300, 42).Z, P_
s_, P_ = trim(); check('Beam FB1 beside a shaft hole', 'takes half of the beam that is cut, flanges with a strip 300 x 12', s_, Q.FD, 'MPa')
JET = 1.35*.6*1.9**2; check('Anchor of a cooling shaft', f'{JET:.1f} MN from 6 bar, 16 bolts M30 8.8', JET*1e3/16, 323., 'kN')
say(f'FL4 under the hydrogen: two plates {TF:.0f} mm, {DF} m apart, webs {TWF:.0f} mm every {SPF:.0f} m both ways. The 36 legs of three tanks press with {sum(F for F, *_ in LEGS):.0f} MN, that is {FP_["up"]:.0f} kPa over the hall. The hull under it is at -47.9 below tank 1 and at -41.4 below tank 3. Ahead of y -222 it rises to -37.3; there no tank stands and the floor is 1.0 m deep.')
say(f'FL5 under the oxygen drums carries most: {sum(F for F, *_ in ox):.0f} MN, {FO1["up"]:.0f} kPa. FL6 at +8 under the three balls: {sum(F for F, *_ in bl):.0f} MN, {FO2["up"]:.0f} kPa, {FO2["d"]:.1f} m deep. The room below ends at -4, so there is height. Over both lies the cold floor of S-133: the steel stays warm even if a tank runs out.')
say(f'Reactor hall: beams FB1 every {G.SPB} m along the ship and girders FG1 across it, from column to column, as under the generator cells (S-144), now over the whole hall. Two holes of 1.9 x 1.9 m let the shafts of the reactor cooling through to the cistern; the beam on each side of a hole gets a strip 300 x 12 on both flanges. If a pipe of 15 MPa bursts in a shaft, 6 bar push on its ends: {JET:.1f} MN, held by bolts into the trimmers.')
# small items: jet of a cooling shaft on the cistern floor, posts of the oil pipes, steps of the bulkhead PB1
JD = 1.9+2*11*.1; QJ = 1.35*1800/JD**2*2; SJ, TJ, DJ = 1., 25., .8; MJ = QJ*SJ*5.**2/8; ZJ = (DJ*1e3*50*TJ+20*(DJ*1e3)**2/6)
check('Floor of the cistern under a shaft', f'jet of 1.8 MN taken twice, {QJ:.0f} kPa, webs 800', MJ*1e6/ZJ, FH, 'MPa'); check('Plate there, 25', 'between webs', QJ/1e3*(SJ*1e3)**2/12/(TJ**2/6), FH, 'MPa')
WO = .20*9.81*7.7*1.35; HO = .3*WO; ZO = (200**4-180**4)/1200; MO = max(HO*11.5, 40.*1.); check('Post OP2 of the oil pipes', 'box 200 x 10, warm pipes or a push of 40 kN', MO*1e6/ZO+WO*1e3/7600, Q.FD, 'MPa'); ZT = (300*300*10/6+150*15*300); check('Trimmer under OP2', 'I 300, 2.5 m, between two beams FB1', (MO/2+WO*2.5/4)*1e6/ZT, Q.FD, 'MPa')
LSTEP = PD*1e3*(.8+.8); ZS = (300**4-268**4)/1800; check('Corner post of PB1', 'box 300 x 16, deck to deck', LSTEP*4**2/8*1e6/ZS, FH, 'MPa')
say(f'Small items. Under each cooling shaft the cistern floor gets a plate of 25 mm with webs 800 x 20 every {SJ:.0f} m, 5 x 5 m: the jet of a burst pipe is taken twice for its sudden start. The same stands under the four dump pipes of the lead, (0, -339), (0, -349), (5, -344) and (-5, -344), with a splash plate of 60 mm on top: jet 0.5 MN each. The twelve posts OP2 of the oil pipes (x 10.2, 17.9 and 25.6 on both sides, y -309.7 and -378.3) stand between two beams FB1: a trimmer I 300 under each, foot plate 450 x 450 x 25.')
say('Bulkhead PB1 on deck 23 may step beside the doors: 2.3 m at x 67.42, y 321.65, and 0.3 m at x 58.62, y 346.27, both sides. Four corners each side get a post, box 300 x 16, welded to floor and ceiling; the return wall is PB1 too, and floor and ceiling between the two lines must hold pressure like the rest.')
WTF = 2*FP_['W']*.82+FO1['W']+FO2['W']; WH_ = (G.FB.kg*68*80/G.SPB+G.FG.kg*68*8)/1e3
say(f'Steel: {round(2*FP_["W"]*.82, -2):,.0f} t for both hydrogen floors, {round(FO1["W"], -1):,.0f} t and {round(FO2["W"], -1):,.0f} t for the oxygen floors, {round(WH_, -1):,.0f} t of beams in the reactor hall. It was not in any count before.')
say('Assumed: edges as hinges, hydrogen floor as a full rectangle (on the safe side), feet of the drums as four points each, legs of the balls as in the 3D model, 8.62 m from the middle. The reactor hall is taken with 25 kPa here; the reactor itself stands on floor FL7, S-156. Not checked: pipe holes near a leg, a tank that slips off its feet.')
MYQ = CHECKS[N0:]; bad = [c for c in MYQ if c[2] > c[3]]
if __name__ == '__main__':
    print('\n'.join(LINES[next(i for i, l in enumerate(LINES) if l.startswith('#29')):])); [print(f'{a:40s} {b:58s} {d:8.0f} {c:8.0f} {u:4s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYQ]
