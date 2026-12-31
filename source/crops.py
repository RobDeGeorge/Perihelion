"""Crop halls and harvest rooms of deck 24: 42 halls that feed the crew, fourteen kinds of crop with three halls each, and six rooms where the harvest is washed, weighed and packed. hydro.py is the show garden of the hydroponics bays; here the plants are plain ones with few triangles, because a hall holds hundreds.
build_shells.py makes the walls and calls fit(room). A unit of a row is modelled round its own middle, x along the row; pieces for the walls as in snug.py."""
from snug import *
import snug
PLACE = {}; WHITEW = (.70, .72, .70); FERNW = (.10, .28, .10); SOIL = (.060, .036, .020); ALU = (.55, .57, .58); GREENL = (.16, .40, .08); LIMEL = (.32, .52, .12); DEEPL = (.05, .22, .07); CRATEW = (.50, .32, .14); WALLH = 3.4
def D2(a): return V((math.cos(a), math.sin(a), 0))
def lf(s, p, a, L, w, lift, c, tip=0.):
    """leaf of two triangles, seen from both sides; a: which way it points, tip: how much lower the point hangs than the middle"""
    p = V(p); d = D2(a); q = V((-d.y, d.x, 0))*w/2; m = p+d*L*.45+UPV*L*lift; e = p+d*L+UPV*L*(lift-tip); F = ([p, m+q, m-q], [m-q, m+q, e]); F = [f if (f[1]-f[0]).cross(f[2]-f[0]).z > 0 else f[::-1] for f in F]
    for f in F: s.face(f, CLOTH, c); s.face([v-UPV*.002 for v in f[::-1]], CLOTH, shade(c, .72))
def fruit(s, p, r, c, h=1., n=6):
    p = V(p); P = [p-UPV*r*h]+[p+D2(2*math.pi*i/n)*r for i in range(n)]+[p+UPV*r*h]; s.shared(P, [(0, (i+1) % n+1, i+1) for i in range(n)]+[(n+1, i+1, (i+1) % n+1) for i in range(n)], PAINT, c)
def stem(s, a, b, r, c, n=4): cyl(s, a, b, r, None, n, CLOTH, c, False)
def tuft(s, p, h, c, g, n=5, spread=.35, w=.02):
    """blades of grass"""
    p = V(p)
    for i in range(n): a = g.uniform(0, 6.3); q = D2(a+1.57)*w/2; t = p+D2(a)*h*spread*g.uniform(.3, 1)+UPV*h*g.uniform(.8, 1.1); k = shade(c, g.uniform(.75, 1.25)); s.face([p-q, p+q, t], CLOTH, k); s.face([p+q, p-q, t], CLOTH, k)
def bed(s, c, w, d, h, col, top=SOIL):
    bx(s, -w/2, w/2, -d/2, d/2, 0, h, col, PAINT, .015); bx(s, -w/2+.05, w/2-.05, -d/2+.05, d/2-.05, h-.02, h+.004, top); hit(c, -w/2, w/2, -d/2, d/2, h)
def bar(s, w, m=BAY, z=None, d=.0):
    """light over a row, hung from the ceiling"""
    z = z or WALLH-.45; bx(s, -w/2+.08, w/2-.08, d-.09, d+.09, z, z+.05, ALU); s.face([(x, d+y, z-.002) for x, y in ((-w/2+.12, .07), (w/2-.12, .07), (w/2-.12, -.07), (-w/2+.12, -.07))], m, OFF); [cyl(s, (e*(w/2-.4), d, z+.05), (e*(w/2-.4), d, WALLH), .006, None, 4, PAINT, ALU, False) for e in (-1, 1)]
def grid(w, d, nx, ny, g, j=.05): return [((i+.5-nx/2)*w/nx+g.uniform(-j, j), (k+.5-ny/2)*d/ny+g.uniform(-j, j)) for i in range(nx) for k in range(ny)]
# ================================================================== CROPS: one unit of a row
def u_leaf(s, c, g, i):
    w, d = 2.4, 1.1; H = (.30, 1.12, 1.94) if WALLH > 3 else (.30, 1.12); kinds = [(GREENL, .15, .16), (LIMEL, .17, .18), ((.30, .05, .12), .15, .13), (DEEPL, .20, .11)]
    [bx(s, e*(w/2-.03)-.025, e*(w/2-.03)+.025, f*(d/2-.03)-.025, f*(d/2-.03)+.025, 0, H[-1]+.80, ALU) for e in (-1, 1) for f in (-1, 1)]; hit(c, -w/2, w/2, -d/2, d/2, 2.6)
    for z in H:
        bx(s, -w/2, w/2, -d/2, d/2, z, z+.09, WHITEW); bx(s, -w/2+.05, w/2-.05, -.10, .10, z+.76, z+.79, ALU); s.face([(x, y, z+.758) for x, y in ((-1.1, .08), (1.1, .08), (1.1, -.08), (-1.1, -.08))], GROW, OFF); k, L, W = g.choice(kinds)
        for x, y in grid(2.3, 1.0, 9, 4, g, .015): a0 = g.uniform(0, 6); [lf(s, (x, y, z+.09), a0+q*1.257, L, W, .75, shade(k, g.uniform(.75, 1.25)), .15) for q in range(5)]
