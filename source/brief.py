"""Briefing room: a small theatre with stepped seats and a stage at one end, a planning table with a landscape on it at the other.
Room space as in mess.py, x from -9.45 to 9.45. Settings: A the big briefing, B plan B to plan Z, C practising on the toys."""
import cabin, pods
from mess import *
from lounge import extrude, book, pillow, cloth
from gym import tube
from mach import label
from stores import lob, torus, duck, bear, cup, gnome
from office import sheet, D2
from medbay import bottle
from pilot import sign, star, mini, plane
from officer import cap, obox, OAKS
from lab import easel
HX = 9.45; WINX = [1.6*(i-3.5) for i in range(8)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
OCHRE = (.66, .37, .075); PETR = (.03, .16, .19); CHAR = (.05, .05, .056); IVO = (.84, .79, .68); REDD = (.62, .06, .035); BRASS = (.56, .37, .11); WOOD = (.40, .21, .085); PAPER = (.86, .84, .76); SKYB = (.36, .55, .62); NAVY = (.025, .045, .12); LEAF = (.13, .34, .10); PINK_ = (.80, .34, .36); SUN = (.86, .52, .06); STL = (.46, .47, .48); BOARD = (.05, .13, .10); CORK = (.50, .31, .16)
COLOUR = {'w': [1, .88, .70], 'n': [1, .95, .88], 'b': [.62, .82, 1]}
TIER = ((-5.4, -4.2, .18), (-4.2, -3.0, .36), (-3.0, -1.75, .54)); ROWS_ = ((-5.86, 0), (-4.66, .18), (-3.46, .36), (-2.24, .54)); SEATY = [-1.39+.62*i for i in range(6)]; STAGE = -7.45
TAB = (4.75, .30); TA, TB, TH = 1.72, 1.02, .86; PROJ = (-1.28, .18); PLANET = (4.75, .30, 2.36)

def hgt(x, y):
    """height of the landscape on the table, x and y from its middle"""
    g = lambda a, b, r, h: h*math.exp(-((x-a)**2+(y-b)**2)/(r*r)); d = math.hypot(x-.62, y+.28); e = min(1, (TA-.10-abs(x))/.16, (TB-.10-abs(y))/.16)
    return max(.010, .035+(g(-1.0, .42, .30, .30)+g(-.62, .56, .22, .20)+g(-1.25, .10, .22, .15)+g(.95, .55, .30, .12)+.13*math.exp(-((d-.30)/.085)**2)-.05*math.exp(-(d/.20)**2)-g(-.35, -.42, .34, .075)+.010*math.sin(9*x)*math.cos(8*y))*max(0, e))

# ================================================================== ROOM
def room(s, col):
    s.fine = (.9, 1.3); shell(s, col, HX, None, OCHRE, CHAR, (CLOTH, CHAR), SKIN); windows(s, col, HX, WINX, OCHRE, CHAR, SKIN)
    ceiling(s, HX, 0, [-6.4, 1.6, 8.2], range(-2, 3), [-8.0, -4.8, -1.6, 1.6, 4.75, 8.0], (IVO, IVO, CHAR), (PAINT, (.16, .15, .15)), ((-1.88, .07, REDD), (-1.72, .04, IVO), (1.86, .07, SUN)), SKIN)
    carpet(s); trim(s); stage(s, col); tiers(s, col); projector(s, col); table(s, col); pinboard(s); corridor_side(s, col); window_side(s, col)
def carpet(s):
    """rings round the planning table, stripes from the door"""
    x, y = TAB
    for i, (r, c) in enumerate(((2.62, SUN), (2.52, CHAR), (2.40, REDD), (2.20, CHAR), (2.08, IVO), (2.03, PETR))):
        P = [(x+(r+.55)*math.copysign(abs(math.cos(t))**.75, math.cos(t)), y+(r-.10)*math.copysign(abs(math.sin(t))**.75, math.sin(t))) for t in [2*math.pi*q/72 for q in range(72)]]; s.face([(a, max(WALL_Y+.01, min(Y1-.01, b)), .004+.0012*i) for a, b in P], CLOTH, c)
    for i, c in enumerate((SUN, REDD, IVO)): quad(s, -.52+.12*i, WALL_Y, -.45+.12*i, 2.86, .0035, CLOTH, c)
def trim(s):
    # dado of upright slats, dark, with a red line above
    def slats(P, f, L):
        f = V(f); n = f.cross(UP); P = V(P); obox(s, P+UP*.5, f, UP, n, L/2, .50, .010, PAINT, CHAR); obox(s, P+UP*1.02, f, UP, n, L/2, .022, .034, PAINT, REDD); m = max(1, round(L/.12)); [obox(s, P+f*(-L/2+(i+.5)*L/m)+UP*.53+n*.010, f, UP, n, .032, .46, .018, PAINT, shade(WOOD, .85+.3*((i*7) % 3)/2)) for i in range(m)]
    slats(((-1.40-.72)/2, WALL_Y, 0), F_N, .68); slats(((HX-.05+.72)/2, WALL_Y, 0), F_N, HX-.77); slats(((HX-.05-1.70)/2, Y1, 0), F_S, HX+1.65); slats((HX-.05, 0, 0), F_W, 5.84)

# ------------------------------------------------------------------ stage
def stage(s, col):
    x0, x1 = -HX+.05, STAGE; h = .18; cbox(col, (x0, WALL_Y, 0), (x1, Y1, h)); n = 24; w = (Y1-WALL_Y)/n; k = random.Random(3)
    [s.face([(x0, WALL_Y+i*w, h), (x1+.03, WALL_Y+i*w, h), (x1+.03, WALL_Y+(i+1)*w-.004, h), (x0, WALL_Y+(i+1)*w-.004, h)], PAINT, shade(k.choice(OAKS), 1.15)) for i in range(n)]; box(s, (x1-.02, (WALL_Y+Y1)/2, h/2-.003), (.06, Y1-WALL_Y, h), PAINT, CHAR); box(s, (x1+.018, (WALL_Y+Y1)/2, h-.02), (.03, Y1-WALL_Y, .035), PAINT, BRASS)
    for y in [-2.4+.6*i for i in range(9)]: cyl(s, (x1-.12, y, h), (x1-.12, y, h+.03), .05, .045, 12, PAINT, BRASS); lob(s, (x1-.13, y, h+.045), (.03, .038, .03), BAY, OFF, 8, 5)
    # the big screen between curtains
    X = -HX+.05; box(s, (X+.02, 0, 1.76), (.04, 4.42, 2.38), PAINT, CHAR, .01); display(s, 'mission', (X+.04, 0, 1.77), F_E, UP, 4.10, 2.05, 24, .04)
    for e in (-1, 1):
        for q, (L, c) in enumerate(((.62, REDD), (.30, shade(REDD, .8)))):
            y0 = e*2.90; f = lambda u, v: V((X+.15+.10*q+.045*math.sin(u*(34 if q == 0 else 18))*(.5+.5*v), y0-e*u*L*(1-.42*math.sin(math.pi*min(1, v*1.25))**2), 2.96-(2.76)*v)); g = f if e < 0 else (lambda u, v: f(1-u, v)); cloth(s, g, 40 if q == 0 else 22, 12, c, .01)
        tube(s, [(X+.36, e*2.90, 1.10), (X+.34, e*2.64, 1.02), (X+.12, e*2.56, 1.06)], .022, BRASS, 8)
    f = lambda u, v: V((X+.33+.035*math.sin(u*90), lerp(-2.90, 2.90, u), 2.99-(.17+.10*abs(math.sin(u*math.pi*5)))*v)); cloth(s, f, 120, 3, shade(REDD, 1.1), .01); [lob(s, (X+.35, -2.90+1.16*i, 2.80), (.03, .03, .05), PAINT, BRASS, 8, 5) for i in range(1, 5)]
    # lectern with a star, a lamp and a glass of water
    x, y, z = -7.95, 1.95, h; cbox(col, (x-.26, y-.32, 0), (x+.26, y+.32, 1.3)); s.mat(M.Translation((x, y, z)) @ M.Rotation(-.25, 4, 'Z')); extrude(s, [(-.20, -.26, .03), (.20, -.26, .03), (.20, .26, .03), (-.20, .26, .03)], (0, 0, .05), PAINT, CHAR); box(s, (.02, 0, .56), (.30, .44, .98), PAINT, WOOD, .02); box(s, (.175, 0, .60), (.014, .36, .76), PAINT, shade(WOOD, 1.5), .006); star(s, (.1835, 0, .70), NORTH, .13, BRASS); text(s, 'LISTEN', .070, (.183, 0, .42), NORTH, UP, PAINT, IVO, 1)
    obox(s, V((0, 0, 1.09)), V((.94, 0, .34)).normalized(), NORTH, V((-.34, 0, .94)).normalized(), .24, .30, .03, PAINT, WOOD, .006, bottom=True); tube(s, [(.20, .22, 1.16), (.24, .22, 1.42), (.10, .16, 1.52)], .010, BRASS, 7); bell(s, (.11, .165, 1.54), (.04, .14, 1.47), .018, .055, 14, PAINT, BRASS); lob(s, (.05, .144, 1.485), (.022,)*3, BAY, OFF, 8, 5); tube(s, [(.20, -.10, 1.16), (.10, -.05, 1.36)], .007, CHAR, 6); lob(s, (.09, -.045, 1.38), (.022, .022, .03), PAINT, STL, 9, 5); s.mat(M())
    x, y = -8.55, -2.32; cbox(col, (x-.25, y-.25, 0), (x+.25, y+.25, 1.9)); cyl(s, (x, y, h), (x, y, h+.05), .20, .16, 22, PAINT, BRASS); cyl(s, (x, y, h+.05), (x, y, 2.55), .018, None, 10, PAINT, BRASS); lob(s, (x, y, 2.59), (.045, .045, .05), PAINT, BRASS, 12, 6); f = lambda u, v: V((x+.03+.05*math.sin(u*9)*(.3+.7*v)+.10*u, y+.02+.46*u*(1-.55*v), 2.45-1.15*v-.30*u*(1-.5*v))); cloth(s, f, 20, 12, PETR, .008)
def tiers(s, col):
    y0, y1 = WALL_Y, Y1
    for i, (a, b, h) in enumerate(TIER):
        cbox(col, (a, y0, 0), (b, y1, h)); s.face([(a, y0, h), (b, y0, h), (b, y1, h), (a, y1, h)], CLOTH, PETR); s.face([(a, y0, h-.18), (a, y0, h), (a, y1, h), (a, y1, h-.18)], PAINT, CHAR); box(s, (a+.015, (y0+y1)/2, h+.001), (.05, y1-y0, .016), PAINT, SUN); box(s, (a-.004, (y0+y1)/2, h-.035), (.012, y1-y0, .014), BAY)
        text(s, 'DCBA'[3-i-1], .16, (a+.22, -2.35, h+.004), NORTH, WEST, CLOTH, IVO, 2)
    b, h = -1.75, .54; box(s, (b-.02, (y0+y1)/2, h/2), (.05, y1-y0, h-.004), PAINT, CHAR); cbox(col, (b, y0, 0), (-1.38, -1.74, .27)); box(s, ((b-1.38)/2+.005, (y0-1.74)/2, .135), (-1.38-b, -1.74-y0, .27), PAINT, CHAR); quad(s, b+.01, y0, -1.385, -1.745, .2715, CLOTH, PETR); box(s, (-1.39, (y0-1.74)/2, .268), (.03, -1.74-y0-.01, .012), PAINT, SUN)
    # back rail with a slatted panel; nobody falls off the back row
    cbox(col, (b-.07, -1.72, h), (b, y1, 1.50)); box(s, (b-.04, (y1-1.72)/2, .80), (.05, y1+1.72, 1.20), PAINT, WOOD, .008); box(s, (b-.04, (y1-1.72)/2, 1.43), (.09, y1+1.72, .06), PAINT, CHAR, .01); [box(s, (b-.010, -1.62+.16*i, .79), (.016, .07, 1.08), PAINT, shade(WOOD, 1.4 if i % 2 else 1.15)) for i in range(28)]
    sign(s, (b+.002, .55, 1.20), NORTH, 1.15, .20, [('SIT DOWN. IT IS ABOUT TO START', .055, 0, CHAR)], SUN)
    tube(s, [(-1.46, -1.74, .27), (-1.46, -1.74, 1.18), (-2.0, -1.74, 1.45)], .020, BRASS, 9)
    for j, (x, z) in enumerate(ROWS_):
        cbox(col, (x-.30, -1.72, z), (x+.33, 2.03, z+.92))
        for i, y in enumerate(SEATY): seat(s, x, y, z, (i+j) % 5 == 3, 'ABCD'[j]+str(i+1))
        for y in [SEATY[0]-.31+.62*i for i in range(7)]: box(s, (x+.02, y, z+.31), (.40, .045, .62), PAINT, CHAR, .01); box(s, (x-.02, y, z+.635), (.42, .065, .035), PAINT, WOOD, .012)
        disc(s, (x-.02, -1.7265, z+.40), EAST, UP, .085, PAINT, SUN, 18); text(s, 'ABCD'[j], .11, (x-.02, -1.7285, z+.40), F_S, UP, PAINT, CHAR, 1)
def seat(s, x, y, z, up, n):
    """folding seat that faces the stage"""
    s.mat(M.Translation((x, y, z)) @ M.Rotation(math.pi/2, 4, 'Z')); c = REDD
    if up: box(s, (0, -.10, .58), (.52, .10, .40), CLOTH, shade(c, 1.1), .035); box(s, (0, -.045, .58), (.46, .012, .34), PAINT, CHAR)
    else: box(s, (0, .03, .42), (.52, .46, .11), CLOTH, shade(c, 1.1), .035); box(s, (0, .03, .355), (.46, .40, .03), PAINT, CHAR)
    old = s.M; s.mat(old @ M.Translation((0, -.24, .70)) @ M.Rotation(.14, 4, 'X')); box(s, (0, 0, 0), (.54, .10, .56), CLOTH, c, .035); box(s, (0, -.055, 0), (.50, .014, .50), PAINT, WOOD, .004); box(s, (0, .0, .23), (.40, .115, .12), CLOTH, shade(c, 1.35), .03); box(s, (0, -.064, .17), (.12, .006, .06), PAINT, BRASS); text(s, n, .040, (0, -.0675, .17), EAST, UP, PAINT, CHAR, 1); s.mat(M())
def projector(s, col):
    """film projector behind the back row; its reels are moving parts"""
    x, y = PROJ; cbox(col, (x-.24, y-.22, 0), (x+.30, y+.22, 1.75)); [cyl(s, (x+a*.20, y+b*.16, 0), (x+a*.10, y+b*.08, 1.28), .016, None, 8, PAINT, STL) for a in (-1, 1) for b in (-1, 1)]; box(s, (x, y, .45), (.34, .26, .02), PAINT, STL); box(s, (x, y, 1.29), (.44, .30, .03), PAINT, CHAR, .006); box(s, (x+.02, y, 1.45), (.36, .20, .28), PAINT, SUN, .02); box(s, (x+.02, y-.103, 1.44), (.26, .008, .18), PAINT, CHAR); [cyl(s, (x-.05+.09*i, y-.107, 1.44), (x-.05+.09*i, y-.125, 1.44), .024, None, 12, PAINT, IVO) for i in range(3)]
    cyl(s, (x-.16, y, 1.50), (x-.25, y, 1.50), .055, None, 18, PAINT, STL); cyl(s, (x-.25, y, 1.50), (x-.31, y, 1.50), .045, None, 18, PAINT, CHAR); disc(s, (x-.3105, y, 1.50), SOUTH, UP, .036, BAY, OFF, 16); [box(s, (x+.22, y-.06+.03*i, 1.52), (.012, .012, .12), PAINT, CHAR) for i in range(5)]
    for d in ((-.17, .16), (.19, .14)): tube(s, [(x+.02, y+.115, 1.55), (x+d[0], y+.115, 1.60+d[1])], .014, STL, 7)
    [cyl(s, (x-.05+.03*i, y, .46+.045*i), (x-.05+.03*i, y, .50+.045*i), .11, None, 22, PAINT, (STL, REDD, PETR, IVO)[i]) for i in range(4)]; label(s, (x+.02, y-.152, 1.285), F_S, .40, 'DO NOT TOUCH, DAVE', IVO, CHAR, .028)

# ------------------------------------------------------------------ planning table
def table(s, col):
    x, y = TAB; cbox(col, (x-TA, y-TB, 0), (x+TA, y+TB, TH+.05)); box(s, (x, y, .06), (2*TA-.6, 2*TB-.6, .12), PAINT, CHAR, .02); box(s, (x, y, .42), (2*TA-.36, 2*TB-.36, .62), PAINT, WOOD, .03); n = 5
    for e in (-1, 1): [(box(s, (x-1.24+.62*i, y+e*(TB-.176), .44), (.56, .016, .48), PAINT, shade(WOOD, 1.45), .008), box(s, (x-1.24+.62*i, y+e*(TB-.160), .58), (.16, .024, .025), PAINT, BRASS)) for i in range(n)]
    box(s, (x, y, TH-.07), (2*TA, 2*TB, .10), PAINT, CHAR, .02); z = TH-.02
    for e in (-1, 1): box(s, (x, y+e*(TB-.045), z+.025), (2*TA, .09, .07), PAINT, WOOD, .012); box(s, (x+e*(TA-.045), y, z+.025), (.09, 2*TB-.18, .068), PAINT, WOOD, .012)
    # landscape, coloured by height
    nx, ny = 40, 24; P = lambda i, j: (lambda a, b: V((x+a, y+b, z+hgt(a, b))))(-TA+.09+(2*TA-.18)*i/nx, -TB+.09+(2*TB-.18)*j/ny); k = random.Random(9)
    for i in range(nx):
        for j in range(ny):
            q = [P(i, j), P(i+1, j), P(i+1, j+1), P(i, j+1)]; h = sum(p.z for p in q)/4-z; c = (.60, .36, .15) if h < .06 else (.42, .36, .12) if h < .11 else (.34, .24, .14) if h < .22 else IVO; c = shade(c, k.uniform(.9, 1.1)); [s.face(t, PAINT, c) for t in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))]
    P = [V((x-.35+.30*(1+.18*math.sin(3*t+1))*math.cos(t), y-.42+.20*(1+.15*math.sin(2*t))*math.sin(t), z+.022)) for t in [2*math.pi*i/26 for i in range(26)]]; s.face(P, PAINT, (.10, .34, .44))
    G = lambda a, b, h=0.: V((x+a, y+b, z+hgt(a, b)+h))
    # trees, houses, two bases, the route in red, a cross, fighters on sticks
    for _ in range(46):
        a, b = k.uniform(-1.5, 1.5), k.uniform(-.8, .8)
        if hgt(a, b) > .17 or math.hypot(a+.35, (b+.42)*1.4) < .36 or math.hypot(a-.62, b+.28) < .42 or abs(b-.12*math.sin(3*a)) < .09: continue
        p = G(a, b, -.005); cyl(s, p, p+UP*.075, .024, .001, 7, PAINT, shade(LEAF, k.uniform(.7, 1.3)))
    R = [(-1.42, -.62), (-1.0, -.10), (-.55, .10), (-.05, .02), (.10, .35), (.45, .45), (.62, -.02), (.62, -.24)]
    for a, b in zip(R, R[1:]):
        L = math.hypot(b[0]-a[0], b[1]-a[1]); m = max(2, int(L/.075))
        for i in range(m): p = G(lerp(a[0], b[0], (i+.25)/m), lerp(a[1], b[1], (i+.25)/m), .006); q = G(lerp(a[0], b[0], (i+.80)/m), lerp(a[1], b[1], (i+.80)/m), .006); d = (q-p).normalized(); obox(s, (p+q)/2, d, UP.cross(d).normalized(), d.cross(UP.cross(d).normalized()), (q-p).length/2, .008, .005, PAINT, REDD)
    p = G(.62, -.28, .012); [obox(s, p, D2(t), D2(t+math.pi/2), UP, .10, .020, .008, PAINT, REDD) for t in (.785, -.785)]
    for a, b, c in ((-1.42, -.62, PETR), (-1.28, -.70, PETR), (-1.46, -.76, SUN)): p = G(a, b); lob(s, p, (.06, .06, .05), PAINT, IVO, 12, 6); cyl(s, p+UP*.04, p+UP*.16, .003, None, 5, PAINT, CHAR); s.face([p+UP*.16, p+UP*.11, p+UP*.135+EAST*.07], PAINT, c); s.face([p+UP*.16, p+UP*.135+EAST*.07, p+UP*.11], PAINT, c)
    for a, b, h, c in ((-.70, .02, .32, IVO), (-.92, -.14, .28, IVO), (-.82, .20, .37, SUN)): p = G(a, b); cyl(s, p, p+UP*h, .004, None, 6, PAINT, STL); cyl(s, p, p+UP*.008, .03, None, 12, PAINT, CHAR); mini(s, p+UP*(h+.03), .11, c, -math.pi/2+.3+math.pi, (0, 0), False)
    for a, b, h, t in ((-1.0, .42, .10, 'BIG HILL'), (.62, -.60, .05, 'HOLE'), (-.35, -.76, .04, 'WET'), (1.22, .62, .06, 'BEES')): p = G(a, b); cyl(s, p, p+UP*(h+.02), .003, None, 5, PAINT, CHAR); w = .034*len(t)*.72+.03; box(s, p+UP*(h+.04), (w, .006, .055), PAINT, PAPER); text(s, t, .034, p+UP*(h+.04)+SOUTH*.0035, F_S, UP, PAINT, CHAR, 1); text(s, t, .034, p+UP*(h+.04)+NORTH*.0035, F_N, UP, PAINT, CHAR, 1)
    # long pushers in a rack at the end, name on the side
    [box(s, (x+TA+.03, y+d, .70), (.06, .03, .06), PAINT, BRASS, .006) for d in (-.45, .45)]; [(cyl(s, (x+TA+.045, y-.66, .62+.05*i), (x+TA+.045, y+.72, .62+.05*i), .010, None, 8, PAINT, OAKS[i]), box(s, (x+TA+.045, y+.73, .62+.05*i), (.022, .03, .16), PAINT, (REDD, SUN, SKYB)[i], .005)) for i in range(3)]
    label(s, (x, y-TB-.004, TH-.068), F_S, 1.35, 'WHERE WE ARE GOING. NOT TO SCALE. NOT TO LICK', BRASS, CHAR, .038)
    # ring the planet hangs from
    a, b, c = PLANET; cyl(s, (a, b, 3.27), (a, b, 3.32), .14, .16, 22, PAINT, BRASS); [(lob(s, (a+e*1.05, b, 2.16), (.045, .045, .045), BAY, OFF, 10, 6), bell(s, (a+e*1.05, b, 2.34), (a+e*1.05, b, 2.14), .045, .21, 24, PAINT, REDD, IVO), cyl(s, (a+e*1.05, b, 2.34), (a+e*1.05, b, 3.3), .007, None, 6, PAINT, CHAR)) for e in (-1, 1)]

