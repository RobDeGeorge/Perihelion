"""First aid, aft: the reactor housing's own small sick room, so nobody has to be carried to the medbay in the tower. Two beds behind curtains, a wall of kits to grab on the way out,
a treatment couch, stretchers on hooks, an emergency shower, a table where kits are filled again and two chairs for giving blood.
Room space as in mess.py, x from -11.85 to 11.85. Settings: A quiet day, B first aid class, C blood day."""
import mess, cabin, stores
from mess import *
from medbay import ward_bed, sink, cross, limb, castor, bottle, blanket, gurney, clip, slippers, lamp, specimen
from lounge import cloth, extrude, book, pillow
from gym import tube
from mach import label, hazard, radio
from stores import lob, can, torus, duck, tag
from office import swivel
HX = 11.85; WINX = [1.6*i for i in range(-3, 4)]; WALL_Y = -HY+.06; Y1 = HY-.08; BLINDS = True; shutter = cabin.shutter
CREAMW = (.82, .78, .66); LEAF = (.10, .32, .20); SUN = (.86, .56, .08); TOM = (.68, .09, .05); SKYB = (.24, .46, .62); WHITEF = (.86, .87, .84); STEELF = (.42, .45, .47); CASEF = (.10, .12, .12); PAPER = (.84, .81, .70); WOODF = (.52, .33, .16); SKINC = (.72, .50, .36); TILE = (.62, .74, .72)
COLOUR = {'w': [1, .90, .74], 'n': [.96, .98, 1], 'a': [1, .62, .30]}
W = lambda x, z, d=0.: V((x, WALL_Y+d, z)); BEDS = (-9.6, -6.4); COUCH = (-1.9, 1.62); TABLE = (4.6, 1.15); CHAIRS = ((8.0, 1.45), (10.2, 1.45)); SHOWER = (10.75, -2.05)

def room(s, col):
    s.fine = (.8, 1.2); shell(s, col, HX, None, CREAMW, LEAF, (FLOOR, (.72, .74, .70)), SKIN); windows(s, col, HX, WINX, CREAMW, WHITEF, SKIN)
    ceiling(s, HX, 10, [-9.6, -4.8, 4.8, 9.6], range(-3, 4), [-9.6, -6.4, -3.2, 0, 3.2, 6.4, 9.6], ((.72, .70, .62), LEAF, LEAF), (MECH, (.34, .36, .34)), ((-1.88, .08, WHITEF), (-1.66, .045, SKYB), (1.72, .10, (.50, .53, .52)), (1.50, .045, SUN)), SKIN)
    for a, b, y, d in ((-HX+.05, -.75, WALL_Y, 1), (.75, HX-.05, WALL_Y, 1), (-HX+.05, HX-.05, Y1, -1)): box(s, ((a+b)/2, y+d*.008, .52), (b-a, .016, 1.04), PAINT, LEAF); box(s, ((a+b)/2, y+d*.012, 1.07), (b-a, .024, .05), PAINT, SUN)
    for k in (-1, 1): box(s, (k*(HX-.058), 0, .52), (.016, 2*HY-.2, 1.04), PAINT, LEAF); box(s, (k*(HX-.062), 0, 1.07), (.024, 2*HY-.2, .05), PAINT, SUN)
    paint(s); [ward_bed(s, col, x, i) for i, x in enumerate(BEDS)]; curtain(s); kits(s, col); sink(s, col); couch(s, col); stretchers(s, col); table(s, col); chairs(s, col); shower(s, col); end(s, col); clock(s, 1.55, 2.66, 'SHIP TIME', 10, 25)
def paint(s):
    z = .005; quad(s, -10.9, -1.42, 9.3, -1.36, z, PAINT, SUN); quad(s, -10.9, .30, 9.3, .36, z, PAINT, SUN); text(s, 'KEEP THIS LANE FREE FOR FEET FIRST', .20, (3.6, -.53, z), EAST, NORTH, PAINT, SUN, 1); cross(s, (0, -.53, z), EAST, NORTH, .42, LEAF)
    for i in range(6): x = -1.6-i*1.25; y = -.53+(.13 if i % 2 else -.13); r = .13; disc(s, (x, y, z), EAST*1.5, NORTH*.8, r, PAINT, TOM, 14); [disc(s, (x-.24, y+q*.045, z), EAST, NORTH, .022, PAINT, TOM, 8) for q in (-2, -1, 0, 1, 2)]      # one foot at a time: hopping