def u_tomato(s, c, g, i):
    bed(s, c, 2.4, .5, .34, WHITEW); hit(c, -1.2, 1.2, -.12, .12, 2.2); T_ = WALLH-.75; bar(s, 2.4, GROW); cyl(s, (-1.2, 0, T_), (1.2, 0, T_), .012, None, 5, PAINT, ALU)
    for x in (-.9, -.3, .3, .9):
        stem(s, (x, 0, .34), (x+.03, .02, T_), .011, (.20, .34, .10)); yel = g.random() < .15
        for q in range(13):
            z = .52+q*(T_-.7)/13; a = q*2.4+g.uniform(-.3, .3); b = V((x, 0, z))+D2(a)*.10; [lf(s, b, a+f, .24, .15, .12, shade(GREENL, g.uniform(.7, 1.2)), .45) for f in (-.9, 0, .9)]
            if q in (1, 4, 7): [fruit(s, V((x, 0, z-.06-.055*f))+D2(a+1.5)*(.07+.02*(f % 2)), .036, (.80, .55, .05) if yel else (.76, .05, .02) if q < 7 else (.70, .34, .04)) for f in range(3)]
def u_maize(s, c, g, i):
    bed(s, c, 2.4, 1.9, .30, CRATEW); hit(c, -1.15, 1.15, -.9, .9, 1.9); bar(s, 2.4)
    for x, y in grid(2.2, 1.7, 5, 4, g, .06):
        h = g.uniform(1.55, 2.0); a0 = g.uniform(0, 3); stem(s, (x, y, .3), (x, y, .3+h), .014, LIMEL); [lf(s, (x, y, .3+h*(.2+.12*q)), a0+q*math.pi+g.uniform(-.3, .3), h*.36, .09, .42, shade(GREENL, g.uniform(.8, 1.4)), .55) for q in range(6)]
        d = D2(a0+1.57); p = V((x, y, .3+h*.5))+d*.035; cyl(s, p, p+d*.05+UPV*.20, .030, .010, 6, CLOTH, (.52, .60, .20)); tuft(s, (x, y, .3+h), .17, (.62, .46, .18), g, 4, .5)
def u_wheat(s, c, g, i):
    bed(s, c, 2.4, 2.0, .28, CRATEW); hit(c, -1.15, 1.15, -.95, .95, .9); bar(s, 2.4)
    for x, y in grid(2.3, 1.9, 14, 11, g, .06):
        h = g.uniform(.62, .80); tuft(s, (x, y, .28), h*.8, (.52, .44, .12), g, 3, .25, .022); t = V((x+g.uniform(-.05, .05), y+g.uniform(-.05, .05), .28+h)); stem(s, (x, y, .28), t, .004, (.58, .46, .16), 3); fruit(s, t+UPV*.03, .015, (.72, .50, .14), 3.4, 4)
def u_rice(s, c, g, i):
    bed(s, c, 2.4, 1.9, .26, (.30, .36, .34), (.05, .045, .03)); s.face([(x, y, .285) for x, y in ((-1.14, -.89), (1.14, -.89), (1.14, .89), (-1.14, .89))], WATER); bar(s, 2.4); hit(c, -1.15, 1.15, -.9, .9, .6)
    for x, y in grid(2.2, 1.7, 9, 7, g, .03): tuft(s, (x, y, .26), g.uniform(.36, .5), (.24, .50, .10), g, 7, .45, .022)
    if i == 9: fruit(s, (.42, .3, .32), .07, (.86, .62, .04), .8, 8); fruit(s, (.42, .37, .40), .045, (.86, .62, .04), 1, 8); cyl(s, (.42, .41, .395), (.42, .45, .39), .018, .006, 6, PAINT, (.80, .22, .02))
def u_berry(s, c, g, i):
    hit(c, -1.2, 1.2, -.42, .42, 1.5); [[cyl(s, (e*1.05, f*.42, 0), (e*1.05, 0, 1.62), .02, None, 6, PAINT, ALU, False) for f in (-1, 1)] for e in (-1, 1)]; bar(s, 2.4, GROW)
    for y, z in ((-.30, .72), (.30, .72), (-.16, 1.12), (.16, 1.12), (0, 1.50)):
        bx(s, -1.2, 1.2, y-.08, y+.08, z-.10, z, WHITEW)
        for q in range(9):
            x = -1.07+q*.267+g.uniform(-.02, .02); a0 = g.uniform(0, 6); [lf(s, (x, y, z), a0+f*1.57, .15, .12, .7, shade(GREENL, g.uniform(.75, 1.3)), .3) for f in range(4)]; e = 1 if y > 0 or y == 0 and q % 2 else -1
            for f in range(2): p = V((x+g.uniform(-.08, .08), y+e*g.uniform(.095, .12), z-g.uniform(.02, .09))); cyl(s, p+UPV*.015, p-UPV*.028, .018, .002, 5, PAINT, (.80, .03, .02) if g.random() < .8 else (.66, .60, .36))