# ------------------------------------------------------------------ who ate the sandwich
def face_(s, o, f, w, c, hair, kind=0):
    f = V(f); n = f.cross(UP); o = V(o); disc(s, o+UP*-w*.55+n*.0004, f, UP, w*.36, PAINT, PETR if kind != 2 else IVO, 16, 0, math.pi); disc(s, o+n*.0008, f, UP, w*.25, PAINT, c, 16); disc(s, o+UP*w*.06+n*.0012, f, UP, w*.255, PAINT, hair, 16, .35, math.pi-.35)
    [disc(s, o+f*e*w*.09+UP*w*.0+n*.0018, f, UP, w*.03, PAINT, CHAR, 7) for e in (-1, 1)]; obox(s, o+UP*-w*.12+n*.0016, f, UP, n, w*.07, w*.012, .0006, PAINT, CHAR)
    if kind == 1: [s.face([o+f*(e*w*.24)+UP*w*.12+n*.0014, o+f*(e*w*.20)+UP*w*.36+n*.0014, o+f*(e*w*.06)+UP*w*.22+n*.0014][::e], PAINT, hair) for e in (1, -1)]
def pinboard(s):
    X = HX-.052; f = V(F_W); n = f.cross(UP); C = V((X, .15, 1.80)); W_, H_ = 3.9, 1.44; box(s, C+n*.015, (.03, W_+.10, H_+.10), PAINT, WOOD, .006); box(s, C+n*.032, (.006, W_, H_), CLOTH, CORK); at = lambda a, b, d=.037: C+f*a+UP*b+n*d
    label(s, at(0, .62), f, 2.0, 'WHO ATE THE SANDWICH?', IVO, REDD, .095); hub = (0, .02); k = random.Random(4)
    obox(s, at(*hub), f, UP, n, .27, .20, .004, PAINT, PAPER); extrude(s, [at(-.17, -.08, .042), at(.17, -.08, .042), at(0, .10, .042)], n*.02, PAINT, SUN, (.70, .48, .20)); obox(s, at(0, -.035, .063), f, UP, n, .10, .010, .003, PAINT, LEAF); text(s, 'THE VICTIM', .035, at(0, -.15, .042), f, UP, PAINT, CHAR, 1)
    who = ((-1.50, .30, 'DAVE', (.72, .50, .38), (.30, .15, .05), 0, 'was asleep'), (-.86, -.40, 'THE CAT', (.60, .28, .08), (.45, .18, .05), 1, 'said nothing'), (1.48, .28, 'THE COOK', (.40, .23, .14), (.06, .04, .03), 2, 'cried'), (.88, -.42, 'BISCUIT', (.80, .58, .45), (.62, .34, .10), 0, 'was flying'), (-1.55, -.42, 'GERALD', (.85, .40, .55), (.85, .40, .55), 0, '8 hands'), (1.58, -.46, 'YOU?', (.55, .55, .55), (.20, .20, .20), 0, '????'))
    for a, b, t, c, h, q, w in who:
        obox(s, at(a, b), f, UP, n, .20, .25, .004, PAINT, PAPER); obox(s, at(a, b+.05, .041), f, UP, n, .17, .16, .002, PAINT, SKYB); face_(s, at(a, b+.09, .0436), f, .30, c, h, q); text(s, t, .046, at(a, b-.15, .0415), f, UP, PAINT, REDD, 1); text(s, w, .030, at(a, b-.21, .0415), f, UP, PAINT, CHAR, 1)
    for (a, b), t, c in (((-.85, .30), 'mustard?', SUN), ((.80, .32), 'crumbs on deck 6', PINK_), ((-.42, -.52), 'time: lunch', SKYB), ((.33, -.52), 'who has a plate?', SUN), ((-.42, .33), 'I only looked at it', PINK_)):
        r = k.uniform(-.08, .08); u = (f*math.cos(r)+UP*math.sin(r)); v = (UP*math.cos(r)-f*math.sin(r)); obox(s, at(a, b), u, v, n, .19, .10, .003, PAINT, c); text(s, t, .030, at(a, b, .0405), u, v, PAINT, CHAR, 1)
    pins = [(-1.50, .53), (-.86, -.17), (1.48, .51), (.88, -.19), (-1.55, -.19), (1.58, -.23), (-.85, .39), (.80, .41)]
    for a, b in pins+[(0, .20)]: lob(s, at(a, b, .055), (.014, .016, .016), PAINT, REDD, 8, 5)
    for (a, b), (c, d) in [((0, .20), p) for p in pins]+[(pins[0], pins[6]), (pins[2], pins[7]), (pins[1], pins[4]), (pins[3], pins[5])]: cyl(s, at(a, b, .066), at(c, d, .066), .0035, None, 5, PAINT, REDD, False)