def curtain(s):
    for x, a, b in ((-8.0, 1.30, 2.85), (-4.75, 1.95, 2.85)):
        cyl(s, (x, .62, 2.42), (x, Y1, 2.42), .016, None, 8, PAINT, STEEL); [cyl(s, (x, y, 2.42), (x, y, 3.3 if y < 2.05 else CEIL), .010, None, 6, PAINT, STEEL) for y in (.70, 1.9)]
        surf(s, lambda u, v: V((x+.045*math.sin(u*(b-a)*34)*(1-.25*v), a+(b-a)*u, 2.38-1.98*v)), 60, 1, CLOTH, SUN, True); [cyl(s, (x, a+(b-a)*(k+.5)/8, 2.37), (x, a+(b-a)*(k+.5)/8, 2.44), .022, None, 8, PAINT, WHT) for k in range(8)]

def kit(s, x, y, z, a=0., c=TOM, w=.36, h=.25, d=.17, t='', open_=False):
    """first aid box standing on z, front to -y"""
    s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'))
    if open_:
        box(s, (0, 0, .055), (w, d*1.5, .11), PAINT, c, .012); box(s, (0, -.0, .112), (w-.03, d*1.5-.03, .004), PAINT, CASEF); s.mat(s.M @ M.Translation((0, d*.75, .11)) @ M.Rotation(-1.75, 4, 'X')); box(s, (0, -d*.75, .04), (w, d*1.5, .08), PAINT, c, .012); s.mat(M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'))
        for q in range(4): cyl(s, (-w*.36+q*w*.24, -d*.35, .135), (-w*.36+q*w*.24, d*.05, .135), .030, None, 12, CLOTH, (WHT, SKINC, WHT, SUN)[q])
        box(s, (0, d*.45, .13), (w*.7, .06, .035), PAINT, SKYB)
    else:
        box(s, (0, 0, h/2), (w, d, h), PAINT, c, .025); box(s, (0, 0, h*.62), (w+.004, d+.004, .010), PAINT, shade(c, .5)); cross(s, (0, -d/2-.001, h*.40), EAST, UP, .055, WHT); tube(s, [(-.07, 0, h), (-.06, 0, h+.035), (.06, 0, h+.035), (.07, 0, h)], .010, CASEF, 7); [box(s, (e*w*.32, -d/2-.006, h*.62), (.035, .014, .05), PAINT, STEEL) for e in (-1, 1)]
        t and text(s, t, .032, (0, -d/2-.0015, h*.82), EAST, UP, PAINT, WHT, 1)
    s.mat(M())
def kits(s, col):
    """shelves of ready kits on the corridor wall: take one, run, bring it back"""
    a, b, d = -11.2, -5.55, .42; y = WALL_Y; cbox(col, (a, y, 0), (b, y+d, 2.35)); n = 6; w = (b-a)/n; m = (a+b)/2
    box(s, (m, y+.015, 1.2), (b-a, .03, 2.3), PAINT, WHITEF); [box(s, (a+i*w, y+d/2, 1.18), (.03, d, 2.32), PAINT, WHITEF, .004) for i in range(n+1)]; [box(s, (m, y+d/2, z), (b-a, d, .035), PAINT, WHITEF, .004) for z in (.10, .66, 1.12, 1.58, 2.04, 2.34)]; box(s, (m, y+d-.03, 2.315), (b-a-.1, .03, .012), WHITE); k = random.Random(6); q = 0
    for j, z in enumerate((.678, 1.138, 1.598)):
        for i in range(n):
            for e in (-1, 1):
                x = a+(i+.5)*w+e*w*.24; q += 1
                if (i, j, e) in ((2, 1, 1), (4, 0, -1)): text(s, 'OUT', .07, (x, y+.032, z+.20), F_N, UP, PAINT, TOM, 1); continue
                kit(s, x, y+.22+k.uniform(-.02, .03), z, math.pi+k.uniform(-.07, .07), (TOM, LEAF, SUN)[j], t=f'KIT {q}')
        [text(s, t, .038, (a+(i+.5)*w, y+d+.001, z-.0305), F_N, UP, PAINT, BLK, 1) for i, t in enumerate((('HEADS', 'HANDS', 'KNEES', 'KNEES', 'BACKS', 'PRIDE'), ('BURNS', 'BURNS', 'HOT PIPES', 'COLD PIPES', 'SOLDER', 'SOUP'), ('EYES', 'EARS', 'NOSES', 'TEETH', 'TOES', 'OTHER'))[j])]
    s.mat(M.Translation((a, y, .118))); [(s.mat(M.Translation((a+(i+.5)*w, y+.03, .118)) @ M.Rotation(math.pi, 4, 'Z') @ M.Translation((0, -.36, 0))), f(s, w-.08, .34, .48, k)) for i, f in enumerate((stores.on(stores.rolls, (WHT, SKINC)), stores.on(stores.folded, (WHITEF, SKYB)), stores.pillows, stores.on(stores.cartons, ('PLASTER', 'MORE PLASTER')), stores.on(stores.folded, (TOM, SUN)), stores.on(stores.rolls, (WHT, SUN))))]; s.mat(M())
    [(s.mat(M.Translation((a+(i+.5)*w, y+.02, 2.058))), box(s, (0, .19, .11), (w-.12, .30, .21), PAINT, (WOODF, SKYB)[i % 2], .01), text(s, t, .05, (0, .3415, .11), F_N, UP, PAINT, WHT, 1)) for i, t in enumerate(('SPLINTS', 'SLINGS', 'CRUTCHES, S', 'CRUTCHES, L', 'CONES', 'LOLLIPOPS'))]; s.mat(M()); label(s, W(m, 2.56, .02), F_N, 4.6, 'GRAB ONE.  RUN.  BRING IT BACK.  WALK', SUN, BLK, .10)
def couch(s, col):
    x, y = COUCH; cbox(col, (x-1.0, y-.38, 0), (x+1.0, y+.38, .75)); box(s, (x, y, .06), (1.2, .52, .12), PAINT, CASEF, .02); solid(s, None, (x-.35, y-.20, .12), (x+.35, y+.20, .52), PAINT, WHITEF, .03); box(s, (x, y, .56), (1.96, .68, .08), PAINT, WHITEF, .02)
    box(s, (x+.28, y, .665), (1.36, .66, .13), CLOTH, SKYB, .04); d = V((-math.cos(.62), 0, math.sin(.62))); obox(s, V((x-.42, y, .64))+d*.36-UP*.05, d, NORTH, NORTH.cross(d), .38, .33, .13, CLOTH, SKYB, .04); lob(s, V((x-.42, y, .66))+d*.55+UP*.12, (.12, .22, .07), CLOTH, WHT, 14, 7); quad(s, x-.35, y-.24, x+.95, y+.24, .7325, PAINT, WHT)      # paper from the roll
    cyl(s, (x+1.02, y-.26, .60), (x+1.02, y+.26, .60), .07, None, 16, PAINT, WHT); lamp(s, x+.25, y-.05, 2.35, .30, (x+.75, y+.2, 3.3)); label(s, (x, y-.345, .56), F_S, 1.5, 'THIS WILL ONLY HURT A LOT', SUN, BLK, .055)
    a = x+1.45; b = 2.52; solid(s, col, (a-.32, b-.24, .06), (a+.32, b+.24, .90), PAINT, WHITEF, .015); [(box(s, (a, b-.25, z), (.58, .02, .22), PAINT, (LEAF, SUN, TOM)[i], .005), box(s, (a, b-.268, z+.05), (.18, .018, .018), PAINT, STEEL)) for i, z in enumerate((.22, .48, .74))]; box(s, (a, b, .915), (.68, .52, .03), PAINT, STEELF, .01); [text(s, t, .045, (a, b-.2605, z-.04), F_S, UP, PAINT, WHT, 1) for t, z in (('NEEDLES', .74), ('BIGGER NEEDLES', .48), ('STICKERS', .22))]; kit(s, a-.12, b, .93, .1, open_=True); [bottle(s, a+.17+q*.06, b+.12, .93, .16, .024, c) for q, c in enumerate(((.45, .20, .05), SKYB))]
    swivel(s, col, x-.15, y-.72, 2.9, LEAF)
def stretchers(s, col):
    """five stretchers on end against the corridor wall"""
    y = WALL_Y; cbox(col, (1.95, y, 0), (5.75, y+.30, 2.3)); box(s, (3.85, y+.03, 2.12), (3.7, .06, .10), PAINT, WOODF, .01); box(s, (3.85, y+.03, .42), (3.7, .06, .10), PAINT, WOODF, .01)
    for i, c in enumerate((TOM, SUN, TOM, SUN, SKYB)):
        x = 2.35+i*.74
        if i == 3: [obox(s, V((x+p, y+.0225, 1.24+q)), EAST, UP, NORTH, w/2, h/2, .003, PAINT, WHT) for p, q, w, h in ((-.27, 0, .012, 1.9), (.27, 0, .012, 1.9), (0, .95, .54, .012), (0, -.95, .54, .012))]; text(s, 'IN USE', .10, (x, y+.026, 1.35), F_N, UP, PAINT, WHT, 1); text(s, 'AS A TABLE', .07, (x, y+.026, 1.2), F_N, UP, PAINT, WHT, 1); continue
        for e in (-1, 1): cyl(s, (x+e*.25, y+.13, .08), (x+e*.25, y+.13, 2.22), .019, None, 10, PAINT, STEEL); [cyl(s, (x+e*.25, y+.13, z0), (x+e*.25, y+.13, z1), .026, None, 10, PAINT, CASEF) for z0, z1 in ((.06, .24), (2.06, 2.24))]
        box(s, (x, y+.13, 1.15), (.50, .022, 1.64), CLOTH, c, .006); [box(s, (x, y+.145, z), (.52, .012, .05), CLOTH, CASEF) for z in (.62, 1.15, 1.68)]; [box(s, (x, y+.153, z), (.07, .014, .06), PAINT, STEEL) for z in (.62, 1.15, 1.68)]; [box(s, (x+e*.25, y+.07, 2.12), (.05, .10, .03), PAINT, STEEL) for e in (-1, 1)]; text(s, str(i+1), .16, (x, y+.1415, 1.42), F_N, UP, PAINT, WHT, 2)
    label(s, W(3.85, 2.52, .02), F_N, 3.6, 'LIFT WITH THE KNEES.  YOURS, NOT THEIRS', PAPER, BLK, .085)
def table(s, col):
    """high table where kits are filled again, drawers with everything that goes into one"""
    x, y = TABLE; w, d = 2.7, .95; cbox(col, (x-w/2, y-d/2, 0), (x+w/2, y+d/2, .95)); box(s, (x, y, .47), (w-.16, d-.14, .86), PAINT, LEAF, .02); box(s, (x, y, .925), (w, d, .05), PAINT, WOODF, .012); T = ('PLASTERS', 'BANDAGES', 'SCISSORS', 'NOT SCISSORS', 'GLOVES', 'TAPE', 'FOIL', 'WHISTLES', 'TEA')
    for i in range(9): X = x-w/2+.26+i % 3*.735+.37; Z = (.75, .49, .23)[i//3]; box(s, (X, y-d/2+.06, Z), (.70, .02, .23), PAINT, CREAMW, .005); box(s, (X, y-d/2+.035, Z+.05), (.18, .03, .02), PAINT, STEEL); text(s, T[i], .05, (X, y-d/2+.0495, Z-.045), F_S, UP, PAINT, LEAF, 1)
    kit(s, x-.85, y-.05, .95, .15, SUN, open_=True); kit(s, x-.25, y+.12, .95, -.1, TOM, open_=True); [can(s, x+.32+i*.13, y+.22, .95, 1.08, .055, c, 14, True) for i, c in enumerate((SKYB, WHITEF, SUN))]; [cyl(s, (x+.35+i*.12, y-.20, .985), (x+.35+i*.12, y-.05, .985), .035, None, 14, CLOTH, (WHT, SKINC, WHT, SKINC)[i]) for i in range(4)]; clip(s, x+1.05, y-.1, .951, .3)
    for i in (-1, 1): stool(s, x+i*.75, y+.86, SUN, .66)
def chairs(s, col):
    """two reclining chairs for giving blood, with a table for biscuits between"""
    for i, (x, y) in enumerate(CHAIRS):
        cbox(col, (x-.42, y-.55, 0), (x+.42, y+1.25, .70)); box(s, (x, y+.30, .06), (.62, 1.0, .10), PAINT, CASEF, .03); solid(s, None, (x-.18, y+.1, .10), (x+.18, y+.5, .40), PAINT, STEELF, .02); box(s, (x, y+.20, .47), (.62, .66, .15), CLOTH, TOM, .05)
        for o, v, L in ((V((x, y+.50, .46)), V((0, math.cos(.9), math.sin(.9))), .42), (V((x, y-.12, .46)), V((0, -math.cos(.35), -math.sin(.35))), .27)): obox(s, o+v*L*.95-v.cross(EAST)*(-.02 if v.y > 0 else .02), EAST, v, EAST.cross(v) if v.y > 0 else v.cross(EAST), .30, L, .13, CLOTH, TOM, .04)
        lob(s, (x, y+.86, 1.10), (.20, .08, .10), CLOTH, CREAMW, 12, 6); [(cyl(s, (x+e*.38, y+.25, .10), (x+e*.38, y+.25, .66), .022, None, 8, PAINT, STEEL), box(s, (x+e*.38, y+.20, .70), (.14, .56, .07), CLOTH, CASEF, .025)) for e in (-1, 1)]
    x, y = 9.1, 1.75; cbox(col, (x-.30, y-.30, 0), (x+.30, y+.30, .62)); cyl(s, (x, y, 0), (x, y, .03), .22, None, 20, PAINT, CASEF); cyl(s, (x, y, .03), (x, y, .60), .03, None, 10, PAINT, STEEL); cyl(s, (x, y, .60), (x, y, .625), .32, None, 28, PAINT, WOODF); cyl(s, (x-.06, y+.03, .625), (x-.06, y+.03, .64), .14, None, 20, PAINT, WHT)
    [cyl(s, (x-.06+.075*math.cos(q*1.05), y+.03+.075*math.sin(q*1.05), .64+.012*(q//6)), (x-.06+.075*math.cos(q*1.05), y+.03+.075*math.sin(q*1.05), .652+.012*(q//6)), .036, None, 10, PAINT, (.62, .40, .16)) for q in range(9)]; cabin.mug(s, x+.17, y-.12, .625, SUN); tag(s, (x-.05, y-.325, .56), 'ONE PER ARM')
def shower(s, col):
    """emergency shower and eye wash in a tiled corner"""
    x, y = SHOWER; X1 = HX-.05; box(s, ((x-.72+X1)/2, WALL_Y+.72, .03), (X1-x+.72, 1.44, .06), PAINT, TILE, .01); cbox(col, (x-.72, WALL_Y, 0), (X1, WALL_Y+1.44, .06)); s.mat(M())
    for i in range(9): box(s, (x-.63+i*.20, WALL_Y+.018, 1.22), (.19, .012, 2.30), PAINT, TILE if i % 2 else shade(TILE, .9), .003)
    for i in range(7): box(s, (X1-.012, WALL_Y+.12+i*.20, 1.22), (.012, .19, 2.30), PAINT, TILE if i % 2 else shade(TILE, .9), .003)
    disc(s, (x+.05, y-.1, .062), EAST, NORTH, .16, PAINT, CASEF, 20); [disc(s, (x+.05+.09*math.cos(q), y-.1+.09*math.sin(q), .0625), EAST, NORTH, .016, PAINT, STEEL, 8) for q in range(6)]
    tube(s, [(x+.05, WALL_Y+.10, .3), (x+.05, WALL_Y+.10, 2.45), (x+.05, y-.1, 2.45), (x+.05, y-.1, 2.36)], .026, LEAF, 10); bell(s, (x+.05, y-.1, 2.38), (x+.05, y-.1, 2.26), .04, .17, 22, PAINT, SUN, WHT); cyl(s, (x-.22, y-.05, 1.98), (x-.22, y-.05, 2.44), .008, None, 6, PAINT, STEEL); [cyl(s, a, b, .012, None, 6, PAINT, SUN) for a, b in (((x-.30, y-.05, 1.86), (x-.14, y-.05, 1.86)), ((x-.30, y-.05, 1.86), (x-.22, y-.05, 1.99)), ((x-.14, y-.05, 1.86), (x-.22, y-.05, 1.99)))]
    e = X1-.34; cbox(col, (e-.2, WALL_Y+.75, 0), (X1, WALL_Y+1.2, 1.05)); cyl(s, (e, WALL_Y+.98, .06), (e, WALL_Y+.98, .92), .035, None, 12, PAINT, LEAF); bell(s, (e, WALL_Y+.98, .88), (e, WALL_Y+.98, 1.02), .06, .20, 24, PAINT, SUN, WHT); [cyl(s, (e+q*.06, WALL_Y+.98, .92), (e+q*.05, WALL_Y+.98, 1.05), .012, .018, 8, PAINT, CASEF) for q in (-1, 1)]
    text(s, 'PULL FIRST, UNDRESS LATER', .06, W(x-.02, 1.72, .026), F_N, UP, PAINT, LEAF, 1); hazard(s, x-.95, WALL_Y+.05, x-.80, WALL_Y+1.6); label(s, W(x, 2.60, .02), F_N, 1.7, 'EMERGENCY SHOWER', LEAF, WHT, .09); text(s, 'NO SINGING', .055, W(x-.02, 1.60, .026), F_N, UP, PAINT, LEAF, 1)
def end(s, col):
    # port end: beds' own screen and the picture chart; starboard end: height chart, crutches, coats
    x = -HX+.05; display(s, 'body', (x, -.55, 1.85), F_E, UP, .92, .92, 0, .03); display(s, 'vitals', (x, .85, 1.90), F_E, UP, 1.36, .68, 8, .03); label(s, (x+.002, .15, 2.62), F_E, 2.5, 'BEDS ARE FOR THE ILL.  NAPS ARE NOT AN ILLNESS', PAPER, BLK, .06)
    x = HX-.05; box(s, (x-.01, .10, 1.42), (.02, .34, 1.5), PAINT, SUN, .004); [(box(s, (x-.022, .10+(.11 if i % 5 else .07), .75+i*.05), (.004, .10 if i % 5 else .18, .006), PAINT, BLK), i % 5 or text(s, f'{75+i*5}', .05, (x-.0225, -.02, .775+i*.05), F_W, UP, PAINT, BLK, 1)) for i in range(28)]; text(s, 'TOO TALL FOR THE DUCTS', .032, (x-.0225, .10, 2.145), F_W, UP, PAINT, TOM, 1)
    y = 2.35; box(s, (x-.03, y, 1.62), (.06, .9, .08), PAINT, WOODF, .01); cbox(col, (x-.18, y-.42, 0), (x, y+.42, 1.5))
    for i in range(4): Y = y-.33+i*.22; [cyl(s, (x-.10, Y+e*.035, .62), (x-.10, Y+e*.05, 1.42), .011, None, 7, PAINT, STEEL) for e in (-1, 1)]; cyl(s, (x-.10, Y, .06), (x-.10, Y, .66), .013, None, 8, PAINT, STEEL); cyl(s, (x-.10, Y, .02), (x-.10, Y, .07), .022, None, 8, PAINT, CASEF); box(s, (x-.10, Y, 1.44), (.05, .17, .05), CLOTH, (TOM, SUN)[i//2], .015); cyl(s, (x-.10, Y-.045, 1.05), (x-.10, Y+.045, 1.05), .014, None, 7, PAINT, CASEF)
    text(s, 'CRUTCHES RACE: SUNDAYS', .06, (x-.0015, y, 1.80), F_W, UP, PAINT, LEAF, 1)
    o = W(7.35, 1.80, 0); box(s, o+NORTH*.012, (2.3, .024, 1.10), PAINT, WHITEF, .006); text(s, 'WHAT TO DO', .12, o+V((0, .0255, .42)), F_N, UP, PAINT, TOM, 2)
    for i, (n, t) in enumerate((('1', 'STOP THE MACHINE'), ('2', 'STOP THE BLEEDING'), ('3', 'STOP SHOUTING, IT IS THREE'), ('4', 'CALL 4 4 4'), ('5', 'TEA'))): q = o+V((0, .0255, .22-i*.145)); text(s, n, .10, q+WEST*-.98, F_N, UP, PAINT, SUN, 2); text(s, t, .075, q-V((.0, 0, 0)), F_N, UP, PAINT, BLK, 1)
    solid(s, col, (6.55, WALL_Y, 0), (8.15, WALL_Y+.45, .88), PAINT, WHITEF, .02); box(s, (7.35, WALL_Y+.23, .90), (1.66, .50, .04), PAINT, WOODF, .01); [(box(s, (6.95+i*.80, WALL_Y+.456, .46), (.74, .014, .72), PAINT, LEAF, .006), box(s, (6.95+i*.80+(.28 if i == 0 else -.28), WALL_Y+.475, .62), (.02, .03, .18), PAINT, STEEL)) for i in range(2)]; radio(s, 7.85, WALL_Y+.24, .92, math.pi-.2); cabin.mug(s, 7.15, WALL_Y+.30, .92, TOM); box(s, (6.82, WALL_Y+.20, 1.0), (.18, .20, .17), PAINT, CASEF, .02); text(s, 'TELEPHONE', .028, (6.82, WALL_Y+.3015, 1.03), F_N, UP, PAINT, WHT, 1)

# ================================================================== PARTS THAT MOVE
def pump(s): cyl(s, (0, 0, -.02), (0, 0, .02), .075, None, 20, PAINT, WHITEF); [box(s, (.05*math.cos(t), .05*math.sin(t), .022), (.03, .03, .006), PAINT, TOM) for t in (0, 2.09, 4.19)]
def mobile(s):
    """paper planets over the couch: something to look at while it hurts"""
    cyl(s, (0, 0, 0), (0, 0, -.30), .004, None, 5, PAINT, BLK); R = .42
    for i, (c, r) in enumerate(((SUN, .085), (SKYB, .06), (TOM, .05), (LEAF, .055), (CREAMW, .07))): t = 2*math.pi*i/5; p = V((R*math.cos(t), R*math.sin(t), -.30)); cyl(s, (0, 0, -.30), p, .005, None, 5, PAINT, WOODF); q = p-UP*(.14+.05*(i % 3)); cyl(s, p, q, .003, None, 4, PAINT, BLK); lob(s, q-UP*r, (r, r, r), PAINT, c, 14, 7); i == 4 and torus(s, q-UP*r, EAST, V((0, .95, .3)), .11, .008, SUN, 18, 4)
SPIN = [('Spin_Y_2_Mobile', mobile, (-3.05, 1.45, 3.12)), ('Spin_Y_14_Mixer', pump, (9.10, 2.62, .98))]

# ================================================================== SETTINGS
def dummy(s, x, y, a, name, c, half=True):
    """practice dummy lying on its back, head to +y"""
    s.mat(M.Translation((x, y, 0)) @ M.Rotation(a, 4, 'Z')); box(s, (0, .0, .02), (.72, 1.9 if not half else 1.1, .03), CLOTH, SKYB, .01); lob(s, (0, .02, .13), (.21, .30, .10), CLOTH, c, 14, 7); cyl(s, (0, .28, .13), (0, .37, .13), .055, None, 10, PAINT, SKINC); lob(s, (0, .47, .14), (.085, .11, .095), PAINT, SKINC, 14, 8); lob(s, (0, .53, .15), (.09, .075, .09), CLOTH, (.30, .16, .06), 12, 6); [disc(s, (e*.03, .48, .238), EAST, NORTH, .010, PAINT, BLK, 8) for e in (-1, 1)]; torus(s, (0, .425, .222), EAST, NORTH, .018, .006, TOM, 10, 4)
    [limb(s, [(e*.20, .20, .13), (e*.33, -.02, .09), (e*.30, -.26, .07)], .045, c, SKINC) for e in (-1, 1)]
    if not half: [limb(s, [(e*.09, -.22, .12), (e*.12, -.58, .12), (e*.12, -.92, .08)], .065, (.10, .14, .24), (.10, .14, .24)) for e in (-1, 1)]
    box(s, (0, .02, .232), (.16, .07, .006), PAINT, PAPER); text(s, name, .032, (0, .02, .2355), EAST, NORTH, PAINT, BLK, 1); s.mat(M())
def bag(s, x, y, z, c=(.42, .02, .02)): cyl(s, (x, y, z+.13), (x, y, z+.19), .004, None, 5, PAINT, STEEL); box(s, (x, y, z), (.13, .045, .24), PAINT, c, .02); box(s, (x, y-.0235, z+.01), (.09, .004, .10), PAINT, WHT)
def setting(s, kind):
    k = random.Random('aid'+kind)
    if kind == 'A':
        blanket(s, BEDS[0], 0, LEAF); blanket(s, BEDS[1], 1, SUN, 2); slippers(s, -5.72, .62); gurney(s, 1.15, 2.05, math.pi/2+.03); cat(s, 1.35, 2.05, .93); book(s, BEDS[1]+.1, 1.75, .70, .3, TOM); duck(s, 5.6, 1.0, .95, .5); cabin.mug(s, 5.25, 1.45, .95, SKYB); cloth(s, lambda u, v: V((10.02+.36*u, 1.30+.42*v, .56+.015*math.sin(9*u+5*v))), 8, 8, SKYB)
        box(s, (7.35, WALL_Y+.24, .935), (.24, .16, .03), PAINT, PAPER); lob(s, (-1.4, 1.62, .78), (.05, .05, .05), PAINT, SUN, 8, 5)
    elif kind == 'B':
        [dummy(s, x, y, a, n, c, h) for x, y, a, n, c, h in ((1.35, 1.15, .1, 'BRENDA', TOM, True), (2.45, 2.10, 1.5, 'BRENDA 2', LEAF, True), (7.2, .95, -.1, 'KEITH', SUN, False))]; dummy(s, -1.75, 1.62, -math.pi/2, '', TOM, True) if False else None
        x, y = 2.15, .55; [cyl(s, (x+e*.30, y, 0), (x+e*.26, y+.06, 1.75), .015, None, 8, PAINT, WOODF) for e in (-1, 1)]; cyl(s, (x, y+.45, 0), (x, y+.08, 1.65), .015, None, 8, PAINT, WOODF); box(s, (x, y, 1.25), (.86, .025, .80), PAINT, WHITEF); [text(s, t, z_, (x, y-.014, 1.25+z), F_S, UP, PAINT, c, 1) for t, z_, z, c in (('TODAY: BRENDA', .085, .28, TOM), ('SHE FELL AGAIN', .070, .13, BLK), ('NOBODY ASK HOW', .070, .01, BLK), ('PASSED: 11', .070, -.15, LEAF), ('FAINTED: 2', .070, -.27, SKYB))]
        blanket(s, BEDS[0], 0, LEAF); blanket(s, BEDS[1], 0, SUN); box(s, (4.7, .95, .965), (.30, .30, .03), PAINT, SUN, .01); [cabin.mug(s, 5.3+.14*i, 1.35, .95, c) for i, c in enumerate((TOM, SKYB, WHT))]
        # somebody practised bandages on the plant, and did not stop
        x, y = -3.95, -.2+2.35; bell(s, (x, y, 0), (x, y, .34), .13, .19, 18, PAINT, TOM, (.10, .06, .03)); cyl(s, (x, y, .30), (x, y, 1.2), .035, .025, 9, CLOTH, WHT); [torus(s, (x, y, .42+.09*i), EAST, NORTH, .034, .009, PAPER, 10, 4) for i in range(8)]
        for i in range(7): t = i*.9; d = V((math.cos(t), math.sin(t), .75)); tube(s, [V((x, y, 1.15)), V((x, y, 1.15))+d*.24, V((x, y, 1.15))+V((d.x*.45, d.y*.45, .12))], .016, WHT if i % 3 else (.12, .34, .10), 7)
    else:
        for i, (x, y) in enumerate(CHAIRS):
            q = x+.62; cyl(s, (q, 2.35, 0), (q, 2.35, .03), .16, None, 14, PAINT, CASEF); cyl(s, (q, 2.35, .03), (q, 2.35, 1.80), .013, None, 8, PAINT, STEEL); cyl(s, (q-.10, 2.35, 1.78), (q+.10, 2.35, 1.78), .008, None, 6, PAINT, STEEL); [bag(s, q+e*.08, 2.35, 1.60, (.42, .02, .02) if e < 0 or i else PAPER) for e in (-1, 1)]; tube(s, [(q-.08, 2.35, 1.48), (q-.10, 2.1, 1.0), (x+.40, 1.75, .78), (x+.36, 1.55, .75)], .006, TOM, 5)
        solid(s, None, (8.78, 2.36, .05), (9.42, Y1, .94), PAINT, WHITEF, .02); cross(s, (9.10, 2.359, .52), F_S, UP, .16, TOM); text(s, 'THE GOOD STUFF', .05, (9.10, 2.359, .80), F_S, UP, PAINT, TOM, 1)
        x, y = 6.65, .10; [cyl(s, (x+e*.30, y, 0), (x+e*.26, y+.06, 1.55), .015, None, 8, PAINT, WOODF) for e in (-1, 1)]; cyl(s, (x, y+.45, 0), (x, y+.08, 1.45), .015, None, 8, PAINT, WOODF); box(s, (x, y, 1.10), (.80, .025, .66), PAINT, TOM); [text(s, t, z_, (x, y-.014, 1.10+z), F_S, UP, PAINT, c, 1) for t, z_, z, c in (('BLOOD DAY', .11, .20, WHT), ('RED ONLY', .085, .04, SUN), ('COUNT VLAD: PLEASE', .055, -.11, WHT), ('USE THE OTHER DOOR', .055, -.20, WHT))]
        blanket(s, BEDS[0], 0, LEAF); blanket(s, BEDS[1], 1, SUN, 5); gurney(s, 1.15, 2.05, math.pi/2-.05); [box(s, (7.05+i*.16, WALL_Y+.20, .96), (.13, .13, .07), PAINT, (WOODF, SUN, WOODF)[i], .01) for i in range(3)]; [cyl(s, (3.6+.24*i, .95, .95), (3.6+.24*i, .95, 1.10), .035, None, 10, PAINT, (SUN, TOM)[i % 2]) for i in range(3)]
LAMPS = [((-9.0, -.9, 2.7), .8, 6.5, 'n'), ((-5.6, -.7, 2.7), .8, 6.5, 'w'), ((-1.9, .4, 2.6), .9, 6.5, 'n'), ((2.3, -.6, 2.7), .8, 6.5, 'w'), ((4.9, 1.3, 2.6), .65, 5.5, 'w'), ((7.4, -.6, 2.7), .8, 6.5, 'n'), ((10.2, .4, 2.6), .65, 5.5, 'w')]
VIEWS = {'door': ((-.1, -2.4, 1.7), (-3.4, 1.4, .9), 12, 0), 'left': ((-1.9, .1, 1.7), (-8.4, -.2, 1.1), 13, 0), 'kits': ((-6.2, .4, 1.7), (-8.4, -3, 1.3), 13, 0), 'right': ((1.0, -1.0, 1.7), (7.2, .5, 1.0), 13, 0), 'wall': ((4.2, .3, 1.7), (4.6, -3, 1.4), 13, 0), 'shower': ((8.3, -.2, 1.7), (11.4, -2.2, 1.2), 13, 0), 'end': ((6.4, -1.2, 1.7), (10.0, 1.8, .9), 13, 2), 'class': ((-.4, -1.3, 1.75), (2.4, 1.4, .6), 13, 1), 'couch': ((-3.7, -.3, 1.7), (-1.6, 2.0, .9), 14, 0)}