def u_shroom(s, c, g, i):
    w, d = 2.4, .9; H = (.25, .95, 1.65) if WALLH > 3 else (.25, .95); [bx(s, e*(w/2-.03)-.025, e*(w/2-.03)+.025, f*(d/2-.03)-.025, f*(d/2-.03)+.025, 0, H[-1]+.60, INKW) for e in (-1, 1) for f in (-1, 1)]; hit(c, -w/2, w/2, -d/2, d/2, 2.2)
    for j, z in enumerate(H):
        bx(s, -w/2, w/2, -d/2, d/2, z, z+.16, CRATEW); bx(s, -w/2+.03, w/2-.03, -d/2+.03, d/2-.03, z+.15, z+.165, SOIL); k = (i+j) % 4; cap = ((.66, .60, .50), (.36, .20, .10), (.72, .54, .20), (.74, .10, .05))[k]
        for x, y in grid(2.2, .75, 8, 3, g, .09):
            r = g.uniform(.035, .072)*(1.25 if k == 1 else 1); h = r*g.uniform(1.4, 2.4); cyl(s, (x, y, z+.16), (x, y, z+.16+h), r*.36, r*.30, 4, PAINT, (.74, .70, .60), False); cyl(s, (x, y, z+.16+h-r*.15), (x, y, z+.16+h+r*.55), r, r*.42, 7, PAINT, shade(cap, g.uniform(.8, 1.15)))
    s.face([(x, y, H[-1]+.598) for x, y in ((-.5, .03), (.5, .03), (.5, -.03), (-.5, -.03))], GREEN, OFF); bx(s, -1.17, 1.17, -.04, .04, H[-1]+.6, H[-1]+.63, INKW)
def u_patch(s, c, g, i):
    bed(s, c, 2.4, 1.9, .34, CRATEW); bar(s, 2.4, z=WALLH-.45); hit(c, -1.15, 1.15, -.9, .9, .7)
    if i % 3:
        red = i % 3 == 2
        for x, y in grid(2.1, 1.6, 4, 3, g, .03): k = (.34, .10, .22) if red else (.40, .60, .26); fruit(s, (x, y, .50), .15, k, .9, 8); a0 = g.uniform(0, 6); [lf(s, (x, y, .36), a0+q*.9, .30, .28, .55, shade((.24, .10, .20) if red else (.22, .46, .22), g.uniform(.8, 1.2)), .05) for q in range(7)]
    else:
        for x, y in ((-.7, .4), (.1, -.45), (.75, .35)):
            r = g.uniform(.20, .32); surf(s, lambda u, v: V((x, y, .34+r*.72))+V((math.cos(6.2832*u)*math.sin(math.pi*v), math.sin(6.2832*u)*math.sin(math.pi*v), 0))*r*(1-.09*abs(math.sin(8*math.pi*u)))-UPV*r*.72*math.cos(math.pi*v), 16, 6, PAINT, (.72, .24, .03)); cyl(s, (x, y, .34+r*1.4), (x+.03, y, .34+r*1.4+.08), .022, .016, 5, PAINT, (.22, .26, .10))
        for x, y in grid(2.2, 1.7, 5, 4, g, .12): stem(s, (x, y, .34), (x, y, .52), .008, GREENL, 3); [lf(s, (x, y, .52), q*2.1+x, .22, .26, .15, shade(GREENL, g.uniform(.7, 1.2)), .2) for q in range(3)]
def u_tree(s, c, g, i):
    k = ((.76, .30, .03), (.62, .06, .04), (.80, .66, .06), (.40, .52, .12))[i % 4]; q = lambda r, j, z: V((r*math.cos(j*math.pi/4), r*math.sin(j*math.pi/4), z)); cyl(s, (0, 0, 0), (0, 0, .48), .46, .52, 14, PAINT, (.46, .17, .08)); cyl(s, (0, 0, .47), (0, 0, .484), .47, None, 14, PAINT, SOIL); hit(c, -.42, .42, -.42, .42, .5); hit(c, -.15, .15, -.15, .15, 2.)
    cyl(s, (0, 0, .48), (.03, 0, 1.45), .055, .040, 7, PAINT, DARKW, False); m = V((0, 0, 2.05 if WALLH > 3 else 1.6)); [cyl(s, (.03, 0, 1.3), m+D2(a)*.42, .022, .010, 5, PAINT, DARKW, False) for a in (.4, 1.9, 3.3, 5.0)]
    for j in range(210):
        z = g.uniform(-.55, .62); r = .72*math.sqrt(max(0, 1-(z/.68)**2)); a = g.uniform(0, 6.3); lf(s, m+D2(a)*r*g.uniform(.70, .96)+UPV*z, a+g.uniform(-.7, .7), .24, .15, .25, shade(DEEPL if j % 3 else GREENL, g.uniform(.7, 1.3)), .3)
    for j in range(16): z = g.uniform(-.55, .4); a = g.uniform(0, 6.3); fruit(s, m+D2(a)*.74*math.sqrt(max(.1, 1-(z/.72)**2))+UPV*z, .042, k)
    bar(s, 2.0)