# ------------------------------------------------------------------ corridor side: coffee, chart drawers, clocks, screens
def corridor_side(s, col):
    for i, (n, h, m) in enumerate((('SHIP', 8, 50), ('HOME', 3, 15), ('LUNCH', 12, 0), ('LATE', 8, 57), ('DAVE', 6, 31))): clock(s, 1.55+.62*i, 2.38, n, h, m)
    a, b, Y = 1.25, 3.45, WALL_Y; d = .56; solid(s, col, (a, Y, .0), (b, Y+d, .90), PAINT, CHAR, .015); box(s, ((a+b)/2, Y+d/2+.01, .92), (b-a+.05, d+.05, .04), PAINT, IVO, .01); [(box(s, (a+.275+.55*i, Y+d+.008, .47), (.51, .016, .76), PAINT, (PETR, SUN, REDD, PETR)[i], .008), box(s, (a+.275+.55*i, Y+d+.022, .76), (.16, .016, .022), PAINT, BRASS)) for i in range(4)]
    z = .94; x = a+.45; box(s, (x, Y+.24, z+.26), (.46, .36, .52), PAINT, REDD, .03); box(s, (x, Y+.425, z+.18), (.32, .012, .24), PAINT, CHAR); box(s, (x, Y+.43, z+.045), (.36, .16, .03), PAINT, STL, .006); cyl(s, (x, Y+.44, z+.30), (x, Y+.44, z+.24), .035, .022, 12, PAINT, STL); cabin.mug(s, x, Y+.44, z+.062, IVO); keys(s, (x, Y+.42, z+.42), F_N, UP, .24, .09, 4, 2, .5); label(s, (x, Y+.421, z+.49), F_N, .30, 'COFFEE', IVO, CHAR, .038); cyl(s, (x, Y+.22, z+.52), (x, Y+.22, z+.68), .10, .13, 18, GLASS, OFF, False); cyl(s, (x, Y+.22, z+.525), (x, Y+.22, z+.62), .098, .115, 18, PAINT, (.10, .05, .02))
    [cyl(s, (x+.42+.11*(i % 4), Y+.14+.12*(i//4), z), (x+.42+.11*(i % 4), Y+.14+.12*(i//4), z+.10+.02*(i % 3)), .036, .042, 12, PAINT, (IVO, SUN, SKYB, PINK_)[i % 4]) for i in range(8)]; cyl(s, (b-.36, Y+.28, z), (b-.36, Y+.28, z+.02), .19, .20, 26, PAINT, IVO); [torus(s, (b-.36+.10*math.cos(t), Y+.28+.10*math.sin(t), z+.045), EAST, NORTH, .042, .024, c, 14, 6) for t, c in ((0, PINK_), (1.57, (.35, .16, .06)), (3.14, SUN), (4.71, (.35, .16, .06)))]
    sign(s, ((a+b)/2+.35, Y+.012, 1.62), F_N, .80, .36, [('ONE DOUGHNUT EACH', .060, .08, REDD), ('Dave: that means one', .046, -.06, CHAR)], IVO)
    # flat drawers for charts, rolled charts in a tub, prize shelf
    a, b = 4.05, 5.75; d = .62; solid(s, col, (a, Y, 0), (b, Y+d, .98), PAINT, WOOD, .015); [(box(s, ((a+b)/2, Y+d+.006, .13+.135*i), (b-a-.06, .012, .118), PAINT, shade(WOOD, 1.5), .005), [cyl(s, ((a+b)/2+e*.52, Y+d+.012, .13+.135*i), ((a+b)/2+e*.52, Y+d+.034, .13+.135*i), .016, None, 9, PAINT, BRASS) for e in (-1, 1)], label(s, ((a+b)/2, Y+d+.0125, .13+.135*i), F_N, .48, ('SPACE', 'MORE SPACE', 'EVEN MORE', 'LEFT BIT', 'HERE', 'PIES')[i], IVO, CHAR, .038)) for i in range(6)]
    globe_(s, a+.38, Y+.30, .98); [cyl(s, (b-.55+.09*i, Y+.14, 1.025), (b-.35+.02*i, Y+.52, 1.025+.0*i), .04, None, 14, PAINT, c) for i, c in enumerate((PAPER, SKYB))]; cyl(s, (6.05, Y+.24, 0), (6.05, Y+.24, .52), .17, .19, 22, PAINT, PETR); cbox(col, (5.85, Y, 0), (6.25, Y+.44, .6)); cyl(s, (6.05, Y+.24, .50), (6.05, Y+.24, .505), .17, None, 18, PAINT, CHAR); [cyl(s, (6.05+.09*math.cos(t), Y+.24+.09*math.sin(t), .40), (6.05+.15*math.cos(t), Y+.24+.12*math.sin(t), .92+.06*i), .030, None, 12, PAINT, c) for i, (t, c) in enumerate(((0, PAPER), (1.3, SKYB), (2.5, PAPER), (3.8, SUN), (5.0, PAPER)))]
    display(s, 'theplan', (5.10, Y, 1.86), F_N, UP, .78, .78, 8, .03); display(s, 'questions', (7.55, Y, 1.86), F_N, UP, .78, .78, 8, .03); display(s, 'life', (6.33, Y, 1.86), F_N, UP, .78, .78, 8, .03)
    a, b = 6.65, 8.60; box(s, ((a+b)/2, Y+.16, 1.10), (b-a, .32, .04), PAINT, WOOD, .008); cbox(col, (a, Y, .9), (b, Y+.32, 1.4)); [box(s, (x, Y+.12, 1.02), (.03, .22, .14), PAINT, BRASS) for x in (a+.2, b-.2)]; [cup(s, a+.22+.30*i, Y+.16, 1.12, .1*i, h) for i, h in enumerate((.26, .18, .32, .20))]; [mini(s, (a+1.42+.30*i, Y+.16, 1.24), .14, c, .5, (0, 0), False) for i, c in enumerate((SUN, SKYB))]; label(s, ((a+b)/2, Y+.322, 1.10), F_N, .90, 'MISSIONS WE CAME BACK FROM', BRASS, CHAR, .030)
def globe_(s, x, y, z): cyl(s, (x, y, z), (x, y, z+.03), .11, .09, 18, PAINT, BRASS); cyl(s, (x, y, z+.03), (x, y, z+.10), .012, None, 8, PAINT, BRASS); lob(s, (x, y, z+.26), (.15, .15, .15), PAINT, SKYB, 22, 12); [lob(s, (x+.075*math.cos(t), y+.075*math.sin(t), z+.26+h), (.085, .085, .07), PAINT, LEAF, 10, 6) for t, h in ((.3, .05), (2.2, -.03), (4.0, .04))]; torus(s, (x, y, z+.26), EAST, V((0, .3, .95)).normalized(), .175, .008, BRASS, 28, 5)
def window_side(s, col):
    # long low cabinet under the windows with things on it; bench at the far end
    a, b, y0 = .05, 2.35, 2.50; solid(s, col, (a, y0, 0), (b, Y1, .62), PAINT, WOOD, .015); box(s, ((a+b)/2, (y0+Y1)/2, .635), (b-a+.04, Y1-y0+.03, .035), PAINT, CHAR, .008); [box(s, (a+.29+.575*i, y0-.006, .32), (.53, .014, .50), PAINT, (OCHRE, PETR, REDD, OCHRE)[i], .008) for i in range(4)]
    k = random.Random(6); cabin.plant(s, .30, 2.72, .652, .42, k); cabin.plant(s, 2.12, 2.72, .652, .30, k); [box(s, (.75+.10*i, 2.72, .652+.12), (.085, .22, .24+.02*(i % 2)), PAINT, c, .004) for i, c in enumerate((REDD, SUN, PETR, IVO, REDD, PETR))]
    a, b = 7.05, 9.05; solid(s, col, (a, 2.40, 0), (b, Y1, .40), PAINT, WOOD, .015); [box(s, (a+.335+.665*i, 2.65, .455), (.65, .53, .12), CLOTH, (PETR, REDD, PETR)[i], .04) for i in range(3)]; pillow(s, 8.72, 2.74, .51, -.15, SUN, .20); pillow(s, 7.40, 2.74, .51, .2, IVO, .19)
    sign(s, (0, Y1-.006, 2.02), F_S, .46, .60, [('IN CASE', .056, .20, CHAR), ('OF PANIC', .066, .10, REDD), ('PANIC', .056, -.02, CHAR), ('QUIETLY', .056, -.11, CHAR), ('AT THE BACK', .044, -.21, CHAR)], IVO)
    display(s, 'comms', (3.20, Y1, 1.92), F_S, UP, .42, .42, 5, .02); display(s, 'log', (-3.20, Y1, 1.92), F_S, UP, .42, .42, 5, .02)

# ================================================================== PARTS THAT MOVE
def planet(s):
    """hangs over the table; origin in the middle"""
    cyl(s, (0, 0, .30), (0, 0, .94), .008, None, 7, PAINT, BRASS); lob(s, (0, 0, 0), (.32, .32, .32), PAINT, (.62, .30, .12), 32, 18)
    for z, w, c in ((.17, .030, SUN), (.06, .045, IVO), (-.07, .030, REDD), (-.18, .035, SUN)):
        r = lambda q: math.sqrt(max(0, .3225**2-q*q)); cyl(s, (0, 0, z-w/2), (0, 0, z+w/2), r(z-w/2)+.001, r(z+w/2)+.001, 32, PAINT, c, False)
    u, v = V((math.cos(.35), 0, math.sin(.35))), NORTH; old = s.M; n = 48
    for r0, r1, c in ((.42, .50, IVO), (.515, .57, BRASS)):
        for i in range(n):
            t, q = 2*math.pi*i/n, 2*math.pi*(i+1)/n; P = lambda r, a: u*r*math.cos(a)+v*r*math.sin(a); f = [P(r0, t), P(r1, t), P(r1, q), P(r0, q)]; m = u.cross(v); s.face([p+m*.002 for p in f], PAINT, c); s.face([p-m*.002 for p in f][::-1], PAINT, shade(c, .8))
def moon(s): cyl(s, (0, 0, .001), (0, 0, .012), .05, None, 14, PAINT, BRASS); tube(s, [(0, 0, .006), (.72, 0, .006), (.74, 0, -.10)], .006, BRASS, 6); lob(s, (.74, 0, -.17), (.075, .075, .075), PAINT, (.60, .58, .54), 14, 8)
def reel(s):
    """film reel, flat in the room's x-z plane"""
    for y in (-.022, .022):
        for i in range(24): t, q = 2*math.pi*i/24, 2*math.pi*(i+1)/24; P = lambda r, a, d: V((r*math.cos(a), y+d, r*math.sin(a))); [s.face([P(.125, t, d), P(.155, t, d), P(.155, q, d), P(.125, q, d)][::k], PAINT, STL) for d, k in ((-.003, 1), (.003, -1))]
        for i in range(3): d = V((math.cos(i*2.094), 0, math.sin(i*2.094))); obox(s, d*.08+NORTH*(y-.003), d, d.cross(NORTH), d.cross(d.cross(NORTH)), .055, .020, .006, PAINT, STL, bottom=True)
    cyl(s, (0, -.020, 0), (0, .020, 0), .105, None, 26, PAINT, (.10, .05, .03)); cyl(s, (0, -.035, 0), (0, .035, 0), .028, None, 12, PAINT, BRASS)
def bird(s):
    """drinking bird; origin at the pivot"""
    cyl(s, (0, 0, -.075), (0, 0, .085), .007, None, 8, PAINT, SKYB); lob(s, (0, 0, -.085), (.030, .030, .034), PAINT, REDD, 12, 7); lob(s, (0, 0, .095), (.022, .022, .022), PAINT, REDD, 10, 6); cyl(s, (.015, 0, .095), (.052, 0, .088), .007, .001, 7, PAINT, SUN); cyl(s, (0, 0, .113), (0, 0, .117), .028, None, 14, PAINT, CHAR); cyl(s, (0, 0, .117), (0, 0, .15), .018, None, 14, PAINT, CHAR); [lob(s, (.014, e*.013, .100), (.004,)*3, PAINT, IVO, 6, 4) for e in (-1, 1)]; cyl(s, (0, -.022, 0), (0, .022, 0), .003, None, 5, PAINT, BRASS)
SPIN = [('Spin_Y_2_Planet', planet, PLANET), ('Spin_Y_5_Moon', moon, (PLANET[0], PLANET[1], 2.90)), ('Spin_Z_22_ReelFront', reel, (PROJ[0]-.15, PROJ[1]+.02+.02, 1.80)), ('Spin_Z_22_ReelBack', reel, (PROJ[0]+.21, PROJ[1]+.02+.02, 1.78)), ('Swing_Z_21_55_DrinkingBird', bird, (4.52, WALL_Y+.33, 1.165)), ('Spin_Z_1_SecondHand', pods.hand, (1.55, WALL_Y+.056, 2.38))]

# ================================================================== SETTINGS
def birdstand(s): [cyl(s, (4.52, WALL_Y+.33+e*.024, .982), (4.52, WALL_Y+.33+e*.024, 1.17), .005, None, 6, PAINT, BRASS) for e in (-1, 1)]; cyl(s, (4.52, WALL_Y+.33, .982), (4.52, WALL_Y+.33, .990), .05, None, 14, PAINT, BRASS); cyl(s, (4.66, WALL_Y+.33, .982), (4.66, WALL_Y+.33, 1.10), .034, .038, 14, GLASS, OFF, False); cyl(s, (4.66, WALL_Y+.33, .984), (4.66, WALL_Y+.33, 1.07), .031, .035, 14, PAINT, SKYB)
def flip(s, x, y, a, lines, c=PAPER, z=0., w=.74, h=.96):
    """flip chart that faces -y before turning; lines are (text, size, x, height, colour)"""
    s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z')); [cyl(s, (e*.34, .02, 0), (e*.26, .06, 1.88), .014, None, 7, PAINT, STL) for e in (-1, 1)]; cyl(s, (0, .60, 0), (0, .09, 1.80), .014, None, 7, PAINT, STL); box(s, (0, .035, 1.32), (w+.06, .02, h+.10), PAINT, CHAR); box(s, (0, .014, 1.30), (w, .020, h), PAINT, c); box(s, (0, .010, 1.32+h/2), (w+.04, .034, .05), PAINT, STL, .005); box(s, (0, .0, .80), (w, .09, .02), PAINT, STL); [text(s, t, q, (b, .0030, 1.30+d), F_S, UP, PAINT, k, 1) for t, q, b, d, k in lines]; s.mat(M())
def ball(s, x, y, z, k): r = k.uniform(.04, .065); lob(s, (x, y, z+r*.9), (r, r*k.uniform(.8, 1.1), r*.9), PAINT, shade(PAPER, k.uniform(.85, 1.05)), 6, 4)
def setting(s, kind):
    k = random.Random('brief'+kind); x, y = TAB; birdstand(s); Z = lambda j: ROWS_[j][1]+.476; sx = lambda j: ROWS_[j][0]-.03; free = lambda i, j: (i+j) % 5 != 3; tz = TH+.055
    if kind == 'A':
        # about to start: a pad and a pencil on every seat, caps, coats, the plan
        for j in range(4):
            for i in range(6):
                if not free(i, j): continue
                a, b = sx(j), SEATY[i]; box(s, (a, b, Z(j)+.006), (.20, .15, .012), PAINT, (PETR, SUN, IVO)[(i*2+j) % 3]); quad(s, a-.09, b-.065, a+.09, b+.065, Z(j)+.0125, PAINT, PAPER); cyl(s, (a-.05, b-.09, Z(j)+.02), (a+.08, b-.07, Z(j)+.02), .004, None, 5, PAINT, REDD)
        cap(s, sx(0), SEATY[0], Z(0)+.02, -1.4, NAVY); cap(s, sx(1), SEATY[4], Z(1)+.02, -1.7, IVO); cap(s, sx(2), SEATY[2], Z(2)+.02, -1.2, NAVY); cat(s, sx(3)+.02, SEATY[5], Z(3)-.004) if free(5, 3) else cat(s, sx(3)+.02, SEATY[4], Z(3)-.004)
        flip(s, -8.05, -1.75, math.pi/2-.25, [('THE PLAN', .115, 0, .34, REDD), ('1. Go there', .070, 0, .17, CHAR), ('2. Look at it', .070, 0, .05, CHAR), ('3. Come home', .070, 0, -.07, CHAR), ('4. Pie', .070, 0, -.19, CHAR), ('Any questions? No.', .050, 0, -.36, PETR)], z=.18)
        cabin.mug(s, x+TA-.045, y-.80, tz-.012, SUN); cabin.mug(s, x-.9, y-TB+.045, tz-.012, SKYB); cyl(s, (x-.35, y-TB+.05, tz+.0), (x+.55, y-TB+.12, tz+.012), .009, None, 8, PAINT, WOOD); lob(s, (x+.56, y-TB+.121, tz+.013), (.014,)*3, PAINT, REDD, 8, 5)
        book(s, 7.95, 2.58, .518, .3, PETR); book(s, 1.55, 2.70, .652, -.2, REDD)
    elif kind == 'B':
        # nothing worked. Twenty-five plans later
        P = [((-8.05, -1.75, math.pi/2-.25, .18), 'PLAN B', ('Go round it', 'It moved'), 1), ((-8.35, .55, math.pi/2, .18), 'PLAN F', ('Ask nicely', 'It said no'), 1), ((-.95, 2.15, .15, 0), 'PLAN K', ('Big net', 'Need bigger net'), 1), ((1.55, .95, -.45, 0), 'PLAN Q', ('Hide', 'Still hiding'), 0), ((7.60, 1.35, -1.05, 0), 'PLAN W', ('Send Dave', 'Lost Dave'), 1), ((7.75, -1.15, -1.9, 0), 'PLAN Z', ('Have a nap', 'Good plan'), 0)]
        for (a, b, r, z), t, (l1, l2), bad in P:
            flip(s, a, b, r, [(t, .130, 0, .32, REDD if bad else LEAF), (l1, .075, 0, .10, CHAR), (l2, .062, 0, -.28, PETR)], z=z)
            if bad: s.mat(M.Translation((a, b, z)) @ M.Rotation(r, 4, 'Z')); [obox(s, V((0, .0015, 1.32)), V((math.cos(q), 0, math.sin(q))), V((-math.sin(q), 0, math.cos(q))), SOUTH, .36, .014, .001, PAINT, REDD) for q in (.75, -.75)]; s.mat(M())
        # paper balls, a bin that is full, pizza boxes, cups, notes on red string across the room
        for _ in range(70):
            a, b = k.uniform(-7.2, 9.0), k.uniform(-2.6, 2.6)
            if -6.3 < a < -1.3 or abs(a-x) < TA+.15 and abs(b-y) < TB+.15 or a > 6.9 and b > 2.2 or abs(a) < 2.5 and b > 2.3 or b < -2.2 and a > 1: continue
            ball(s, a, b, .006, k)
        [ball(s, k.uniform(a+.1, b-.1), k.uniform(-2.8, -1.9), z+.004, k) for a, b, z in TIER for _ in range(5)]; [ball(s, sx(j)+k.uniform(-.1, .1), SEATY[i]+k.uniform(-.1, .1), Z(j)-.004, k) for i in range(6) for j in range(4) if free(i, j) and k.random() < .45]
        a, b = -.35, 2.45; cyl(s, (a, b, .005), (a, b, .36), .14, .18, 20, PAINT, STL); [ball(s, a+k.uniform(-.11, .11), b+k.uniform(-.11, .11), .33+.02*q, k) for q in range(9)]; torus(s, (a, b, .36), EAST, NORTH, .18, .008, CHAR, 20, 4)
        for i, (a, b, z, r) in enumerate(((8.05, 2.62, .518, .15), (8.03, 2.60, .570, .35), (8.06, 2.63, .622, -.1))): turned(s, a, b, r, z); box(s, (0, 0, .024), (.42, .42, .046), PAINT, shade(IVO, .95), .004); i == 2 and (text(s, 'PIZZA', .09, (0, .02, .0475), EAST, NORTH, PAINT, REDD, 1), text(s, 'THE 9TH', .040, (0, -.10, .0475), EAST, NORTH, PAINT, CHAR, 1)); s.mat(M())
        L = [(9.30, .15, 2.42), (6.2, 1.5, 2.74), (3.2, -1.2, 2.72), (.4, 1.4, 2.76), (-1.9, -.6, 2.74), (-5.2, .9, 2.74), (-8.9, -.9, 2.86)]; n = 0
        for p, q in zip(L, L[1:]):
            p, q = V(p), V(q); R = [p.lerp(q, i/10)-UP*.22*math.sin(math.pi*i/10) for i in range(11)]; tube(s, R, .004, REDD, 5); d = V(((q-p).x, (q-p).y, 0)).normalized(); d = d if d.x > 0 else -d; m = d.cross(UP)
            for i in (2, 5, 8): o = R[i]-UP*.085; c = (PAPER, SUN, PINK_, SKYB)[n % 4]; obox(s, o-m*.002, d, UP, m, .085, .075, .004, PAINT, c, bottom=True); t = ('NO', '???', 'WHY', 'PIE', 'NO', 'MAYBE')[n % 6]; text(s, t, .050, o+m*.0026, d, UP, PAINT, REDD, 1); text(s, t, .050, o-m*.0030, -d, UP, PAINT, REDD, 1); n += 1
        cat(s, x+.98, y+.45, TH+.09); [sheet(s, x-TA+.0+.3*i, y-TB+.045, tz-.011, .2*i, PAPER, .07, .04, 2) for i in range(1, 9, 2)]; [cyl(s, (a, b, z), (a, b, z+.10), .032, .040, 12, PAINT, IVO) for a, b, z in ((x+1.2, y-TB+.045, tz-.012), (x+.9, y+TB-.045, tz-.012), (-7.7, .3, .18), (7.32, 2.55, .518))]
    else:
        # the captain practises the speech on people who will not laugh
        n = 0
        for j in range(4):
            for i in range(6):
                if not free(i, j): continue
                a, b, z = sx(j)+.02, SEATY[i], Z(j)-.004; q = (i*3+j*5) % 7; r = -math.pi/2+k.uniform(-.2, .2)
                if q in (0, 3, 5): bear(s, a, b, z, r, ((.46, .25, .10), (.70, .55, .38), (.20, .13, .09), (.55, .20, .18))[(i+j) % 4], 1.15+.25*(q == 3))
                elif q == 1: duck(s, a, b, z, r, 1.7)
                elif q == 2: gnome(s, a, b, z, r)
                elif q == 4: rabbit(s, a, b, z, r, (.80, .74, .66) if j % 2 else SKYB)
                else: robot_(s, a, b, z, r)
        # one is asleep, one has a question, one is late, one is on guard
        a, b = sx(0)+.02, SEATY[1]; cyl(s, (a, b+.14, Z(0)), (a, b+.17, Z(0)+.62), .008, None, 6, PAINT, WOOD); f = V(SOUTH); o = V((a, b+.17, Z(0)+.70)); obox(s, o, f, UP, WEST, .17, .09, .008, PAINT, SUN, bottom=True); text(s, 'WHY?', .085, o+WEST*.0085, f, UP, PAINT, CHAR, 1)
        bear(s, -.95, -1.55, .004, -math.pi/2-.3, (.70, .55, .38), 1.6); turned(s, -.62, -1.35, .3); box(s, (0, 0, .09), (.22, .10, .16), PAINT, WOOD, .015); tube(s, [(-.05, 0, .17), (-.05, 0, .21), (.05, 0, .21), (.05, 0, .17)], .007, BRASS, 6); s.mat(M())
        # on stage: cap on the lectern, cue cards, cardboard ship on a stick, box marked applause
        flip(s, -8.05, -1.75, math.pi/2-.25, [('MY SPEECH', .105, 0, .34, REDD), ('Hello', .075, 0, .18, CHAR), ('Brave crew', .075, 0, .06, CHAR), ('(wait for clapping)', .046, 0, -.05, PETR), ('Joke about soup', .062, 0, -.17, CHAR), ('(wait for laughing)', .046, 0, -.28, PETR), ('Keep waiting', .046, 0, -.37, PETR)], z=.18)
        turned(s, -8.35, .55, 1.4, .18); box(s, (0, 0, .15), (.46, .34, .30), PAINT, CARDB, .006); box(s, (0, -.05, .302), (.20, .10, .004), PAINT, CHAR); text(s, 'APPLAUSE', .060, (0, -.1715, .17), F_S, UP, PAINT, REDD, 1); text(s, 'press here', .040, (0, -.1715, .09), F_S, UP, PAINT, CHAR, 1); cyl(s, (0, -.05, .30), (0, -.05, .335), .045, .042, 16, PAINT, REDD); s.mat(M())
        [sheet(s, -8.22+.15*q, 1.05-.14*q, .184+.001*q, .5*q-1.2, PAPER, .055, .08, 3) for q in range(5)]; mini(s, (-7.75, -.55, .30), .20, SUN, .6, (0, 0))
        # tiny teddies' picnic on the planning table, cat as the monster
        cat(s, x+.62, y-.26, TH+.045); [bear(s, x+a, y+b, TH-.02+hgt(a, b), r, c, .55) for a, b, r, c in ((-.10, .30, 2.6, (.46, .25, .10)), (.12, .50, 2.2, (.70, .55, .38)), (-.30, .16, 2.9, (.55, .20, .18)))]; duck(s, x-.35, y-.42, TH+.004, .8, .7); duck(s, x-.20, y-.48, TH+.004, 1.2, .5)
CARDB = (.50, .33, .17)
def rabbit(s, x, y, z, a, c):
    turned(s, x, y, a, z); q = lambda o, e, cc=c: lob(s, o, e, CLOTH, cc, 9, 6); q((0, 0, .11), (.085, .078, .11)); q((0, -.01, .28), (.072, .068, .066)); [q((e*.032, .01, .42), (.022, .014, .095)) for e in (-1, 1)]; [lob(s, (e*.032, -.004, .42), (.012, .006, .070), CLOTH, PINK_, 7, 4) for e in (-1, 1)]; [q((e*.055, -.09, .035), (.035, .060, .032)) for e in (-1, 1)]; [q((e*.085, -.03, .17), (.026, .030, .060)) for e in (-1, 1)]; [lob(s, (e*.028, -.070, .295), (.008,)*3, PAINT, CHAR, 6, 4) for e in (-1, 1)]; lob(s, (0, -.078, .272), (.010, .007, .007), PAINT, PINK_, 6, 4); box(s, (0, -.072, .245), (.018, .006, .020), PAINT, IVO); s.mat(M())
def robot_(s, x, y, z, a):
    turned(s, x, y, a, z); box(s, (0, 0, .15), (.18, .13, .20), PAINT, SKYB, .01); box(s, (0, 0, .32), (.14, .12, .11), PAINT, STL, .01); [lob(s, (e*.034, -.062, .335), (.017, .010, .017), FLAME, OFF, 8, 5) for e in (-1, 1)]; box(s, (0, -.062, .292), (.07, .006, .012), PAINT, CHAR); cyl(s, (0, 0, .375), (0, 0, .43), .004, None, 5, PAINT, CHAR); lob(s, (0, 0, .44), (.013,)*3, EMBER, OFF, 7, 4); [(cyl(s, (e*.09, 0, .21), (e*.125, -.03, .11), .018, None, 8, PAINT, STL), box(s, (e*.05, -.05, .03), (.06, .16, .06), PAINT, CHAR, .008)) for e in (-1, 1)]; [box(s, (-.045+.045*i, -.067, .19), (.028, .006, .028), PAINT, (REDD, SUN, LEAF)[i]) for i in range(3)]; s.mat(M())
LAMPS = [((-8.0, 0, 2.70), .75, 6, 'n'), ((-4.6, 0, 2.80), .95, 7, 'w'), ((-.6, -.2, 2.75), .80, 7, 'w'), ((2.9, .2, 2.70), .70, 6, 'w'), ((4.75, .3, 1.95), .50, 5, 'w'), ((7.6, 0, 2.75), .95, 7, 'w'), ((-7.6, 0, 1.6), .22, 4, 'b')]
VIEWS = {'door': ((.2, -2.4, 1.7), (-6.0, 1.2, 1.3), 11, 0), 'back': ((-2.3, -2.35, 2.2), (-8.6, .6, 1.2), 12, 0), 'stage': ((-7.9, -.8, 1.85), (-2.6, .5, .9), 12, 0), 'plan': ((1.0, -1.1, 1.7), (6.0, .6, 1.1), 12, 0), 'land': ((4.2, -1.3, 1.65), (4.9, .5, .85), 14, 0), 'pin': ((7.1, .1, 1.7), (9.4, .15, 1.75), 11, 0), 'coffee': ((3.2, -.95, 1.7), (3.4, -3, 1.35), 11, 0), 'charts': ((6.9, -.9, 1.7), (6.2, -3, 1.4), 12, 0), 'proj': ((.1, 1.1, 1.7), (-1.5, .0, 1.4), 14, 0),
         'zed': ((.6, -2.2, 1.7), (6.6, 1.0, 1.4), 11, 1), 'zed2': ((-2.4, -2.4, 2.2), (-8.4, .4, 1.2), 12, 1), 'toys': ((-7.7, .9, 1.9), (-3.4, .0, .8), 13, 2), 'toys2': ((-6.6, -2.1, 1.3), (-4.9, .5, .8), 13, 2), 'speech': ((-5.0, -2.35, 1.9), (-8.6, .8, 1.0), 13, 2), 'picnic': ((4.4, -1.35, 1.6), (4.9, .3, .95), 16, 2)}
