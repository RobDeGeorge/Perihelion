"""Locker rooms: 33 rooms in the tower, each the home of one crew. Eleven crews (reactor, cargo, garden, ball team, galley, spacewalkers, night watch, pilots, medics, band, fire brigade), three rooms each, with their own coats, hats, boots and corner piece.
build_shells.py makes the walls and calls fit(room). Lockers, coat rails and benches are modelled a few times and stand many times (crops.UNITS): the file stays small."""
from snug import *
import snug, wash, crops, gym
from hall_kit import lathe
from wash import PINE, CHROME, WHITE_, duck_
PAL = (dict(w=(.68, .70, .66), a=(.10, .26, .34), b=(.70, .34, .08), k=(.17, .19, .20)), dict(w=(.72, .66, .54), a=(.46, .13, .07), b=(.12, .28, .30), k=(.20, .17, .15)), dict(w=(.60, .66, .70), a=(.07, .14, .30), b=(.72, .52, .08), k=(.15, .17, .21)))
PLACE = {}; BLACK = INKW
def rot(s, x, y, z, a=0., k=1.): s.mat(s.M @ M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z') @ M.Scale(k, 4))
# ================================================================== CLOTHES
def coat(s, x, y, top, L, c, c2, k=0, hood=False):
    """a coat on a hanger, shoulders along x"""
    n = 10; R = []
    for z, w, d in ((0, .07, .05), (-.035, .15, .065), (-.09, .20, .085), (-.42, .175, .085), (-L, .215+.02*(k % 2), .10)):
        R.append([V((x+w*math.cos(2*math.pi*i/n), y+d*math.sin(2*math.pi*i/n)*(1+.18*(i % 2)*(z < -.3)), top+z)) for i in range(n)])
    for a, b in zip(R, R[1:]):
        for i in range(n): j = (i+1) % n; s.face([b[i], b[j], a[j], a[i]], CLOTH, c)
    s.face(R[-1][::-1], CLOTH, shade(c, .4)); s.face(R[0], CLOTH, shade(c, .8))
    for e in (-1, 1): cyl(s, (x+e*.17, y, top-.075), (x+e*(.225+.02*(k % 3)), y+.02, top-.60), .055, .048, 8, CLOTH, shade(c, .92)); cyl(s, (x+e*.219, y+.018, top-.53), (x+e*.223, y+.019, top-.56), .054, None, 8, CLOTH, c2)
    bx(s, x-.012, x+.012, y+.084, y+.103, top-L+.02, top-.10, c2, CLOTH); cyl(s, (x, y, top), (x, y, top+.07), .006, None, 5, PAINT, CHROME)
    if hood: blob(s, (x, y-.02, top-.01), (.12, .09, .10), CLOTH, shade(c, 1.15), .8, 10)
def boots(s, x, y, c, h=.30, sole=BLACK):
    for e in (-1, 1): bx(s, x+e*.065-.05, x+e*.065+.05, y-.12, y+.17, 0, .035, sole, CLOTH); blob(s, (x+e*.065, y+.07, .07), (.05, .10, .055), CLOTH, c, .7, 8); cyl(s, (x+e*.065, y-.05, .03), (x+e*.065, y-.05, h), .052, .06, 9, CLOTH, c); cyl(s, (x+e*.065, y-.05, h), (x+e*.065, y-.05, h+.004), .045, None, 9, PAINT, BLACK)
def hardhat(s, x, y, z, c): blob(s, (x, y, z), (.125, .145, .13), PAINT, c, .8, 12); cyl(s, (x, y+.03, z-.005), (x, y+.03, z+.012), .165, .15, 14, PAINT, c); bx(s, x-.018, x+.018, y-.12, y+.12, z+.10, z+.137, shade(c, 1.2), PAINT, .01)
def straw(s, x, y, z, c): cyl(s, (x, y, z), (x, y, z+.012), .215, .205, 18, CLOTH, c); cyl(s, (x, y, z+.012), (x, y, z+.11), .10, .085, 14, CLOTH, c); cyl(s, (x, y, z+.012), (x, y, z+.035), .102, None, 14, CLOTH, REDD)
def cap(s, x, y, z, c): blob(s, (x, y, z), (.10, .115, .10), CLOTH, c, .8, 10); bx(s, x-.075, x+.075, y+.09, y+.19, z+.005, z+.018, shade(c, .8), CLOTH, .004)
def toque(s, x, y, z, c): cyl(s, (x, y, z), (x, y, z+.08), .09, .09, 14, CLOTH, c); blob(s, (x, y, z+.13), (.13, .13, .08), CLOTH, c, .9, 12)
def globe(s, x, y, z, c): blob(s, (x, y, z+.16), (.165, .165, .165), PAINT, c, 1, 16); blob(s, (x, y+.045, z+.17), (.135, .135, .115), FOIL, (.75, .50, .14), 1, 14); cyl(s, (x, y, z), (x, y, z+.05), .15, .14, 16, MECH, CHROME)
def firehat(s, x, y, z, c): hardhat(s, x, y, z, c); cyl(s, (x, y-.05, z), (x, y-.05, z+.012), .19, .18, 14, PAINT, c); quad_(s, x-.04, x+.04, z+.03, z+.11, y+.152, BRASSW)
def ball(s, x, y, z, c, r=.115): blob(s, (x, y, z), (r, r, r), PAINT, c, 1, 14); [cyl(s, V((x, y, z))+d*(r-.004), V((x, y, z))+d*(r+.002), r*.32, None, 5, PAINT, BLACK) for d in (V((0, .8, .6)), V((.8, .5, -.2)), V((-.8, .5, -.2)), V((0, 0, 1)), V((.3, -.9, .2)))]
# ================================================================== UNITS, modelled a few times
def block(s, c, g, v):
    """three lockers, 1.14 m wide. v = colours, what is odd about it"""
    j, kind = v; p = PAL[j]; w = .38; W = 1.14; col = p['a']; bx(s, -W/2, W/2, .03, .46, 0, .10, p['k']); X_ = [(-W/2, W/2)] if kind != 2 else [(-W/2, -w/2), (w/2, W/2)]; [bx(s, a, b, 0, .47, .10, 1.92, shade(col, .8)) for a, b in X_]; s.face([(-W/2, .50, 1.92), (W/2, .50, 1.92), (W/2, 0, 2.06), (-W/2, 0, 2.06)][::-1], PAINT, col); [s.face([(e*W/2, 0, 1.92), (e*W/2, .5, 1.92), (e*W/2, 0, 2.06)][::e], PAINT, shade(col, .8)) for e in (-1, 1)]; hit(c, -W/2, W/2, 0, .5, 2.0)
    for i in range(3):
        x = -W/2+(i+.5)*w; ajar = kind == 2 and i == 1; q = shade(col, (1.35, 1.2, 1.28)[i])
        if ajar:
            bx(s, x-.19, x+.19, 0, .03, .10, 1.92, shade(col, .55)); bx(s, x-.19, x+.19, .03, .47, .10, .13, shade(col, .5)); bx(s, x-.19, x+.19, .03, .47, 1.89, 1.92, shade(col, .8)); coat(s, x, .30, 1.62, .75, p['b'], PAPERW, 1); bx(s, x-.17, x+.17, .12, .47, 1.68, 1.70, shade(col, .6)); [bx(s, x-.10+.09*k, x-.03+.09*k, .22, .44, 1.70, 1.74+.05*k, SPINES[k*2]) for k in range(3)]; boots(s, x, .32, DARKW); rot(s, x-.175, .474, 0, .0); s.mat(M.Translation((x-.175, .47, 0)) @ M.Rotation(1.95, 4, 'Z'))
            bx(s, 0, .35, -.012, .012, .13, 1.89, q); quad_(s, .06, .29, .95, 1.30, .0135, (.72, .46, .24)); quad_(s, .09, .26, 1.0, 1.12, .015, (.20, .34, .22)); bx(s, .05, .30, .012, .05, .60, .78, shade(col, .6)); s.mat(M()); continue
        bx(s, x-.178, x+.178, .47, .488, .13, 1.89, q, PAINT, .004)
        for z in (.30, .35, .40, 1.58, 1.63, 1.68): bx(s, x-.09, x+.09, .486, .4905, z, z+.016, BLACK)
        bx(s, x-.055, x+.055, .487, .492, 1.44, 1.51, PAPERW); bx(s, x+.115, x+.145, .488, .515, .98, 1.14, CHROME, MECH, .005); cyl(s, (x+.13, .489, .93), (x+.13, .505, .93), .014, None, 8, PAINT, BRASSW)
        if (kind, i) in ((0, 0), (1, 2)): cyl(s, (x-.05, .488, 1.24), (x-.05, .491, 1.24), .055, None, 14, PAINT, p['b']); quad_(s, x-.02, x+.10, 1.12, 1.18, .4915, (.80, .62, .10))
        if (kind, i) == (1, 0): cloth(s, lambda a, b: V((x-.02+.11*(a-.5), .495+.02*math.sin(3*b), .14+.02-.16*b+.02*math.sin(a*6))), 3, 3, shade(p['b'], 1.3))
        if (kind, i) == (0, 2): [bx(s, x-.06+.004*k, x+.05, .488, .490+.001*k, .78+.05*k, .80+.05*k, (.80, .72, .16)) for k in range(3)]
def rail(s, c, g, v):
    """bench 1.7 m wide with a shelf, a rail of coats, hats on top and boots below"""
    k, j = v; n, L, c1, c2, hat, hc, bc = WEAR[k]; W = 1.7; p = PAL[j]; bx(s, -W/2, W/2, 0, .03, 1.60, 2.04, shade(p['a'], .9)); bx(s, -W/2, W/2, .02, .36, 1.98, 2.01, PINE); cyl(s, (-W/2+.02, .19, 1.80), (W/2-.02, .19, 1.80), .014, None, 8, PAINT, CHROME)
    for e in (-1, 1): bx(s, e*(W/2-.02)-.02, e*(W/2-.02)+.02, 0, .44, 0, 2.0, shade(p['a'], .7))
    bx(s, -W/2, W/2, .04, .46, .41, .45, PINE, PAINT, .008); hit(c, -W/2, W/2, 0, .46, .45); hit(c, -W/2, W/2, 0, .30, 2.0); X = [-W/2+.24+(W-.48)*i/(n-1) for i in range(n)]
    for i, x in enumerate(X):
        if (i+j) % 4 != 3: coat(s, x, .19, 1.73, L, shade(c1, g.uniform(.85, 1.15)), c2, i, hat is globe)
        if (i+j) % 4 != 1: hat(s, x, .19, 2.01, hc)
        if i % 4 != 2 or j == 1: boots(s, x, .26, bc)
    x = X[2]; bx(s, x-.14, x+.14, .12, .40, .45, .50, p['b'], CLOTH, .015); bx(s, x-.13, x+.13, .13, .39, .50, .54, PAPERW, CLOTH, .015)
def island(s, c, g, v):
    """free bench 1.5 m long with what was left on it"""
    p = PAL[v[0]]; bx(s, -.75, .75, -.20, .20, .41, .45, PINE, PAINT, .01); [bx(s, e*.58-.03, e*.58+.03, -.17, .17, 0, .41, p['k']) for e in (-1, 1)]; bx(s, -.58, .58, -.02, .02, .12, .16, p['k']); hit(c, -.75, .75, -.2, .2, .45)
    if v[1] == 0: cyl(s, (-.50, 0, .59), (-.02, 0, .59), .14, None, 14, CLOTH, p['b']); [cyl(s, (x, 0, .59), (x+.03, 0, .59), .143, None, 14, CLOTH, BLACK) for x in (-.42, -.13)]; bx(s, .28, .56, -.15, .13, .45, .50, WHITE_, CLOTH, .015)
    elif v[1] == 1: gym.towel(s, .35, 0, .45, .34, p['b']); boots(s, -.35, -.32, (.60, .58, .52), .14, REDD); duck_(s, -.4, 0, .45, .7, 1.)
    else: [cabin.mug(s, x, y, .45, q) for x, y, q in ((-.5, .05, REDD), (-.32, -.08, (.75, .62, .20)))]; bx(s, .05, .42, -.14, .12, .45, .455, PAPERW); [cyl(s, (.12+.09*i, .02*(-1)**i, .455), (.12+.09*i, .02*(-1)**i, .461), .018, None, 10, PAINT, (REDD, NAVYW)[i % 2]) for i in range(4)]
WEAR = {'reactor': (5, .95, (.62, .56, .10), (.75, .75, .70), hardhat, (.76, .78, .76), (.68, .56, .08)), 'cargo': (5, .72, (.72, .28, .04), (.80, .80, .72), hardhat, (.82, .52, .04), (.24, .13, .06)), 'garden': (5, .78, (.20, .32, .14), (.46, .30, .12), straw, (.72, .58, .28), (.10, .28, .13)),
        'ball': (5, .62, (.58, .06, .06), (.80, .78, .70), ball, (.78, .77, .72), (.70, .70, .66)), 'galley': (5, .88, (.78, .77, .72), (.50, .07, .05), toque, (.82, .81, .77), (.62, .62, .60)), 'space': (4, 1.02, (.74, .74, .70), (.70, .30, .05), globe, (.80, .80, .77), (.60, .60, .58)),
        'night': (5, .92, (.07, .09, .15), (.70, .56, .14), cap, (.06, .08, .14), (.05, .05, .06)), 'pilot': (5, .60, (.24, .12, .05), (.58, .46, .28), globe, (.66, .14, .08), (.13, .07, .04)), 'medic': (5, .92, (.80, .82, .80), (.10, .42, .40), cap, (.16, .48, .46), (.74, .76, .74)),
        'band': (5, .80, (.46, .05, .08), (.76, .56, .14), cap, (.44, .05, .08), (.06, .06, .07)), 'fire': (5, .90, (.16, .14, .11), (.78, .72, .10), firehat, (.62, .06, .03), (.06, .06, .06))}
# ================================================================== ONE CORNER PIECE FOR EVERY CREW, about 1.5 m of wall
def pc_reactor(s, c, p, g):
    bx(s, -.7, .7, 0, .03, 1.0, 1.95, p['a']); T(s, 'BADGES', .10, 0, 1.85, PAPERW, .032); T(s, 'GREEN: FINE.  AMBER: SHOWER.  RED: WAVE GOODBYE', .036, 0, 1.06, PAPERW, .032)
    for i in range(8):
        for j in range(3): x, z = -.58+.166*i, 1.62-.21*j; q = g.random(); bx(s, x-.05, x+.05, .03, .045, z-.07, z+.07, PAPERW); bx(s, x-.035, x+.035, .045, .048, z-.03, z+.03, (.10, .46, .12) if q < .75 else (.80, .46, .03) if q < .94 else REDD)
    lathe(s, (-.35, .30, 0), [(.20, 0), (.20, .62), (.21, .64), (.17, .66)], 18, PAINT, (.72, .58, .05)); cyl(s, (-.35, .30, .655), (-.35, .30, .66), .17, None, 18, PAINT, BLACK); T(s, 'SOCKS', .09, -.35, .36, BLACK, .505); T(s, 'HOT ONES', .05, -.35, .27, BLACK, .505); hit(c, -.57, -.13, .08, .52, .66); [blob(s, (-.35+.08*e, .3+.03*e, .67), (.10, .06, .05), CLOTH, q, .8, 8) for e, q in ((-1, PAPERW), (1, (.45, .50, .20)))]
def pc_cargo(s, c, p, g):
    [cyl(s, (e*.20, .12, .12), (e*.20, .06, 1.25), .018, None, 8, PAINT, p['b']) for e in (-1, 1)]; [cyl(s, (-.2, .12-.05*q, .3+.3*i), (.2, .12-.05*q, .3+.3*i), .012, None, 6, PAINT, p['b']) for i, q in enumerate((0, .3, .6, .9))]; bx(s, -.24, .24, .10, .42, .10, .12, CHROME); [cyl(s, (e*.24, .10, .11), (e*.29, .10, .11), .11, None, 14, PAINT, BLACK) for e in (-1, 1)]; hit(c, -.3, .3, 0, .5, 1.25)
    for i, (w, h, q) in enumerate(((.42, .34, (.56, .38, .20)), (.36, .26, (.62, .43, .24)), (.30, .22, p['a']))): z = .12+(0, .34, .60)[i]; bx(s, -w/2, w/2, .13, .43, z, z+h-.004, q); bx(s, -.03, .03, .431, .433, z, z+h-.004, (.74, .62, .40))
    T(s, 'FRAGILE', .06, 0, .22, REDD, .435); T(s, 'NOT ANY MORE', .036, 0, .15, INKW, .435); [cyl(s, (.48+.1*i, .02, 1.35), (.48+.1*i, .09, 1.35), .012, None, 6, PAINT, CHROME) for i in range(3)]; [bx(s, .44+.1*i, .52+.1*i, .05, .085, 1.12, 1.34, (.70, .50, .16), CLOTH, .012) for i in range(3)]
    bx(s, -.72, -.36, 0, .02, 1.05, 1.75, PAPERW); [T(s, t, fitted(t, .06, .33), -.54, 1.66-.10*i, REDD if i == 5 else INKW, .022) for i, t in enumerate(('DAYS SINCE', 'SOMETHING', 'FELL ON', 'SOMEBODY', '', '0'))]
def pc_garden(s, c, p, g):
    bx(s, -.7, .7, 0, .03, 1.62, 1.70, PINE)
    for i, x in enumerate((-.55, -.27, .02)):
        cyl(s, (x, .07, .55), (x, .07, 1.66), .014, None, 7, PAINT, PINE)
        if i == 0: [cyl(s, (x+q*.05, .07, .55), (x+q*.05, .09, .30), .006, None, 5, MECH, CHROME) for q in range(-3, 4)]; bx(s, x-.17, x+.17, .06, .08, .54, .57, CHROME)
        elif i == 1: bx(s, x-.10, x+.10, .06, .075, .26, .58, CHROME, MECH, .01)
        else: [cyl(s, (x+q*.055, .07, .60), (x+q*.055, .08, .28), .008, None, 5, MECH, CHROME) for q in (-1, 0, 1)]; bx(s, x-.07, x+.07, .06, .08, .57, .60, CHROME)
    bx(s, .20, .72, .05, .47, 0, .30, shade(PINE, .8)); bx(s, .23, .69, .08, .44, .27, .302, BLACK); hit(c, .2, .72, .05, .47, .4); [blob(s, (.27+.09*(i % 5), .14+.12*(i//5), .33), (.052, .052, .047), PAINT, ((.66, .06, .03), (.72, .14, .03))[i % 2], 1, 8) for i in range(15)]; T(s, 'TAKE ONE', .07, .46, .17, BLACK, .473); T(s, 'NOT YOU, MARCO', .038, .46, .08, BLACK, .473)
def pc_ball(s, c, p, g):
    bx(s, -.72, .30, 0, .03, 1.02, 1.78, OAKW); quad_(s, -.68, .26, 1.06, 1.74, .032, (.06, .26, .12)); w = (.74, .76, .72); [bx(s, a, b, .03, .034, z0, z1, w) for a, b, z0, z1 in ((-.66, .24, 1.08, 1.09), (-.66, .24, 1.71, 1.72), (-.66, -.65, 1.08, 1.72), (.23, .24, 1.08, 1.72), (-.215, -.205, 1.08, 1.72))]
    for i in range(11): x, z = -.6+.80*g.random(), 1.14+.52*g.random(); T(s, 'XO'[i % 2], .07, x, z, ((.86, .74, .10), PAPERW)[i % 2], .036)
    T(s, 'PLAN: SCORE MORE THAN THEM', .05, -.21, .97, INKW, .004); r = .30
    for i in range(12): a = 2*math.pi*i/12; cyl(s, (.45+.20*math.cos(a), .27+.20*math.sin(a), .02), (.45+.24*math.cos(a), .27+.24*math.sin(a), .72), .006, None, 5, PAINT, CHROME)
    for z, r in ((.03, .20), (.38, .22), (.72, .24)): [cyl(s, (.45+r*math.cos(math.pi*i/8), .27+r*math.sin(math.pi*i/8), z), (.45+r*math.cos(math.pi*(i+1)/8), .27+r*math.sin(math.pi*(i+1)/8), z), .008, None, 5, PAINT, CHROME, False) for i in range(16)]
    [ball(s, .45+x, .27+y, z, q) for x, y, z, q in ((-.08, .04, .15, WHITE_), (.08, -.05, .19, (.76, .36, .06)), (0, .07, .37, WHITE_), (-.07, -.06, .55, (.70, .62, .12)), (.08, .05, .62, WHITE_))]; hit(c, .2, .7, .02, .52, .74)
    bx(s, .36, .74, 0, .20, 1.40, 1.43, PINE); lathe(s, (.55, .10, 1.43), [(.055, 0), (.055, .03), (.012, .05), (.012, .10), (.05, .14), (.07, .24), (.062, .24), (0, .12)], 16, FOIL, (.62, .40, .16)); T(s, '4TH OF 4', .05, .55, 1.36, INKW, .004)
def pc_galley(s, c, p, g):
    cyl(s, (-.7, .12, 1.72), (.7, .12, 1.72), .013, None, 8, PAINT, CHROME); [cyl(s, (e*.68, 0, 1.72), (e*.68, .12, 1.72), .012, None, 6, PAINT, CHROME) for e in (-1, 1)]
    for i, x in enumerate((-.56, -.30, -.10, .06, .20, .46)):
        if i in (0, 1, 5): r = (.14, .11, .16)[(0, 1, 5).index(i)]; cyl(s, (x, .10, 1.70), (x, .10, 1.70-.24), .010, None, 6, PAINT, BLACK); cyl(s, (x, .06, 1.46-r), (x, .10, 1.46-r), r*.85, r, 18, MECH, (CHROME, (.50, .24, .10), BLACK)[i % 3])
        else: cyl(s, (x, .12, 1.72), (x, .12, 1.36), .007, None, 5, PAINT, CHROME); blob(s, (x, .13, 1.34), (.045, .045, .035), MECH, CHROME, .8, 8)
    bx(s, -.45, .45, .04, .50, .82, .86, CHROME, MECH, .008); [bx(s, e*.41-.02, e*.41+.02, y-.02, y+.02, 0, .82, CHROME) for e in (-1, 1) for y in (.08, .46)]; bx(s, -.43, .43, .06, .48, .24, .26, CHROME); hit(c, -.45, .45, .04, .5, .86); [cyl(s, (x, .27, .26), (x, .27, .26+h), .15, None, 16, MECH, CHROME) for x, h in ((-.24, .30), (.16, .22))]
    bx(s, -.2, .16, .16, .40, .86, .885, PINE); [blob(s, (-.12+.1*i, .28, .90), (.045, .05, .035), PAINT, (.72, .54, .30), .9, 8) for i in range(3)]; T(s, 'IF IT MOVES, IT IS NOT DONE', .05, 0, 1.86, INKW, .004)
def pc_space(s, c, p, g):
    bx(s, -.72, .72, 0, .42, 1.10, 1.14, CHROME); bx(s, -.72, .72, 0, .42, .52, .56, CHROME); [bx(s, e*.70-.02, e*.70+.02, 0, .42, 0, 1.75, p['a']) for e in (-1, 1)]; bx(s, -.72, .72, 0, .02, 0, 1.75, p['k']); hit(c, -.72, .72, 0, .42, 1.75)
    [globe(s, x, .21, 1.14, q) for x, q in ((-.46, WHITE_), (0, p['b']), (.46, WHITE_))]
    for x in (-.45, -.05): bx(s, x-.15, x+.15, .10, .34, .56, 1.0, WHITE_, SKIN, .03); [cyl(s, (x+e*.07, .36, .62), (x+e*.07, .36, .94), .05, None, 10, PAINT, p['b']) for e in (-1, 1)]
    [bx(s, .24+.13*i, .34+.13*i, .10, .34, .56, .66, (.70, .70, .66), CLOTH, .02) for i in range(3)]; [boots(s, x, .2, (.70, .70, .66), .34) for x in (-.5, -.2, .1, .4)]; T(s, 'BREATHE OUT. NOW CHECK THE SEAL AGAIN', .05, 0, 1.83, INKW, .004)
def pc_night(s, c, p, g):
    bx(s, -.72, .72, .06, .72, .32, .36, p['a'], CLOTH, .01); [cyl(s, (e*.66, y, 0), (e*.66, y, .32), .015, None, 6, PAINT, CHROME) for e in (-1, 1) for y in (.12, .66)]; bx(s, -.70, .32, .08, .70, .36, .44, (.34, .30, .24), CLOTH, .03); pillow(s, .5, .38, .46, 0, PAPERW, .2, 0.); hit(c, -.72, .72, .06, .72, .44)
    bx(s, -.6, .6, 0, .06, 1.15, 1.55, BLACK)
    for i in range(6): x = -.5+.2*i; cyl(s, (x, .10, 1.18), (x, .10, 1.40), .024, None, 10, MECH, (.70, .10, .05) if i == 2 else BLACK); cyl(s, (x, .10, 1.40), (x, .10, 1.48), .03, .042, 10, MECH, CHROME); quad_(s, x-.012, x+.012, 1.50, 1.52, .062, OFF, GREEN if i != 2 else RED)
    T(s, 'THIS BED IS FOR INSPECTING THE CEILING', .045, 0, 1.68, INKW, .004)
def pc_pilot(s, c, p, g):
    board(s, c, 1.4, .82, ('LANDINGS THIS WEEK', 'IVY    12   ALL ON THE PAD', 'BEAR   9   ONE ON THE FENCE', 'MARCO  1   WE FOUND MOST OF IT'), 1.55); bx(s, -.4, .4, 0, .36, .70, .73, DARKW); hit(c, -.4, .4, 0, .36, .73); snug.ship(s, -.12, .18, .82, .36, (.40, .42, .44), 1); cyl(s, (.24, .18, .73), (.24, .18, .90), .02, None, 8, PAINT, BLACK); blob(s, (.24, .18, .92), (.035, .045, .05), PAINT, REDD, 1, 8); [bx(s, e*.36-.02, e*.36+.02, 0, .3, .5, .7, DARKW) for e in (-1, 1)]
def pc_medic(s, c, p, g):
    B = (.76, .72, .60); x, y = .30, .28; cyl(s, (x, y, 0), (x, y, .03), .24, .22, 16, PAINT, BLACK); cyl(s, (x, y-.06, .03), (x, y-.06, 1.78), .012, None, 6, PAINT, CHROME); hit(c, x-.22, x+.22, .05, .5, 1.8)      # Kevin
    blob(s, (x, y, 1.70), (.08, .10, .10), PAINT, B, .8, 12); bx(s, x-.045, x+.045, y+.02, y+.085, 1.575, 1.63, B, PAINT, .01); [blob(s, (x+e*.032, y+.085, 1.70), (.022, .018, .024), PAINT, BLACK, .8, 8) for e in (-1, 1)]; [blob(s, (x, y-.02, 1.52-.045*i), (.022, .025, .017), PAINT, B, .8, 6) for i in range(14)]
    for j in range(6):
        z, r = 1.44-.055*j, .10+.012*min(j, 3); P = [V((x+r*math.cos(a), y+.02+.075*math.sin(a), z-.03*math.sin(a))) for a in [2*math.pi*i/12 for i in range(12)]]; [cyl(s, a, b, .007, None, 4, PAINT, B, False) for a, b in zip(P, P[1:]+P[:1])]
    blob(s, (x, y, .93), (.12, .065, .06), PAINT, B, .7, 10)
    for e in (-1, 1): Q = (((.15, 1.46), (.19, 1.18), (.17, .92)), ((.08, .90), (.09, .50), (.09, .09))); [cyl(s, (x+e*a, y, b), (x+e*a2, y, b2), .014, None, 6, PAINT, B) or blob(s, (x+e*a2, y, b2), (.02, .02, .02), PAINT, B, .9, 6) for q in Q for (a, b), (a2, b2) in zip(q, q[1:])]; bx(s, x+e*.09-.03, x+e*.09+.03, y-.03, y+.12, .06, .09, B); bx(s, x+e*.17-.025, x+e*.17+.025, y-.012, y+.012, .80, .91, B)
    cyl(s, (x, y, 1.13), (x, y, 1.16), .035, None, 8, PAINT, p['a']); cap(s, x, y, 1.76, REDD); bx(s, -.72, -.05, 0, .025, 1.1, 1.75, PAPERW); T(s, 'KEVIN', .15, -.385, 1.60, REDD, .027); [T(s, t, fitted(t, .05, .6), -.385, 1.45-.09*i, INKW, .027) for i, t in enumerate(('GAVE BLOOD', 'THEN GOT CARRIED AWAY', 'DO NOT DRESS HIM UP'))]
    for q in (-.60, -.42): [cyl(s, (q+e*.05, .10, .30), (q+e*.05, .04, 1.0), .010, None, 6, PAINT, PINE) for e in (-1, 1)]; cyl(s, (q, .12, 0), (q, .10, .32), .012, None, 6, PAINT, PINE); bx(s, q-.07, q+.07, .02, .06, 1.0, 1.04, BLACK, CLOTH, .01)
def pc_band(s, c, p, g):
    cyl(s, (-.36, .02, .36), (-.36, .44, .36), .35, None, 26, PAINT, p['a']); cyl(s, (-.36, .44, .36), (-.36, .445, .36), .33, None, 26, PAINT, PAPERW); T(s, 'BOOM', .16, -.36, .36, REDD, .449); [cyl(s, (-.36, y, .36), (-.36, y+.025, .36), .36, None, 26, PAINT, BRASSW) for y in (.02, .42)]; hit(c, -.72, 0, 0, .46, .72)
    P = [(.30, .20, .34), (.30, .20, .75), (.36, .20, .86), (.48, .20, .86), (.54, .20, .75), (.54, .20, .34), (.48, .20, .22), (.36, .20, .22), (.30, .20, .34)]; gym.tube(s, P, .035, BRASSW, 9, MECH); lathe(s, (.30, .20, .80), [(.035, 0), (.05, .15), (.10, .28), (.21, .38), (.19, .375), (.06, .2), (0, .1)], 20, MECH, BRASSW); [cyl(s, (.40+.05*i, .20, .52), (.40+.05*i, .20, .72), .014, None, 7, MECH, CHROME) for i in range(3)]; cyl(s, (.42, .2, 0), (.42, .2, .2), .14, .02, 10, PAINT, BLACK); hit(c, .2, .62, .05, .38, 1.1)
    bx(s, -.7, .7, 0, .025, 1.28, 1.76, p['b']); T(s, 'TONIGHT: BOTH SONGS', .10, 0, 1.60, INKW, .028); T(s, 'EARPLUGS AT THE DOOR', .06, 0, 1.44, INKW, .028)
def pc_fire(s, c, p, g):
    cyl(s, (-.36, .04, .95), (-.36, .30, .95), .13, None, 16, PAINT, REDD); [cyl(s, (-.36, y, .95), (-.36, y+.02, .95), .34, None, 24, PAINT, REDD) for y in (.03, .30)]
    for i in range(3): [cyl(s, (-.36+.27*math.cos(a), .10+.08*i, .95+.27*math.sin(a)), (-.36+.27*math.cos(a+.45), .10+.08*i, .95+.27*math.sin(a+.45)), .038, None, 7, CLOTH, (.70, .64, .48), False) for a in [2*math.pi*j/14 for j in range(14)]]
    hit(c, -.7, -.02, 0, .33, 1.3); bx(s, .06, .72, 0, .03, 1.2, 1.7, REDD)
    for e in (-1, 1): s.mat(M.Translation((.39, .05, 1.45)) @ M.Rotation(e*.8, 4, 'Y')); cyl(s, (0, 0, -.30), (0, 0, .26), .013, None, 7, PAINT, PINE); bx(s, -.10, .04, -.012, .012, .17, .27, CHROME, MECH, .005); s.mat(M())
    [(cyl(s, (x, .16, .04), (x, .16, .46), .08, None, 14, PAINT, REDD), cyl(s, (x, .16, .46), (x, .16, .54), .08, .025, 14, PAINT, REDD), bx(s, x-.05, x+.04, .14, .18, .55, .59, BLACK)) for x in (.18, .40, .62)]; hit(c, .1, .7, .08, .24, .55); T(s, 'IN CASE OF FIRE', .06, .39, 1.12, INKW, .004); T(s, 'THAT IS US', .06, .39, 1.03, INKW, .004)
CREW = {'reactor': (pc_reactor, ('REACTOR WATCH', 'IF YOU GLOW, SIGN HERE'), ('CORE CREW', 'WARM HANDS, WARMER BOOTS'), ('THE HOT SHIFT', 'NOBODY STEALS OUR SOCKS')), 'cargo': (pc_cargo, ('CARGO HANDS', 'WE LIFT. YOU POINT'), ('DECK CREW', 'IT WAS LIKE THAT WHEN WE GOT IT'), ('THE HEAVIES', 'BEND THE KNEES')),
        'garden': (pc_garden, ('GARDENERS', 'MUD STAYS ON THIS SIDE'), ('COMPOST CLUB', 'YOU GET USED TO IT'), ('ROOT DIVISION', 'WE KNOW WHERE THINGS ARE BURIED')), 'ball': (pc_ball, ('HOME TEAM', 'THE AWAY TEAM IS 4 LIGHT YEARS LATE'), ('PERIHELION COMETS', 'SEEN EVERY 76 YEARS, LIKE A GOAL'), ('RESERVES', 'WARMING THE BENCH SINCE LAUNCH')),
        'galley': (pc_galley, ('GALLEY CREW', 'SOUP IS A STATE OF MIND'), ('THE COOKS', 'COMPLAIN AND YOU PEEL'), ('KITCHEN HANDS', 'COUNT YOUR FINGERS')), 'space': (pc_space, ('SPACEWALKERS', 'WENT OUT FOR SOME AIR. FOUND NONE'), ('HULL GANG', 'LAST ONE IN SHUTS THE DOOR'), ('THE FLOATERS', 'CLIP ON. THEN CLIP ON AGAIN')),
        'night': (pc_night, ('NIGHT WATCH', 'IT IS ALWAYS NIGHT OUT THERE'), ('THE GRAVE SHIFT', 'QUIET, SOMEBODY IS GUARDING'), ('LATE SHIFT', 'GOOD MORNING, GOOD NIGHT')), 'pilot': (pc_pilot, ('PILOTS', 'EGOS ON THE TOP SHELF'), ('FLIGHT CREW', 'ANY LANDING IS A STORY'), ('RED WING', 'IT WAS WHITE WHEN WE GOT IT')),
        'medic': (pc_medic, ('MEDICS', 'SAY AH. NOT AAAAH'), ('WARD STAFF', 'THE COAT IS NOT A COSTUME'), ('STRETCHER TEAM', 'YOU CALL, WE CARRY')), 'band': (pc_band, ("THE SHIP'S BAND", 'BY ORDER OF THE CAPTAIN'), ('BRASS SECTION', 'IN SPACE NO ONE HEARS A TUBA'), ('CHOIR AND DRUMS', 'MOSTLY DRUMS')), 'fire': (pc_fire, ('FIRE BRIGADE', 'BOOTS ON IN NINE SECONDS'), ('HOSE COMPANY', 'WE ALSO DO BIRTHDAYS'), ('SMOKE EATERS', 'WHO BURNED THE TOAST'))}
NOTES = ('DAVE', 'NOT DAVE', 'KEEP OUT', 'EMPTY. HONEST', 'SNACKS', 'ASK IVY', 'BROKEN', 'WET', 'MINE', 'ALSO MINE', 'LOST KEY 2141', 'DO NOT SMELL')
def deal(plan):
    """every crew once before the second round, the same crew never twice on one deck"""
    names = list(CREW); had = {}; jobs = [(k, i) for i in range(3) for k in names]
    for r in sorted((r for r in plan if r['type'] == 'Locker room'), key=lambda r: r['id']):
        j = next((j for j in jobs if (r['deck'], j[0]) not in had), jobs[0]); jobs.remove(j); had[r['deck'], j[0]] = 1; PLACE[r['id']] = (*j, (j[1]+names.index(j[0])) % 3)
def tint(r): return PAL[PLACE[r.id][2]]['w']
def floor(r):
    """dark rubber tiles, a lighter one here and there"""
    p = PAL[PLACE[r.id][2]]; e = max(r.edges, key=lambda e: e['L']); t, n = e['t'], e['n']; Q = [V(q)-e['a'] for q in r.poly.exterior.coords]; A = .75; U, N = [q.dot(t) for q in Q], [q.dot(n) for q in Q]
    for i in range(int(min(U)//A), int(max(U)//A)+1):
        for j in range(int(min(N)//A), int(max(N)//A)+1):
            q = Polygon([tuple(e['a']+t*a*A+n*b*A) for a, b in ((i, j), (i+1, j), (i+1, j+1), (i, j+1))]).intersection(r.poly); h = (i*7+j*13) % 11
            if q.is_empty or q.geom_type != 'Polygon' or q.area < 1e-4: continue
            f = [V((*c, r.z)) for c in list(q.exterior.coords)[:-1]]; r.s.face(f if sum(a.x*b.y-b.x*a.y for a, b in zip(f, f[1:]+f[:1])) > 0 else f[::-1], FLOOR, shade(p['a'], 1.2) if h == 4 else shade(p['k'], 1.9 if (i+j) % 2 else 1.6))
def panels(r, w, u0, u1, H):
    """painted metal sheets with seams, a broad stripe in the colour of the crew"""
    p = PAL[PLACE[r.id][2]]; n = max(1, round((u1-u0)/1.2)); d = (u1-u0)/n; w(u0, u1, 0, .14, p['k'], PAINT)
    for i in range(n): a, b = u0+i*d, u0+(i+1)*d; w(a+.006, b-.006, .14, 1.12, shade(p['w'], .80), HULL); w(a+.006, b-.006, 1.36, 2.40, None, SKIN); [w(max(u0, x-.006), min(u1, x+.006), .14, 2.40, shade(p['k'], 1.2), PAINT) for x in ((a, b) if i == n-1 else (a,))]
    for i in range(n): a, b = u0+i*d, u0+(i+1)*d; w(a+.006, b-.006, 1.12, 1.30, p['b'], PAINT); w(a+.006, b-.006, 1.30, 1.36, p['a'], PAINT)
    w(u0, u1, 2.40, 2.46, p['a'], PAINT); w(u0, u1, 2.46, H, shade(p['w'], 1.12), SKIN)
def unit(r, key, fn, v, o, t, n):
    if key not in crops.UNITS: p, c = proto('Unit_'+key), proto('c'); fn(p, c, random.Random(key), v); crops.UNITS[key] = (p, c)
    m = M.Translation((0, 0, r.z)) @ axes(o, t, n); c = crops.UNITS[key][1]; r.kids.append((key, m)); b = len(r.c.v); r.c.v += [m @ q for q in c.v]; r.c.f += [[b+i for i in f] for f in c.f]; r.c.m += c.m; r.c.c += c.c; r.c.s += c.s
def stand(r, w, d, key, fn, v, notes=None):
    """a shared unit on a free length of wall"""
    for e in sorted(r.edges, key=lambda e: (e['door'], -e['L'])):
        for u in [w/2+.02+.04*q for q in range(int((e['L']-w-.04)/.04)+1)]:
            o = e['a']+e['t']*u
            if r.free(o+e['n']*(d/2+.012), e['t'], e['n'], w-.004, d, .0): unit(r, key, fn, v, o+e['n']*.008, e['t'], e['n']); return axes(o+e['n']*.008, e['t'], e['n'])
def fit(r):
    k, i, j = PLACE[r.id]; p = PAL[j]; g = random.Random(r.id); d = r.door; A = r.poly.area; piece, *signs = CREW[k]
    if d: r.used.append(Polygon([tuple(d[0]+V((-d[1].y, d[1].x))*x+d[1]*y) for x, y in ((-.85, -.1), (.85, -.1), (.85, 1.6), (-.85, 1.6))]))
    n0 = len(r.s.f); wall(r, 1.5, .75 if k == 'night' else .54, piece, p, g); hang(r, 1.55, plaque, *signs[i], p['a'], z=1.75) or hang(r, .95, plaque, *signs[i], p['a'], z=1.75, wide=.9)
    rails = sum(bool(stand(r, 1.72, .48, f'Rail_{k}{j}', rail, (k, j))) for _ in range(1 if A < 28 else 2 if A < 60 else 3)); A > 24 and wall(r, 1.65, .55, wash.basins, 2, dict(p, k=(.70, .71, .68)), r.id); n = 0
    while n < A*.42:
        m = stand(r, 1.145, .56, f'Lockers_{j}{(n+j) % 3}', block, (j, (n+j) % 3))
        if not m: break
        n += 1
        if (n+j) % 3 != 0 and g.random() < .8: put(r, m, lambda s, c, t: (quad_(s, -.09, .09, 1.30, 1.38, .4935, PAPERW), T(s, t, fitted(t, .05, .17), 0, 1.34, INKW, .4945, 1)), g.choice(NOTES))
    seats = 0
    for q in range(max(1, int(A/13))):
        h = len(r.used); ok = mid(r, 1.5, .42, lambda s, c: None, clear=.80, far=16)
        if not ok or len(r.used) == h: break
        x = list(r.used[-1].exterior.coords); a, b, d_ = V(x[0]), V(x[1]), V(x[3]); o = (a+b)/2+(d_-a)/2; unit(r, f'Bench_{j}{(q+j) % 3}', island, (j, (q+j) % 3), o, (b-a).normalized(), (d_-a).normalized()); seats += 1
    hang(r, .7, picture, r.id, z=1.72); wall(r, .5, .5, lambda s, c: (cyl(s, (0, .25, 0), (0, .25, .60), .17, .21, 16, PAINT, p['b']), cyl(s, (0, .25, .60), (0, .25, .605), .19, None, 16, PAINT, BLACK), [blob(s, (.07*math.cos(a), .25+.07*math.sin(a), .62), (.10, .08, .06), CLOTH, q, .8, 8) for a, q in ((0, PAPERW), (2, p['a']), (4, (.60, .56, .40)))], hit(c, -.2, .2, .05, .45, .62)), corner=True)
    return k, j, round(A), 'rails', rails, 'lockers', 3*n, 'benches', seats, sum(len(f)-2 for f in r.s.f[n0:])