def u_vine(s, c, g, i):
    red = i % 2; [bx(s, e*1.17-.035, e*1.17+.035, -.035, .035, 0, 1.95, OAKW) for e in (-1, 1)]; [cyl(s, (-1.2, 0, z), (1.2, 0, z), .005, None, 4, PAINT, ALU, False) for z in (.85, 1.35, 1.8)]; bx(s, -1.2, 1.2, -.25, .25, 0, .14, SOIL); hit(c, -1.2, 1.2, -.2, .2, 1.9); bar(s, 2.4)
    for x in (-.6, .6):
        cyl(s, (x, 0, .1), (x+.05, .02, .85), .035, .025, 6, PAINT, DARKW, False); [cyl(s, (x+.05, .02, .85), (x+e*.55, 0, .9), .02, .012, 5, PAINT, DARKW, False) for e in (-1, 1)]
        for q in range(48): z = g.uniform(.80, 1.95); a = g.choice((1.57, -1.57))+g.uniform(-.9, .9); lf(s, (x+g.uniform(-.58, .58), .02*math.sin(a), z), a, .22, .24, .1, shade(GREENL if g.random() < .8 else (.42, .36, .08), g.uniform(.7, 1.25)), .4)
        for q in range(3):
            o = V((x-.4+.4*q, g.choice((-.10, .10)), .86)); [fruit(s, o+D2(f*2.1)*(.045-.005*(f//3))-UPV*.032*(f//3), .024, shade((.16, .04, .16) if red else (.42, .54, .16), g.uniform(.8, 1.25)), 1, 5) for f in range(10)]
def u_sun(s, c, g, i):
    bed(s, c, 2.4, 1.1, .34, CRATEW); hit(c, -1.15, 1.15, -.5, .5, 1.8); bar(s, 2.4)
    for x, y in grid(2.2, .9, 5, 2, g, .06):
        h = g.uniform(1.25, 1.95); stem(s, (x, y, .3), (x, y, .3+h), .015, GREENL, 5); [lf(s, (x, y, .3+h*(.25+.15*q)), q*2.4+x, .30, .20, .25, shade(GREENL, g.uniform(.7, 1.2)), .4) for q in range(4)]; e = 1 if y > 0 else -1; n = V((g.uniform(-.3, .3), e, .35)).normalized(); o = V((x, y, .3+h))+n*.05; u = UPV.cross(n).normalized(); v = n.cross(u); R_ = g.uniform(.10, .14)
        for q in range(12): a = q*math.pi/6; d = u*math.cos(a)+v*math.sin(a); t = (u*math.cos(a+1.57)+v*math.sin(a+1.57))*.035; f = [o+d*R_*.7-t, o+d*R_*.7+t, o+d*(R_+.10)]; s.face(f, CLOTH, (.82, .52, .03)); s.face([p-n*.003 for p in f[::-1]], CLOTH, (.60, .38, .03))
        disc(s, o+n*.006, u, v, R_*.85, PAINT, (.12, .06, .02), 10); disc(s, o-n*.006, v, u, R_*.85, PAINT, GREENL, 10)
def u_chilli(s, c, g, i):
    bed(s, c, 2.4, .9, .55, (.42, .44, .42)); bar(s, 2.4, GROW); hit(c, -1.15, 1.15, -.4, .4, 1.); k = ((.78, .04, .02), (.80, .34, .02), (.76, .60, .04), (.20, .44, .08))[i % 4]
    for x, y in grid(2.1, .7, 5, 2, g, .03):
        stem(s, (x, y, .55), (x, y, .88), .012, GREENL); [lf(s, (x, y, .72+.05*(q % 5)), q*1.1+x*3, g.uniform(.17, .25), .11, .5, shade(DEEPL, g.uniform(.9, 1.8)), .3) for q in range(12)]
        for q in range(6): a = g.uniform(0, 6.3); p = V((x, y, g.uniform(.76, .92)))+D2(a)*g.uniform(.13, .19); cyl(s, p, p-UPV*.085+D2(a)*.02, .013, .002, 5, PAINT, k)
def u_coffee(s, c, g, i):
    bed(s, c, 2.4, .9, .40, (.30, .20, .12)); bar(s, 2.4); hit(c, -1.15, 1.15, -.4, .4, 1.7)
    for x in (-.8, 0, .8):
        stem(s, (x, 0, .4), (x, 0, 1.75), .018, DARKW, 5)
        for q in range(64): z = g.uniform(.62, 1.8); r = .36*(1.25-(z-.6)/1.6); a = g.uniform(0, 6.3); lf(s, V((x, 0, z))+D2(a)*r*.5, a, .24, .10, .12, shade(DEEPL, g.uniform(.8, 1.7)), .4)
        for q in range(14): z = g.uniform(.7, 1.6); a = g.uniform(0, 6.3); fruit(s, V((x, 0, z))+D2(a)*.27*(1.25-(z-.6)/1.6), .017, (.60, .04, .03) if g.random() < .7 else (.30, .44, .08), 1, 5)
def u_meadow(s, c, g, i):
    bed(s, c, 2.4, 1.6, .30, CRATEW, (.07, .10, .03)); bar(s, 2.4); hit(c, -1.15, 1.15, -.75, .75, .8); K = ((.70, .10, .30), (.30, .16, .56), (.82, .60, .05), (.80, .78, .72), (.76, .06, .03), (.14, .28, .66))
    for x, y in grid(2.2, 1.4, 9, 6, g, .1): tuft(s, (x, y, .3), g.uniform(.25, .45), GREENL, g, 4, .4)
    for x, y in grid(2.2, 1.4, 8, 5, g, .12):
        h = g.uniform(.35, .75); t = V((x, y, .3+h)); stem(s, (x, y, .3), t, .005, GREENL, 3); k = g.choice(K); a0 = g.uniform(0, 1); [lf(s, t, a0+q*1.257, .075, .055, .25, k, .1) for q in range(5)]; fruit(s, t+UPV*.008, .013, (.80, .55, .04), .7, 5)
# ---- things along the walls and between the rows
def tank(s, c, g):
    """nutrient tanks, pump and mixing board"""
    for x, k, t in ((-.62, (.16, .34, .50), 'WATER'), (.12, (.18, .42, .18), 'LUNCH')): cyl(s, (x, .42, .12), (x, .42, 1.62), .33, None, 22, HULL, WHITEW); cyl(s, (x, .42, .5), (x, .42, .72), .336, None, 22, PAINT, k); cyl(s, (x, .42, 0), (x, .42, .12), .34, None, 16, PAINT, INKW); cyl(s, (x, .42, 1.62), (x, .42, WALLH), .035, None, 8, PAINT, k); T(s, t, .10, x, 1.05, INKW, .752)
    bx(s, .56, 1.0, .02, .24, .9, 1.7, INKW, PAINT, .01); display(s, 'crop', (.78, .255, 1.38), RT, UPV, .36, .26, 4, .01); [cyl(s, (.66+.08*q, .24, 1.05), (.66+.08*q, .262, 1.05), .018, None, 8, PAINT, k) for q, k in enumerate((REDD, (.70, .50, .05), (.10, .42, .12), PAPERW))]; bx(s, .60, .96, .10, .55, 0, .10, INKW); cyl(s, (.66, .33, .28), (.90, .33, .28), .13, None, 14, MECH, (.16, .34, .50)); hit(c, -.96, 1.0, 0, .76, 1.7)
def tools(s, c, g):
    bx(s, -.8, .8, 0, .02, 1.0, 1.9, CRATEW); [cyl(s, (x, .02, 1.78), (x, .07, 1.80), .008, None, 6, PAINT, INKW) for x in (-.6, -.3, 0, .3, .6)]
    for x, k in ((-.6, 0), (-.3, 1), (0, 2)):
        cyl(s, (x, .06, .35), (x, .06, 1.72), .014, None, 6, PAINT, OAKW)
        if k == 0: bx(s, x-.09, x+.09, .05, .065, .08, .38, ALU, MECH)
        elif k == 1: bx(s, x-.16, x+.16, .05, .07, .33, .36, ALU, MECH); [cyl(s, (x-.14+.056*q, .06, .33), (x-.14+.056*q, .11, .27), .005, None, 4, MECH, ALU) for q in range(6)]
        else: [cyl(s, (x+q*.05, .06, .08), (x+q*.05, .06, .36), .006, None, 4, MECH, ALU) for q in (-1, 0, 1)]; bx(s, x-.06, x+.06, .05, .07, .35, .37, ALU, MECH)
    blob(s, (.32, .10, 1.62), (.17, .05, .17), CLOTH, (.66, .52, .26), 1, 14); blob(s, (.32, .13, 1.62), (.08, .08, .08), CLOTH, (.62, .48, .22), 1, 10); T(s, 'RAKES FACE THE WALL. WE LEARNED', .045, 0, 1.94, INKW, .021); blob(s, (.62, .11, .13), (.06, .10, .13), CLOTH, (.10, .28, .12), .8, 10); blob(s, (.45, .11, .13), (.06, .10, .13), CLOTH, (.10, .28, .12), .8, 10)
def crates(s, c, g, k):
    """a pile of crates with what grows here"""
    for x, z in ((-.36, 0), (.36, 0), (-.02, .31)):
        w, d, h = .66, .44, .30; [bx(s, x-w/2, x+w/2, y-.01, y+.01, z+q, z+q+.08, CRATEW) for y in (.09, .09+d) for q in (.02, .11, .20)]; [bx(s, x+e*w/2-.01, x+e*w/2+.01, .09, .09+d, z+.02, z+.28, shade(CRATEW, .85)) for e in (-1, 1)]; bx(s, x-w/2, x+w/2, .09, .09+d, z+.01, z+.03, CRATEW); bx(s, x-w/2+.01, x+w/2-.01, .10, .08+d, z+.17, z+.18, shade(k, .45))
        for q in range(22): fruit(s, (x+g.uniform(-.27, .27), .31+g.uniform(-.16, .16), z+.205+g.uniform(0, .04)), g.uniform(.038, .055), shade(k, g.uniform(.8, 1.2)), .95)
    hit(c, -.7, .7, .05, .56, .6)
def hose(s, c, g): [cyl(s, (x, .05, 1.2), (x, .16, 1.2), r, None, 18, PAINT, k) for x, r, k in ((0, .08, REDD),)]; [cabin.disc(s, (0, .06+.02*q, 1.2), RT, UPV, .20-.006*q, PAINT, (.08, .30, .12), 22) for q in range(4)]; cyl(s, (.18, .08, 1.15), (.20, .10, .35), .014, None, 6, PAINT, (.08, .30, .12)); cyl(s, (.20, .10, .35), (.20, .10, .24), .02, .012, 8, PAINT, (.60, .42, .08))
def scarecrow(s, c, g, words):
    """in a crew suit, arms out, a bucket for a head"""
    cyl(s, (0, 0, 0), (0, 0, 1.6), .025, None, 6, PAINT, OAKW); cyl(s, (-.62, 0, 1.32), (.62, 0, 1.32), .02, None, 6, PAINT, OAKW); cyl(s, (0, 0, 0), (0, 0, .05), .26, .22, 12, PAINT, INKW); k = g.choice(((.62, .26, .05), (.16, .26, .40), (.44, .10, .08)))
    blob(s, (0, 0, 1.12), (.20, .13, .30), CLOTH, k, .75, 14); [cyl(s, (e*.12, 0, 1.33), (e*.56, 0, 1.30), .07, .055, 10, CLOTH, shade(k, .9)) for e in (-1, 1)]; [cyl(s, (e*.09, 0, .92), (e*.12, 0, .42), .08, .07, 10, CLOTH, shade(k, .8)) for e in (-1, 1)]; [[lf(s, (e*.6, 0, 1.30), (0 if e > 0 else math.pi)+q, .16, .02, .05, (.70, .54, .20)) for q in (-.4, 0, .4)] for e in (-1, 1)]
    cyl(s, (0, 0, 1.45), (0, 0, 1.76), .15, .12, 16, MECH, ALU); [cyl(s, (e*.05, .13, 1.64), (e*.05, .145, 1.64), .022, None, 8, PAINT, INKW) for e in (-1, 1)]; [bx(s, x-.012, x+.012, .135, .146, 1.52+.02*abs(x)/.05, 1.54+.02*abs(x)/.05, INKW) for x in (-.06, -.03, 0, .03, .06)]; blob(s, (0, 0, 1.80), (.24, .24, .03), CLOTH, (.60, .46, .20), 1, 14); blob(s, (0, 0, 1.85), (.12, .12, .09), CLOTH, (.60, .46, .20), 1, 12); T(s, words, .055, 0, 1.16, PAPERW, .137, 1); hit(c, -.25, .25, -.2, .2, 1.7)
def rover(s, c, g):
    """gardening robot with a basket"""
    bx(s, -.34, .34, -.24, .24, .16, .40, (.70, .52, .06), PAINT, .03); [cyl(s, (x, e*.25, .12), (x, e*.33, .12), .12, None, 14, PAINT, INKW) for x in (-.24, .24) for e in (-1, 1)]; bx(s, -.32, .10, -.20, .20, .40, .62, CRATEW); [fruit(s, (g.uniform(-.25, .03), g.uniform(-.13, .13), .63), .05, g.choice(((.76, .05, .02), (.72, .24, .03), GREENL))) for q in range(14)]
    cyl(s, (.22, 0, .40), (.22, 0, .85), .02, None, 8, PAINT, ALU); bx(s, .12, .34, -.13, .13, .85, 1.02, WHITEW, PAINT, .03); [cyl(s, (.34, e*.06, .945), (.352, e*.06, .945), .032, None, 12, GREEN, OFF) for e in (-1, 1)]; cyl(s, (.1, .2, .45), (.42, .26, .62), .018, None, 6, PAINT, ALU); fruit(s, (.44, .26, .64), .045, (.76, .05, .02)); hit(c, -.36, .36, -.33, .33, .9)
def hive(s, c, g):
    for j in range(3): bx(s, -.24, .24, .06, .50, .30+.22*j, .51+.22*j, ((.72, .58, .18), WHITEW, (.30, .46, .56))[j], PAINT, .008)
    bx(s, -.28, .28, .02, .54, .96, 1.01, ALU); [bx(s, e*.2-.02, e*.2+.02, y-.02, y+.02, 0, .3, OAKW) for e in (-1, 1) for y in (.1, .46)]; bx(s, -.12, .12, .50, .505, .33, .35, INKW); T(s, 'NIGHT SHIFT SLEEPS. TIPTOE', .028, 0, .62, INKW, .505); hit(c, -.28, .28, 0, .55, 1.0)
    for q in range(12): p = V((g.uniform(-.6, .6), g.uniform(.6, 1.2), g.uniform(.5, 1.6))); fruit(s, p, .009, (.78, .50, .03), .8, 4); [s.face(f, PAINT, PAPERW) for e in (-1, 1) for f in ([p, p+V((e*.018, .006, .010)), p+V((e*.014, -.010, .010))], [p+V((e*.014, -.010, .010)), p+V((e*.018, .006, .010)), p])]
def cask(s, c, g):
    for x, z in ((-.40, .36), (.40, .36), (0, 1.02)):
        P = [(.28, 0), (.34, .22), (.36, .40), (.34, .58), (.28, .80)]; [cyl(s, (x, .05+a[1], z), (x, .05+b[1], z), a[0], b[0], 16, PAINT, OAKW, False) for a, b in zip(P, P[1:])]; cabin.disc(s, (x, .85, z), RT, UPV, .27, PAINT, shade(OAKW, 1.2), 18); [cyl(s, (x, y, z), (x, y+.04, z), .357, None, 16, MECH, INKW) for y in (.25, .60)]
    [T(s, t, .07, x, z, INKW, .853) for x, z, t in ((-.4, .36, '2391'), (.4, .36, 'NOT 2392'), (0, 1.02, 'CAPTAIN'))]; hit(c, -.76, .76, 0, .88, 1.3)
def u_pack(s, c, g, i):
    """harvest room: a table with rollers, crates on it, a scale"""
    bx(s, -1.2, 1.2, -.45, .45, .80, .86, ALU, MECH); [bx(s, e*1.1-.04, e*1.1+.04, f*.38-.04, f*.38+.04, 0, .80, INKW) for e in (-1, 1) for f in (-1, 1)]; hit(c, -1.2, 1.2, -.45, .45, .9); K = ((.76, .05, .02), (.72, .24, .03), (.40, .60, .26), (.78, .60, .05), (.34, .10, .30), (.62, .42, .20))
    if i % 2: [cyl(s, (-1.12+.14*q, -.36, .90), (-1.12+.14*q, .36, .90), .035, None, 8, MECH, ALU) for q in range(17)]
    for q in range(3):
        x = -.78+.78*q
        if (i*3+q) % 5 == 4: bx(s, x-.2, x+.2, -.2, .2, .87, .97, WHITEW, PAINT, .02); bx(s, x-.24, x+.24, -.24, .24, .97, .99, ALU, MECH); fruit(s, (x, 0, 1.17), .20, (.72, .24, .03), .85, 12); display(s, 'log', (x, .215, .92), RT, UPV, .2, .06, 0, .006); continue
        z = .94; k = K[(i*3+q) % 6]; [bx(s, x-.33, x+.33, y-.01, y+.01, z+f, z+f+.08, CRATEW) for y in (-.22, .22) for f in (.01, .10, .19)]; [bx(s, x+e*.33-.01, x+e*.33+.01, -.22, .22, z, z+.27, shade(CRATEW, .85)) for e in (-1, 1)]; bx(s, x-.32, x+.32, -.21, .21, z+.16, z+.17, shade(k, .45)); [fruit(s, (x+g.uniform(-.27, .27), g.uniform(-.16, .16), z+.20+g.uniform(0, .04)), g.uniform(.04, .06), shade(k, g.uniform(.8, 1.2)), .95) for f in range(24)]
    bar(s, 2.4)
F_ = ((GREENL), (.76, .05, .02), (.80, .58, .08), (.74, .54, .20), (.60, .56, .40), (.80, .03, .02), (.66, .60, .50), (.72, .24, .03), (.76, .30, .03), (.20, .05, .20), (.80, .52, .03), (.78, .04, .02), (.32, .14, .06), (.78, .56, .06))
KIND = (   # unit, its length and depth, aisle, sign with three lines
    (u_leaf, 2.4, 1.1, 1.15, 'SALAD MINE', ('IT GROWS BACK. SO DO WE', 'EAT ME FIRST, SAYS LEVEL TWO', 'NO CROUTONS ARE GROWN HERE')), (u_tomato, 2.4, .5, 1.3, 'TOMATO DEPARTMENT', ('FRUIT. THE DEBATE IS CLOSED', 'KETCHUP PENDING', 'DO NOT SQUEEZE THE STAFF')),
    (u_maize, 2.4, 1.9, 1.15, 'CORN MAZE, DECK 24', ('IF LOST, POP', 'THE EARS ARE LISTENING', 'NO CROP CIRCLES. WE MEAN IT')), (u_wheat, 2.4, 2., 1.1, 'BREAD, UNFINISHED', ('PLEASE DO NOT RUN A HAND THROUGH IT IN SLOW MOTION', 'TOAST IN 90 DAYS', 'THE UPPER CRUST STARTS HERE')),
    (u_rice, 2.4, 1.9, 1.1, 'PADDY 9', ('SHOES OFF OR SHOES WET', 'SUSHI IS THIS WAY, SLOWLY', 'THE DUCK IS ON DUTY')), (u_berry, 2.4, .9, 1.2, 'STRAWBERRY FIELDS', ('FOR A WHILE', 'ONE FOR THE CRATE, NONE FOR YOU', 'STAINED COLLARS WILL BE QUESTIONED')),
    (u_shroom, 2.4, .9, 1.15, 'MUSHROOM CAVE', ('KEPT IN THE DARK, LIKE THE CREW', 'THE RED ONES ARE DECORATION', 'A FUN PLACE TO BE')), (u_patch, 2.4, 1.9, 1.15, 'THE PATCH', ('CABBAGES HAVE HEADS. USE YOURS', 'THE BIG PUMPKIN IS CALLED ADMIRAL', 'NO CARVING BEFORE OCTOBER. WHICH ONE?')),
    (u_tree, 2.4, 1.7, .9, 'ORCHARD', ('AN APPLE A DAY KEEPS MEDBAY AWAY', 'GRAVITY DEMONSTRATED DAILY', 'CLIMBING: UNDER TENS AND CAPTAINS ONLY')), (u_vine, 2.4, .5, 1.45, 'CHATEAU PERIHELION', ('GRAND CRU, GRAND CREW', 'NOTES OF COOLANT AND CHERRY', 'THE 2391 WAS A MISTAKE. A LOUD ONE')),
    (u_sun, 2.4, 1.1, 1.2, 'SUNFLOWERS', ('THEY DO NOT KNOW WHICH WAY TO LOOK EITHER', 'THE NEAREST SUN IS A LAMP', 'SMILE BACK. IT IS POLITE')), (u_chilli, 2.4, .9, 1.15, 'CHILLI REACTOR', ('SECOND HOTTEST ROOM ABOARD', 'DO NOT TOUCH YOUR EYES', 'MARCO CRIED HERE')),
    (u_coffee, 2.4, .9, 1.2, 'COFFEE: VITAL SYSTEM', ('IN CASE OF FIRE, SAVE THIS FIRST', 'DECAF IS MUTINY', 'THE SHIP RUNS ON THIS. THE REACTOR HELPS')), (u_meadow, 2.4, 1.6, 1.1, 'BEE MEADOW', ('THE BEES ARE CREW. SALUTE', 'NO PICKING. THEY COUNT', 'BUZZ IF YOU NEED HELP')))
def deal(plan):
    rs = [r for r in plan if r['type'] == 'Crop hall']; n = {k: 0 for k in range(14)}; low = (4, 5, 6, 7); last = []
    for r in sorted(rs, key=lambda r: r['height']):                                                          # the four low halls under the pond get what stays low
        k = min(low if r['height'] < 3 else range(14), key=lambda k: (n[k], (k*5+int(r['id'][4:])*3) % 14)); PLACE[r['id']] = (k, n[k] % 3); n[k] += 1
    for i, r in enumerate(r for r in plan if r['type'] == 'Harvest room'): PLACE[r['id']] = (99, i % 3)
def tint(r): return (.66, .70, .64)
def floor(r):
    q = [V((*c, r.z)) for c in list(r.poly.exterior.coords)[:-1]]
    for f in tessellate_polygon([q]): f = [q[i] for i in f]; r.s.face(f if (f[1]-f[0]).cross(f[2]-f[0]).z > 0 else f[::-1], FLOOR, (.62, .64, .60))
def panels(r, w, u0, u1, H):
    k = PLACE[r.id][0]; c = shade(F_[k % 14], .9) if k < 99 else (.30, .42, .50); w(u0, u1, 0, .16, INKW, PAINT); w(u0, u1, .16, 1.0, (.54, .58, .54), SKIN); w(u0, u1, 1.0, 1.10, c, PAINT); w(u0, u1, 1.10, H, None, SKIN)
UNITS = {}                                                                               # units are modelled a few times and stand in the halls many times: build_shells.py hangs the same mesh under every place in r.kids
def stand(r, fn, k, j, o, t, n):
    v = 9 if k == 4 and j == 2 else j % (6 if k == 99 else 4); key = f'{fn.__name__[2:]}{v}{"" if WALLH > 3 else "l"}'
    if key not in UNITS: p, c = proto('Unit_'+key), proto('c'); fn(p, c, random.Random(key), v); UNITS[key] = (p, c)
    m = M.Translation((0, 0, r.z)) @ axes(o, t, n); c = UNITS[key][1]; r.kids.append((key, m)); b = len(r.c.v); r.c.v += [m @ q for q in c.v]; r.c.f += [[b+i for i in f] for f in c.f]; r.c.m += c.m; r.c.c += c.c; r.c.s += c.s
def fit(r):
    global WALLH
    k, i = PLACE[r.id]; g = random.Random(r.id); d = r.door; WALLH = r.r['height']; n0 = len(r.s.f); A = r.poly.area
    for e in r.edges:                                                                    # every door keeps its way free, some halls have two
        for q in e['cut']: m = e['a']+e['t']*(q[0]+q[1])/2; r.used.append(Polygon([tuple(m+e['t']*x+e['n']*y) for x, y in ((-.9, -.1), (.9, -.1), (.9, 1.3), (-.9, 1.3))]))
    if k == 99: fn, w, dd, aisle, big, small = u_pack, 2.4, .95, 1.4, 'HARVEST ROOM', ('WASH, WEIGH, WONDER', 'UGLY CARROTS TASTE THE SAME', 'ONE IN TEN GOES TO THE PACKER. OFFICIALLY')
    else: fn, w, dd, aisle, big, small = KIND[k]
    m = r.rows(w, dd, aisle, lambda o, t, n, j: stand(r, fn, k, j, o, t, n)); fruit_ = F_[k % 14] if k < 99 else (.62, .42, .20)
    wall(r, 2.05, .8, tank, g); wall(r, 1.7, .16, tools, g); wall(r, 1.5, .62, crates, g, fruit_, corner=True); hang(r, .5, lambda s, c, z: hose(s, c, g))
    if k == 9: wall(r, 1.6, .92, cask, g)
    if k in (13, 10, 8): wall(r, .7, .6, hive, g, corner=True)
    if k == 99: [wall(r, 1.5, .62, crates, g, F_[(i*4+q*3+1) % 14], corner=q % 2) for q in range(4)]
    if A > 90: (k in (2, 3, 4, 7, 10) and mid(r, .7, .6, scarecrow, g, ('NEW HERE', 'DAY 4,112', 'HELP')[i], clear=.42, far=30)) or mid(r, .8, .75, rover, g, clear=.42, far=30)
    hang(r, 2.3, plaque, big, small[i], shade(FERNW, .8), z=1.8, wide=2.2) or hang(r, 1.55, plaque, big, small[i], shade(FERNW, .8), z=1.75)
    return 'crop', k, m, sum(len(f)-2 for f in r.s.f[n0:])
