"""The spine cargo bays of one side: a canyon 298 m long, 20 m wide and 24 m high beside the main walkway, in six bays, one for each pair of container berths outside. SIDE=S or P.
Same origin, axes and deck grid as the shell. Gallery and catwalks on deck 23, floor on deck 26; a cargo tram hangs from the ceiling.
Writes interior_spine_<s|p>.glb, its collider and hall_spine_<s|p>.json.   usage: SIDE=S python build_spine_bay.py <texdir> <outdir> 0 [render_dir [views [quick]]]"""
from hall_kit import *
import os, json, halls, mach, cabin, stores, pods, escape
SIDE = os.environ.get('SIDE', 'S'); sx = 1 if SIDE == 'S' else -1; STAR = sx > 0; H = halls.SPINE; X0, X1, YA, YB, F, C = (H[k] for k in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1')); SL = H['slots']; G = 0.
CREAM = (.58, .52, .41); NAVY = (.05, .09, .16); DRED = (.6, .05, .03); WOOD = (.46, .28, .13); COPPER = (.72, .30, .12); BRASS = (.62, .42, .12); LAG = (.66, .67, .64); ORANGE = (.82, .30, .05); GO = (.03, .30, .14); PINK = (.80, .32, .38); SEA = (.10, .34, .36); GRASS = (.10, .30, .08); CARD = (.52, .36, .20); LILAC = (.42, .34, .60)
TINT = [(.16, .36, .42), (.20, .42, .20), (.62, .40, .10), (.55, .14, .08), (.36, .26, .52), (.14, .24, .50)]; TINT = TINT if STAR else TINT[::-1]
sh, gal, mc, pr = [Sec('Spine_'+n) for n in ('Shell', 'Gallery', 'Machines', 'Props')]; ITEMS = []; SOCK = []; R.seed(51 if STAR else 52)
IN, OUT_, NORTHW, SOUTHW = V((-sx, 0, 0)), V((sx, 0, 0)), V((0, 1, 0)), V((0, -1, 0)); A_IN = -sx*math.pi/2; P3 = lambda x, y, z: V((sx*x, y, z)); _ob = obox
def obox(*a, **k): _ob(*a, **{**k, 'bottom': True})
def fc(s, p, n, mat, c, coll=False):
    p = [V(q) for q in p]; p = p if (p[1]-p[0]).cross(p[2]-p[0]).dot(V(n)) > 0 else p[::-1]; s.face(p, mat, c); coll and col.face(p)
def bx(s, x0, y0, z0, x1, y1, z1, mat=HULL, c=GREY, ch=0., coll=False): solid(s, P3(x0, y0, z0), P3(x1, y1, z1), mat, c, ch, coll)
def sign(s, o, n, w, h, lines, bg=NAVY, fg=WHT, d=.06):
    """board with its back at o, facing n; lines: (words, size, height above the middle[, colour])"""
    o, n = V(o), V(n); r = UP.cross(n); box(s, o+n*d/2, (abs(n.x)*d+abs(n.y)*w, abs(n.y)*d+abs(n.x)*w, h), PAINT, bg, .012)
    for t, z, dz, *c in lines: text(s, t, min(z, .86*w/max(1, len(t))*1.5), o+n*(d+.012)+UP*dz, r, UP, PAINT, c[0] if c else fg, 2)
def lx(s, o, prof, n=32, mat=PAINT, c=OFF, smooth=True):
    """turned shape along the inboard direction; profile (radius, distance)"""
    m = M.Translation(V(o)) @ M.Rotation(-sx*math.pi/2, 4, 'Y'); old = s.M; s.mat(old @ m); lathe(s, (0, 0, 0), prof, n, mat, c, smooth); s.mat(old)

# ================================================================== SHELL
NB = 24; DY = (YB-YA)/NB; ROWS = [(F, F+1.4, .85), (F+1.4, F+6, .8), (F+6, G, .9), (G, G+3.4, 1.), (G+3.4, G+7.6, .85), (G+7.6, C, .7)]; bay = lambda y: min(range(6), key=lambda i: abs(SL[i]-y))
for j in range(NB*2):
    y0, y1 = YA+j*DY/2, YA+(j+1)*DY/2; t = TINT[bay((y0+y1)/2)]
    for k, (z0, z1, g) in enumerate(ROWS):
        for x, n in ((X0, OUT_), (X1, IN)): fc(sh, [P3(x, y0, z0), P3(x, y1, z0), P3(x, y1, z1), P3(x, y0, z1)], n, PAINT if k == 0 else HULL, t if k == 0 else shade(CREAM if k == 3 else LAG, g*R.uniform(.88, 1.05)))
    for a, b in zip((X0, 7.6, 12.5, 17.5), (7.6, 12.5, 17.5, X1)): fc(sh, [P3(a, y0, F), P3(b, y0, F), P3(b, y1, F), P3(a, y1, F)], UP, FLOOR, shade(STEEL, R.uniform(.88, 1.1))); fc(sh, [P3(a, y0, C), P3(b, y0, C), P3(b, y1, C), P3(a, y1, C)], -UP, HULL if R.random() < .7 else MECH, shade(OFF, R.uniform(.42, .56)))
for y, n in ((YA, NORTHW), (YB, SOUTHW)):
    for a, b in zip((X0, 7.6, 12.5, 17.5), (7.6, 12.5, 17.5, X1)):
        for k, (z0, z1, g) in enumerate(ROWS): fc(sh, [P3(a, y, z0), P3(b, y, z0), P3(b, y, z1), P3(a, y, z1)], n, HULL, shade(CREAM if k == 3 else LAG, g))
    fc(col, [P3(X0, y, F), P3(X1, y, F), P3(X1, y, C), P3(X0, y, C)], n, HULL, OFF)
for x, n in ((X0, OUT_), (X1, IN)): fc(col, [P3(x, YA, F), P3(x, YB, F), P3(x, YB, C), P3(x, YA, C)], n, HULL, OFF)
fc(col, [P3(X0, YA, F), P3(X1, YA, F), P3(X1, YB, F), P3(X0, YB, F)], UP, HULL, OFF)
FR = [(a+b)/2 for a, b in zip(SL, SL[1:])]                                                   # the ring frames of the hull
for i, y in enumerate(FR):
    bx(sh, 20.9, y-2.6, F, X1, y+2.6, C, HULL, GREY, .12, True); bx(sh, X0, y-2.6, C-2.2, 21, y+2.6, C, HULL, GREY, .12)
    for e in (-1, 1):
        for q in range(4): bx(sh, 20.84, y+e*2.3-.35, F+.4+.6*q, 20.92, y+e*2.3+.35, F+.7+.6*q, PAINT, YEL if q % 2 else BLK)
        n = V((0, e, 0)); sign(sh, P3(12, y+e*2.6, C-1.1), n, 9, 1.5, [(f'BAY {i+1+(e < 0)}   NEXT: '+('THE SAME, BUT FURTHER', 'MORE OF THIS', 'STILL THE SPINE', 'ALMOST SOMEWHERE', 'YOUR LEGS')[(i+(e > 0)) % 5], .5, 0)], shade(TINT[i+(e < 0)], .5)); box(sh, P3(20.86, y, 5.), (.08, .5, 5.), BAY)
for j in range(1, NB):
    y = YA+j*DY
    if min(abs(y-q) for q in FR) > 4 and min(abs(y-q) for q in SL) > 3.4: bx(sh, X1-.7, y-.3, F, X1, y+.3, C, HULL, GREY, .05)
for y in [q+d for q in SL for d in (-18.7, -6.2, 6.2, 18.7)]:                                 # ceiling beams, lamps, and what holds the tram rail
    bx(sh, X0, y-.2, C-1., X1, y+.2, C, HULL, shade(OFF, .6)); bx(sh, 12.2, y-.15, C-3., 12.6, y+.15, C-1., HULL, GREY)
    for x in (7.4, 17.4): box(sh, P3(x, y+4, C-.2), (.7, 4.4, .24), PAINT, STEEL); box(sh, P3(x, y+4, C-.33), (.5, 4.2, .03), WHITE)
bx(mc, 12.15, YA+.4, C-3.5, 12.65, YB-.4, C-3., PAINT, YEL); bx(mc, 11.95, YA+.4, C-3.62, 12.85, YB-.4, C-3.5, MECH, STEEL)
for x, z, r, c in ((3.6, 5.4, .55, LAG), (3.5, 6.9, .4, COPPER), (3.45, 7.9, .28, DRED), (3.6, 9.2, .5, SEA), (5.2, 10.3, .34, LAG)): pipe(mc, [P3(x, YA+.02, z), P3(x, YB-.02, z)], r, c, PAINT, 12, 12.4)
for y in [q+d for q in SL for d in (-20, -9.5, 9.5, 20)]: bx(mc, X0, y-.12, 4.6, 4.3, y+.12, 4.8); bx(mc, X0, y-.12, 8.45, 4.3, y+.12, 8.6)
for i, (z, c) in enumerate(((G-1., BLK), (G-1.15, DRED), (G-1.3, (.1, .2, .5)))): cyl(mc, P3(3.2+.15*i, YA+.02, z), P3(3.2+.15*i, YB-.02, z), .07, None, 6, PAINT, c, False)

# ================================================================== GALLERY, CATWALKS, STAIRS
XG, XR, XS, XW = 6.2, 8., 6.35, 18.4
def deck(x0, y0, x1, y1, z=G): bx(gal, x0, y0, z-.16, x1, y1, z, FLOOR, STEEL, 0, True)
def rl(x0, y0, x1, y1, z=G): rail(gal, P3(x0, y0, z), P3(x1, y1, z))
deck(X0, YA, XG, YB); deck(XW, YA, X1, YB); ya = YA
for i, c in enumerate(SL):
    st = i in H['stairs']; t = TINT[i]; deck(XG, c-1, XW, c+1); rl(XG, ya, XG, c-1); rl(XW, ya, XW, c-1); rl(XG, c-1, XW, c-1); rl(XW, c+1, XW, YB if i == 5 else (c+SL[i+1])/2)
    if st:
        zm = (F+G)/2; y1, y2, y3 = c+3., c+10.5, c+12.; deck(XG, c+1, XR, y1); rl(XR, c+1, XW, c+1); rl(XR, c+1, XR, y1); flight(gal, *sorted((sx*XS, sx*(XR-.15))), y2, y1, zm, G); deck(XG+.05, y2, XR, y3, zm); flight(gal, *sorted((sx*XS, sx*(XR-.15))), y3+7.5, y3, F, zm)
        rl(XG+.05, y2, XG+.05, y3, zm); rl(XR, y2, XR, y3, zm); [bx(gal, x-.08, y-.08, F, x+.08, y+.08, zm-.16, PAINT, t, 0, True) for x in (XG+.15, XR-.1) for y in (y2+.1, y3-.1)]; ya = y1
        sign(sh, P3(X0, c+22.4, F+2.7), OUT_, 3.4, .9, [('GALLERY UP', .34, .16), ('60 STEPS.  THE TRAM DOES NOT STOP', .14, -.2, YEL)], GO)
    else: rl(XG, c+1, XW, c+1); ya = c+1
rl(XG, ya, XG, YB)
for j in range(1, NB):
    y = YA+j*DY
    bx(gal, X0, y-.1, G-.6, XG, y+.1, G-.16, HULL, TINT[bay(y)]); bx(gal, XW, y-.1, G-.6, X1, y+.1, G-.16, HULL, TINT[bay(y)]); bx(gal, 5.85, y-.14, F, 6.13, y+.14, G-.16, PAINT, TINT[bay(y)], 0, True)
for x in (10, 14.5): [bx(gal, x-.1, c-.9, G-.5, x+.1, c+.9, G-.16, HULL, GREY) for c in SL]

# ================================================================== BERTHS: a clamp and a hatch for each container outside
EMPTY = ((1, 1, 1), (-1, 3, -1), (-1, 4, 1)); LOAD = ['SPARE HULL PLATES', 'FLAT-PACK SHUTTLE', 'POTATOES', 'MORE POTATOES', 'LEFT BOOTS', 'EMERGENCY SAND', 'OFFICE CHAIRS', 'NINE PIANOS', 'BEES, ASLEEP', 'DO NOT ASK', 'SOUP POWDER']; k_ = 0 if STAR else 5
for i, c in enumerate(SL):
    for sz, z in ((1, 5.6), (-1, -7.2)):
        free = (sx, i, sz) in EMPTY; tank = (i*3+(sx > 0)+(sz > 0)*2) % 7 == 0; o = P3(X1, c, z); t = TINT[i]; k_ += 1
        lx(mc, o, [(3.0, 0), (3.0, .35), (2.6, .5), (2.6, .7), (2.2, .7)], 40, PAINT, YEL, False); lx(mc, o, [(2.2, .7), (2.1, .45), (1.4, .62), (.5, .72), (0, .72)], 40, PAINT, DRED if free else shade(t, 1.3)); lx(mc, o+IN*.7, [(.5, 0), (.5, .2), (0, .2)], 20, MECH, STEEL, False)
        for q in range(16): a = math.pi*2*(q+.5)/16; p = o+V((0, 2.8*math.cos(a), 2.8*math.sin(a))); cyl(mc, p+IN*.4, p+IN*.62, .11, None, 6, MECH, STEEL)
        for q in range(4):                                                                  # four claws, folded back when the berth is free
            a = math.pi*(.25+.5*q); d = V((0, math.cos(a), math.sin(a))); w = V((0, -math.sin(a), math.cos(a))); f = d*(3.5 if free else 2.6); obox(mc, o+IN*.55+d*3.3, d, w, IN, .8, .4, .45, PAINT, ORANGE); obox(mc, o+IN*.95+(f+d*3.1)/2, d, w, IN, .9, .28, .3, HULL, GREY); cyl(mc, o+IN*.3+d*4.2, o+IN*1.1+d*3.2, .13, None, 8, MECH, STEEL)
        what = 'EMPTY.  FULL OF SPACE' if free else 'GAS.  THE USEFUL KIND' if tank else LOAD[k_ % len(LOAD)]; zz = z+3.75 if sz > 0 else z+3.5
        sign(mc, P3(X1-.02, c, zz), IN, 5.4, .95, [(f'BERTH {i+1} '+('UPPER' if sz > 0 else 'LOWER'), .4, .18), (what, .26, -.26, YEL)], DRED if free else NAVY); box(mc, P3(X1-.1, c+3.1, zz), (.14, .4, .4), RED if free else GREEN); box(mc, P3(X1-.1, c-3.1, zz), (.14, .4, .4), RED if free else GREEN)
    p = P3(X1-.02, c+4.9, G+1.7); display(mc, ('jobs', 'loop', 'power', 'vibes', 'alarms', 'ship')[i], p+IN*.06, UP.cross(IN), UP, 1.5, .85, 6, .03)
NAMES = (['PIPE STREET', 'SPINE ATHLETIC F.C.', 'PARCELS', 'TRAM DEPOT', 'KNITTING', 'LOST SOFAS'] if STAR else ['SQUASHED THINGS', 'GRAND PRIX', 'CHRISTMAS', 'THE PICTURES', 'ROBOTS, RESTING', 'ONE GNOME'])
SUBS = (['TURN LEFT.  NO, YOUR OTHER LEFT', 'HOME OF THE NIL-NIL DRAW', 'WE HAVE IT.  WE CANNOT FIND IT', 'NOTHING HERE LEAVES ON TIME', 'THE YARN IS 40 CM THICK', 'DOWN THE BACK: 9,412 COINS'] if STAR else ['IT WAS A CHAIR ONCE', 'FASTEST LAP: STILL RUNNING', '349 DAYS TO GO', 'TONIGHT: THIS SHIP, AGAIN', 'SHH', 'ORDERED IN CM.  DELIVERED IN M'])
for i, c in enumerate(SL):
    o = P3(17.6, c, 10.2); sign(sh, o, IN, 10., 1.5, [(NAMES[i], .72, .24), (SUBS[i], .3, -.45, YEL)], shade(TINT[i], .55)); [cyl(sh, o+V((0, e*4, .7)), V((o.x, c+e*4, C-.02)), .04, None, 6, PAINT, STEEL) for e in (-1, 1)]
    sign(sh, P3(X0, c, 3.75), OUT_, 5.4, .8, [(f'BAY {i+1}   {NAMES[i]}', .34, 0)], shade(TINT[i], .55))
for y, n, e in ((YA, NORTHW, 0), (YB, SOUTHW, 5)):                                            # the line map at both ends
    o = V((sx*13, y, 3.6)); sign(sh, o, n, 14, 4.4, [('THE SPINE LINE', .8, 1.5), ('ONE TRAM, SIX STOPS, NO STOPPING', .36, .75, YEL)], WHT, NAVY); r = UP.cross(n); obox(sh, o+n*.06+UP*-.4, r, UP, n, 6.2, .1, .02, PAINT, DRED)
    for i in range(6): k = i if r.y*0+r.x*sx > 0 else 5-i; p = o+n*.075+UP*-.4+r*(-5.5+2.2*i); cyl(sh, p, p+n*.03, .24, None, 20, PAINT, NAVY); cyl(sh, p+n*.03, p+n*.04, .15, None, 20, PAINT, WHT); text(sh, NAMES[k], .15, p+UP*-.55, r, UP, PAINT, NAVY, 2)
    p = o+n*.09+UP*-1.55; text(sh, 'YOU ARE HERE.  THE TRAM IS NOT', .26, p, r, UP, PAINT, DRED, 2)

# ================================================================== RACKS on the floor under the outboard walkway
GOODS = ['NAILS', 'SCREWS', 'NOT NAILS', 'TEA', 'MUGS', 'LIDS', 'FUSES', 'STRING', 'BOX OF BOXES', 'BUNTING', 'FORKS', 'SPOONS', 'ONE SKI', 'PAPER', 'FROGS?', 'GLUE', 'WIGS', 'SAND']
def rack(y0, t):
    L = 12.; bx(mc, 18., y0, F, 20.8, y0+L, F+.12, PAINT, t); box(col, P3(19.4, y0+L/2, F+5.6), (2.8, L, 11.2))
    for q in range(4): [bx(mc, x-.09, y0+q*3.94, F, x+.09, y0+q*3.94+.18, G-.6, PAINT, t) for x in (18.1, 20.7)]
    for l in range(3):
        z = F+.12+3.5*l
        if l: [bx(mc, x-.07, y0, z-.2, x+.07, y0+L, z, PAINT, ORANGE) for x in (18.1, 20.7)]; bx(mc, 18.1, y0, z-.04, 20.7, y0+L, z, MECH, STEEL)
        for q in range(3):
            y = y0+q*3.94+.35; k = R.random(); c = R.choice([TINT[R.randrange(6)], CARD, WOOD, LAG, ORANGE, SEA]); w = 3.3
            if k < .5: h = R.uniform(1.7, 2.8); bx(pr, 18.3, y, z, 20.5, y+w, z+h, PAINT, c, .05); text(pr, R.choice(GOODS), .42, P3(18.285, y+w/2, z+h*.55), UP.cross(IN), UP, PAINT, WHT, 2); [bx(pr, 18.26, y+e, z+.05, 18.32, y+e+.1, z+h-.05, PAINT, shade(c, .7)) for e in (.15, w-.25)]
            elif k < .72: [cyl(pr, P3(x, y+.5+1.1*m, z), P3(x, y+.5+1.1*m, z+1.4), .48, None, 14, PAINT, c) for m in range(3) for x in (18.8, 19.9)]
            elif k < .9: [bx(pr, 18.3+.05*m, y+R.uniform(0, .3), z+.72*m, 20.4, y+w-R.uniform(0, .3), z+.7+.72*m, PAINT, shade(c, R.uniform(.8, 1.1)), .03) for m in range(3)]
            else: sign(pr, P3(18.4, y+w/2, z+1.), IN, 1.8, .8, [('GONE', .3, .1), ('BACK SOON', .15, -.2, YEL)], DRED)
for i, c in enumerate(SL): rack(c-20.2, TINT[i]); rack(c+8.2, TINT[i])

# ================================================================== SIX SCENES. Own axes: x along the bay, y outboard, z up, front at -y; origin on the floor in the middle of the bay
YL = lambda s, y0, y1, x, z, r, c, n=20, mat=PAINT, r1=None: cyl(s, (x, y0, z), (x, y1, z), r, r1, n, mat, c)
def T_(s, t, z, p, c=WHT): text(s, t, z, p, (1, 0, 0), UP, PAINT, c, 2)
def hbox(s, c, lo, hi, mat=PAINT, k=GREY, ch=0.): lo, hi = V(lo), V(hi); box(s, (lo+hi)/2, hi-lo, mat, k, ch); box(c, (lo+hi)/2, hi-lo)
FRAME = None
def item(name, sec, p): ITEMS.append((name, sec, FRAME @ M.Translation(V(p))))
def bench(s, c, x, y, L=2.4): box(s, (x, y, .43), (L, .5, .08), PAINT, WOOD, .02); [box(s, (x+e*L*.42, y, .2), (.08, .42, .4), PAINT, STEEL) for e in (-1, 1)]; box(c, (x, y, .24), (L, .5, .48))
def plate_(s, x0, y0, x1, y1, c, z=.012): quad(s, x0, y0, x1, y1, z, PAINT, c)
def notice(s, x, y, *l, w=3.): [cyl(s, (x+e*w*.4, y+.05, 0), (x+e*w*.4, y+.05, 1.9), .03, None, 6, PAINT, STEEL) for e in (-1, 1)]; box(s, (x, y, 1.5), (w, .06, 1.), PAINT, NAVY, .01); [T_(s, t, min(z, .86*w/len(t)*1.5), (x, y-.04, 1.5+d), k) for t, z, d, k in zip(l, (.3, .17, .15), (.24, -.08, -.32), (WHT, YEL, WHT))]
def pipes_(s, c):
    for i in range(9):
        x = -16+4*i; k = (COPPER, LAG, DRED, SEA, YEL)[i % 5]; r = .3+.12*(i % 3); y = 1.5 if i % 2 else 3.4
        if abs(x) < 1.8: continue
        pipe(s, [(x, y, 0), (x, y, 7.+i % 3), (x+2, y, 7.+i % 3), (x+2, 5.1, 7.+i % 3), (x+2, 5.1, 0)], r, k, PAINT, 16, 3.2); cyl(c, (x+2, 5.1, 0), (x+2, 5.1, 7), r, None, 8); cyl(c, (x, y, 0), (x, y, 7), r, None, 8); handwheel(s, (x, y-r, 1.4), (0, -1, 0), .42); T_(s, ('HOT', 'COLD', 'WARM', 'SOUP', '?')[i % 5], .22, (x, y-r-.02, 2.3), WHT); cyl(s, (x, y-r, 3), (x, y-r-.12, 3), .3, None, 18, PAINT, WHT)
    pipe(s, [(-18, 1., .7), (18, 1., .7)], .22, BRASS, PAINT, 12, 4); [cyl(s, (e*17.9, 1., .7), (e*18.1, 1., .7), .28, None, 14, MECH, STEEL) for e in (-1, 1)]; [box(s, (x, 1., .24), (.16, .3, .48), PAINT, STEEL) for x in (-17, -9, 0, 9, 17)]; cyl(c, (-18, 1., .7), (18, 1., .7), .3, None, 6); notice(s, 4, -2.6, 'PIPE STREET', 'IF IT HISSES, HISS BACK', 'NEVER TURN THE ONE MARKED ?'); mach.chest(s, -5, -1.6, .3); bench(s, c, 9, -1.8)
def pitch(s, c):
    plate_(s, -18, -4.4, 18, 4.6, GRASS); [plate_(s, a, b, a_, b_, WHT, .02) for a, b, a_, b_ in ((-17.6, -4.1, 17.6, -4.), (-17.6, 4.2, 17.6, 4.3), (-17.6, -4.1, -17.5, 4.3), (17.5, -4.1, 17.6, 4.3), (-.05, -4., .05, 4.2), (-14, -2.4, -13.9, 2.6), (13.9, -2.4, 14, 2.6))]
    P = [V((2*math.cos(a), .1+2*math.sin(a), .022)) for a in [2*math.pi*i/32 for i in range(33)]]; [s.face([p*.97+V((0, 0, 0)), p, q, q*.97], PAINT, WHT) for p, q in zip(P, P[1:])]
    for e in (-1, 1): [cyl(s, a, b, .06, None, 8, PAINT, WHT) for a, b in (((e*17.55, -1.6, 0), (e*17.55, -1.6, 2.2)), ((e*17.55, 1.8, 0), (e*17.55, 1.8, 2.2)), ((e*17.55, -1.6, 2.2), (e*17.55, 1.8, 2.2)))]; [cyl(s, (e*17.55, y, 2.2), (e*18.9, y, 0), .015, None, 4, PAINT, WHT, False) for y in [-1.6+.34*k for k in range(11)]]; [cyl(s, (e*(17.55+.27*k), -1.6, 2.2-.44*k), (e*(17.55+.27*k), 1.8, 2.2-.44*k), .015, None, 4, PAINT, WHT, False) for k in range(1, 5)]
    cabin.blob(s, (3.4, -.8, .13), (.12, .12, .12), PAINT, WHT, 1, 14); hbox(s, c, (-3.2, 5., 0), (3.2, 5.3, 3.4), PAINT, BLK); T_(s, 'ENGINES 0    GALLEY 0', .42, (0, 4.98, 2.5), YEL); T_(s, 'MINUTE 4,116', .36, (0, 4.98, 1.8), WHT); T_(s, 'BALLS LOST IN SPACE: 14', .28, (0, 4.98, 1.1), ORANGE); [bench(s, c, x, 5.2) for x in (-8, 8)]; stores.cup(s, -2.6, 5.15, 3.4, 0, 1.0)
def parcels(s, c):
    hbox(s, c, (-15, 1., .75), (15, 2.4, .95), PAINT, BLK); [hbox(s, c, (-15+3*i-.08, 1., 0), (-15+3*i+.08, 2.4, .75), PAINT, STEEL) for i in range(11)]; [box(s, (0, y, .98), (30, .1, .14), PAINT, YEL) for y in (1., 2.4)]; q = random.Random(8); W = ('FRAGILE-ISH', 'THIS WAY', 'NO, THIS WAY', 'MUM', 'SOCKS', 'HEAVY', 'NOT HEAVY', 'BRICK', 'URGENT 2389')
    for i in range(10): x = -13.6+2.8*i+q.uniform(-.4, .4); w, h = q.uniform(.5, 1.2), q.uniform(.3, .9); box(s, (x, 1.7, .96+h/2), (w, .8, h), PAINT, shade(CARD, q.uniform(.8, 1.3)), .02); box(s, (x, 1.7, .96+h/2), (.1, .82, h+.01), PAINT, BRASS); T_(s, W[i % 9], .11, (x, 1.29, .96+h/2), NAVY)
    for cx in (-9, 9):                                                                      # two mountains nobody dares to touch
        for l in range(5):
            for i in range(7-l): z = l*.95; x = cx+(i-(6-l)/2)*1.1; k = shade(q.choice([CARD, CARD, WOOD, TINT[2], LAG]), q.uniform(.8, 1.2)); box(s, (x, 4.6, z+.47), (1.02, 1.3-.1*l, .93), PAINT, k, .03); box(s, (x, 4.6, z+.47), (1.03, .12, .94), PAINT, BRASS)
        box(c, (cx, 4.6, 1.5), (7.6, 1.4, 3.)); box(c, (cx, 4.6, 3.8), (4, 1.2, 1.8))
    hbox(s, c, (-2, -2.6, 0), (2, -1.7, 1.05), HULL, CREAM, .03); T_(s, 'COLLECTIONS', .3, (0, -2.62, .7), NAVY); T_(s, 'BRING FORM 7.  WE LOST FORM 7', .14, (0, -2.62, .35), DRED); cabin.cat(s, 1.2, -2.1, 1.05); cabin.mug(s, -1.4, -2.1, 1.05, YEL); [box(s, (x, -2.1, 1.05+.15), (.4, .5, .3), PAINT, CARD, .02) for x in (-.6, .2)]
def tram(s, L=16., c1=DRED, wheels=True):
    """hanging tram, top of the body at z 5.2, along x"""
    box(s, (0, 0, 2.7), (L, 3., 1.9), PAINT, c1, .25); box(s, (0, 0, 4.4), (L-.5, 2.9, 1.5), PAINT, CREAM, .2); box(s, (0, 0, 5.3), (L-1.5, 2.2, .3), PAINT, GREY, .08); box(s, (0, 0, 3.72), (L+.02, 3.04, .16), PAINT, YEL)
    for e in (-1, 1):
        for i in range(6): fcx = -L/2+1.6+i*(L-3.2)/5; box(s, (fcx, e*1.455, 4.45), (1.7, .03, .95), GLASS if i % 2 else BAY)
        box(s, (e*(L/2-.245), 0, 4.45), (.03, 2.2, .95), GLASS); [cyl(s, (e*L/2, y, 2.6), (e*(L/2+.08), y, 2.6), .2, None, 14, WHITE, OFF) for y in (-.9, .9)]; box(s, (e*(L/2+.1), 0, 2.), (.3, 2.4, .25), PAINT, BLK, .05)
        for t, z, y in (('THE 8:15', .55, 2.95), ('ALWAYS NEARLY HERE', .24, 2.35)): text(s, t, z, (0, e*1.515, y), (-e, 0, 0), UP, PAINT, WHT, 2)
    if wheels: [(box(s, (x, 0, 6.), (.7, .5, 1.3), HULL, GREY, .05), [cyl(s, (x+k*.5, e*.36-.05, 6.62), (x+k*.5, e*.36+.05, 6.62), .24, None, 14, MECH, STEEL) for k in (-1, 1) for e in (-1, 1)]) for x in (-L*.33, L*.33)]
def depot(s, c):
    old = s.M; s.mat(old @ M.Translation((-6, 1.8, -.75))); tram(s, 13., SEA, False); s.mat(old); box(c, (-6, 1.8, 2.8), (13, 3, 3.6)); [hbox(s, c, (x-.5, .6, 0), (x+.5, 3., 1.), PAINT, YEL) for x in (-10.5, -1.5)]
    for i in range(4): cyl(s, (3.6+1.3*i, 2.4, .35), (3.6+1.3*i, 2.9, .35), .35, None, 18, MECH, STEEL)
    hbox(s, c, (3, 4.2, 0), (9, 5.2, .95), PAINT, WOOD, .02); box(s, (6, 5.2, 2.), (6, .06, 1.6), PAINT, (.30, .34, .30)); [(box(s, (3.5+.55*i, 5.14, 2.4-.05*(i % 4)), (.05, .03, .5+.1*(i % 4)), MECH, STEEL)) for i in range(10)]; mach.radio(s, 4, 4.6, .95, 0); mach.helmet(s, 7.4, 4.6, .95, YEL); cabin.mug(s, 5.6, 4.5, .95, WHT); mach.chest(s, 11, 3.6, .2); notice(s, 5, -1.8, 'TRAM DEPOT', 'THE 8:15 LEAVES AT 8:40', 'THIS ONE IS THE 9:15.  POOR THING'); mach.deckchair(s, 9, -.6, .5); [mach.cone(s, x, -.6) for x in (-13.4, -6, 1.4)]
def wool(s, c):
    for i, (x, y, r, k) in enumerate(((-15, 1.8, 2.3, DRED), (-10, 2.2, 1.8, SEA), (-5.6, 1.7, 2.1, YEL), (5., 2.2, 1.9, PINK), (9.6, 1.6, 2.3, LILAC), (14.6, 2.2, 1.8, ORANGE))):
        m = M.Translation((x, y-1., r+.05)) @ M.Rotation(-math.pi/2, 4, 'X'); old = s.M; s.mat(old @ m)
        for z0, z1 in ((0, .18), (1.9, 2.08)): lathe(s, (0, 0, 0), [(.3, z0), (r, z0), (r, z1), (.3, z1)], 32, PAINT, WOOD, False)
        lathe(s, (0, 0, 0), [(r*.8, .18)]+[(r*(.86 if j % 2 else .8), .18+1.72*j/16) for j in range(1, 16)]+[(r*.8, 1.9)], 28, CLOTH, k, False); lathe(s, (0, 0, 0), [(0, -.01), (.3, -.01), (.3, 2.1), (0, 2.1)], 14, PAINT, STEEL, False); s.mat(old); box(c, (x, y, r), (r*1.8, 2.1, 2*r)); [box(s, (x+e*r*.7, y, .14), (.3, 2.2, .28), PAINT, BLK) for e in (-1, 1)]
    for e in (-1, 1): cyl(s, (e*.2-.9, -1.2, .3), (e*1.9-.9, 1.4, 5.8), .13, .13, 12, PAINT, WOOD); cabin.blob(s, (e*1.9-.9, 1.4, 5.9), (.3, .3, .3), PAINT, DRED, 1, 14)
    [box(s, (-.9, .3+.13*i, 2.+.27*i), (1.5+.17*i, .24, .26), CLOTH, (DRED, WHT)[i // 2 % 2], .08) for i in range(9)]; box(c, (-.9, .2, 1.5), (3, 2.6, 3.)); notice(s, 3.4, -2.4, 'KNITTING', 'A SCARF FOR THE SHIP', '6 M DONE.  994 TO GO')
def sofa(s, c, x, y, a, k, L=2.2, z=0.):
    old, o2 = s.M, c.M; m = M.Translation((x, y, z)) @ M.Rotation(a, 4, 'Z'); s.mat(old @ m); c.mat(o2 @ m); box(s, (0, 0, .3), (L, .95, .36), CLOTH, k, .06); box(s, (0, .38, .72), (L, .26, .62), CLOTH, k, .08); [box(s, (e*(L/2-.12), 0, .52), (.26, .95, .32), CLOTH, shade(k, .9), .06) for e in (-1, 1)]; [box(s, (e*L*.2, -.08, .52), (L*.37, .66, .14), CLOTH, shade(k, 1.15), .05) for e in (-1, 1)]; [box(s, (e*(L/2-.15), d, .06), (.08, .08, .12), PAINT, WOOD) for e in (-1, 1) for d in (-.35, .35)]; box(c, (0, .05, .45), (L, 1., .9)); s.mat(old); c.mat(o2)
def sofas(s, c):
    q = random.Random(3); K = [DRED, SEA, YEL, PINK, LILAC, CREAM, GRASS, ORANGE]
    for i in range(12): x = -16.5+3*i; (abs(x) > 1.6) and [sofa(s, c, x, 4.2, 0, K[(i*3+l) % 8], 2.4, l*1.05) for l in range(1+(i*5) % 4)]
    for i, x in enumerate((-12, -8.6, 8.4, 12.2)): sofa(s, c, x, -.6, q.uniform(-.7, .7)+(math.pi if i % 2 else 0), K[(i*5+1) % 8])
    cyl(s, (-10.3, -.8, 0), (-10.3, -.8, 1.7), .025, None, 8, PAINT, BRASS); lathe(s, (-10.3, -.8, 1.6), [(.34, 0), (.18, .36)], 20, CLOTH, YEL); cyl(s, (-10.3, -.8, 1.64), (-10.3, -.8, 1.8), .07, None, 10, BAY, OFF); hbox(s, c, (3, 1.2, 0), (4.7, 1.9, 1.3), PAINT, WOOD, .03); box(s, (3.85, 1.05, .72), (1.6, .4, .1), PAINT, WHT); T_(s, 'PLAYS ONE NOTE', .12, (3.85, 1.19, 1.05), BRASS); notice(s, 4.4, -2.4, 'LOST SOFAS', 'HOW DO YOU LOSE A SOFA', 'COLLECT BY 2391'); cabin.cat(s, 8.4, -.6, .6); [cabin.plant(s, x, 1.6, 0, 1.5, R) for x in (-5, 14.5)]
def bales(s, c):
    q = random.Random(5)
    for cx in (-12.5, -6.5, 11.5):
        for l in range(4):
            for i in range(4-(l+1)//2):
                x = cx+(i-1.5+(l+1)//2*.5)*1.45; k = q.choice([(.5, .52, .54), CARD, (.2, .38, .3), (.5, .25, .2), (.25, .3, .5)]); box(s, (x, 3.6, .62+1.22*l), (1.36, 1.8, 1.18), MECH if k[0] == .5 else PAINT, k, .1); [box(s, (x+e, 3.6, .62+1.22*l), (.05, 1.84, 1.21), PAINT, BLK) for e in (-.35, .35)]
        box(c, (cx, 3.6, 2.4), (5.8, 1.8, 4.8))
    hbox(s, c, (2.5, 1.8, 0), (6.5, 5., 1.3), PAINT, YEL, .04); [hbox(s, c, (x-.25, 2.8, 1.3), (x+.25, 4., 7.2), HULL, GREY, .05) for x in (2.9, 6.1)]; box(s, (4.5, 3.4, 7.5), (4.2, 1.8, 1.), PAINT, YEL, .06); T_(s, 'THE SQUASHER', .42, (4.5, 2.49, 7.5), BLK); T_(s, 'NO HATS', .3, (4.5, 1.78, .7), DRED); ram = proto('Ram'); box(ram, (0, 0, 0), (2.6, 2.4, .8), HULL, STEEL, .08); cyl(ram, (0, 0, .4), (0, 0, 2.6), .3, None, 16, MECH, STEEL); item('Slide_Y_7_120_Ram', ram, (4.5, 3.4, 3.9)); box(s, (4.5, 3.4, 1.55), (1.6, 1.6, .5), PAINT, DRED, .1); notice(s, -2.8, -2.2, 'SQUASHED THINGS', 'EVERYTHING BECOMES A CUBE', 'CHECK YOUR POCKETS'); [pods.bucket(s, x, -.5, k) for x, k in ((-10, YEL), (-9.4, SEA), (9, DRED))]
def tyres(s, c, x, y, n, k=BLK): [stores.torus(s, (x, y, .13+.25*i), (1, 0, 0), (0, 1, 0), .32, .13, (k, WHT)[i % 2] if k != BLK else BLK, 12, 6) for i in range(n)]; box(c, (x, y, .13*n), (.8, .8, .25*n))
def kart(s, k, no): box(s, (0, 0, .2), (1.7, .8, .16), PAINT, k, .04); box(s, (.95, 0, .22), (.3, 1.1, .18), PAINT, k, .04); box(s, (-.35, 0, .45), (.12, .5, .5), PAINT, BLK, .04); box(s, (-.75, 0, .42), (.45, .6, .35), MECH, STEEL, .03); [cyl(s, (x, y-.09, .18), (x, y+.09, .18), .18, None, 14, PAINT, BLK) for x in (-.62, .62) for y in (-.52, .52)]; cyl(s, (.5, 0, .3), (.28, 0, .68), .02, None, 6, PAINT, STEEL); cyl(s, (.27, 0, .66), (.26, 0, .70), .16, None, 14, PAINT, BLK); text(s, no, .3, (.95, 0, .315), (0, -1, 0), (1, 0, 0), PAINT, WHT, 2)
def karts(s, c):
    ox, oy, r = -7., .8, 3.2; P = lambda k, a: (ox+k*math.cos(a), oy+k*math.sin(a), .014); N = 36
    [s.face([P(r-1, a), P(r+1, a), P(r+1, b), P(r-1, b)], PAINT, (.10, .10, .11)) for a, b in [(2*math.pi*i/N, 2*math.pi*(i+1)/N) for i in range(N)]]
    for i in range(22): a = 2*math.pi*i/22; tyres(s, c, ox+4.55*math.cos(a), oy+4.55*math.sin(a), 3, DRED if i % 2 else BLK)
    lap = proto('Lap'); lap.mat(M.Translation((r, 0, 0)) @ M.Rotation(math.pi/2, 4, 'Z')); kart(lap, YEL, '7'); stores.duck(lap, -.2, 0, .3, math.pi/2, 3.2); lap.mat(M()); item('Spin_Y_14_Lap', lap, (ox, oy, .02))
    for i, k in enumerate((DRED, SEA, LILAC)): old = s.M; s.mat(old @ M.Translation((4.4+2.6*i, 2.2, 0)) @ M.Rotation(.5, 4, 'Z')); kart(s, k, str(i+1)); s.mat(old); box(c, (4.4+2.6*i, 2.2, .4), (1.8, 1.2, .8))
    for i, h in ((0, .9), (-1, .6), (1, .4)): hbox(s, c, (14.5+1.3*i-.6, 2.8, 0), (14.5+1.3*i+.6, 4., h), PAINT, (BRASS, LAG, COPPER)[i % 3]); T_(s, ('1', '3', '2')[i % 3], .3, (14.5+1.3*i, 2.78, h*.5), NAVY)
    stores.duck(s, 14.5, 3.4, .9, 0, 3); box(s, (7, 5.1, 3.2), (8, .08, 1.4), PAINT, BLK, .02); [hbox(s, c, (x-.08, 5.1, 0), (x+.08, 5.26, 3.8), PAINT, STEEL) for x in (3.2, 10.8)]; T_(s, 'THE DUCK LEADS BY 9,204 LAPS', .4, (7, 5.05, 3.5), YEL); T_(s, 'NOBODY KNOWS HOW TO STOP IT', .28, (7, 5.05, 2.9), WHT); notice(s, 3.6, -2.4, 'GRAND PRIX', 'STAY BEHIND THE TYRES', 'THE DUCK WILL NOT')
def xmas(s, c):
    q = random.Random(12); x0, y0 = 7., 1.6; cyl(s, (x0, y0, 0), (x0, y0, 1.6), .3, None, 12, PAINT, WOOD); cyl(c, (x0, y0, 0), (x0, y0, 8), 1.6, None, 8)
    for i in range(6): z = 1.1+1.35*i; r = 3.1-.45*i; lathe(s, (x0, y0, z), [(0, .1), (r, 0), (r*.45, 1.), (.05, 1.9)], 22, CLOTH, shade((.05, .24, .10), 1+.12*(i % 2)), False)
    for i in range(6):
        for j in range(12-i): a = 2*math.pi*j/(12-i)+i; r = 3.1-.45*i; p = V((x0+r*math.cos(a), y0+r*math.sin(a), 1.02+1.35*i)); (cabin.blob(s, p, (.15, .15, .15), PAINT, q.choice([DRED, YEL, SEA, PINK]), 1, 8) if j % 2 else box(s, p, (.12, .12, .12), BAY))
    [obox(s, V((x0, y0, 10.05)), V((math.cos(a), 0, math.sin(a))), V((-math.sin(a), 0, math.cos(a))), V((0, -1, 0)), .55, .12, .1, BAY, OFF) for a in (.3, 1.35, 2.4)]
    for i in range(15): x = x0+q.uniform(-4.2, 4.2); y = q.uniform(-1.9, -.9) if abs(x-x0) < 3.4 else q.uniform(0, 3); w, h = q.uniform(.5, 1.), q.uniform(.4, .9); k = q.choice([DRED, YEL, SEA, PINK, LILAC, WHT]); box(s, (x, y, h/2), (w, w, h), PAINT, k, .02); box(s, (x, y, h/2), (.1, w+.02, h+.02), PAINT, YEL if k != YEL else DRED); box(s, (x, y, h/2), (w+.02, .1, h+.02), PAINT, YEL if k != YEL else DRED); box(c, (x, y, h/2), (w, w, h))
    hbox(s, c, (-9, 1.4, .5), (-5, 2.8, .7), PAINT, DRED); [box(s, (-7, y, .95), (4, .08, .7), PAINT, DRED, .03) for y in (1.4, 2.8)]; box(s, (-9, 2.1, 1.3), (.1, 1.4, 1.4), PAINT, DRED, .03); [(box(s, (-7, y, .1), (5.4, .1, .1), PAINT, BRASS), [cyl(s, (x, y, .1), (x, y, .5), .04, None, 6, PAINT, BRASS) for x in (-8.5, -5.5)]) for y in (1.5, 2.7)]; T_(s, 'SERVICE DUE: DECEMBER', .18, (-7, 1.34, 1.), YEL)
    for i in range(6): x = -17+1.6*i; hbox(s, c, (x-.7, 3.8, 0), (x+.7, 5.2, 1.3), PAINT, CARD, .03); T_(s, ('LIGHTS', 'KNOTS', 'STAR', 'SPARE STAR', 'CARDS', 'SPROUTS')[i], .22, (x, 3.78, .7), NAVY)
    notice(s, -3.2, -2.4, 'CHRISTMAS', 'STORED UPRIGHT SINCE 2371', 'IT WAS QUICKER')
def pictures(s, c):
    hbox(s, c, (-7, 5., 0), (7, 5.3, 7.4), PAINT, BLK); display(s, 'ship', (0, 4.98, 4.2), (1, 0, 0), UP, 12.4, 6., 0, .06); [(box(s, (e*8, 5.1, 3.6), (1.2, .1, 7.2), CLOTH, DRED, .02), [box(s, (e*8+.3*k, 5.02, 3.6), (.1, .1, 7.2), CLOTH, shade(DRED, .7)) for k in (-1, 0, 1)]) for e in (-1, 1)]
    for r_ in range(3):
        for i in range(5): x = -7.2+3.6*i; sofa(s, c, x, -1.6+1.9*r_, math.pi, (DRED, SEA)[(i+r_) % 2], 2.6)
    hbox(s, c, (11, 3, 0), (13, 4.2, 1.), PAINT, DRED, .03); [box(s, (12+a*.9, 3.6+b*.5, 1.7), (.06, .06, 1.4), PAINT, BRASS) for a in (-1, 1) for b in (-1, 1)]; box(s, (12, 3.6, 2.45), (2.1, 1.3, .16), PAINT, DRED, .03); q = random.Random(2); [cabin.blob(s, (12+q.uniform(-.8, .8), 3.6+q.uniform(-.45, .45), 1.06+q.uniform(0, .5)), (.09, .09, .08), PAINT, (.8, .7, .42), 1, 6) for _ in range(70)]; T_(s, 'POPCORN', .4, (12, 2.98, .55), YEL); T_(s, 'SALTY OR LOUD', .16, (12, 2.98, .22), WHT); notice(s, -11, -2.2, 'THE PICTURES', 'TONIGHT: THIS SHIP, AGAIN', 'THE TRAM IS NOT PART OF THE FILM')
def robot(s, k, i, tall=1.):
    box(s, (0, 0, .12), (.6, .7, .24), PAINT, BLK, .04); box(s, (0, 0, .8*tall), (.62, .5, 1.*tall), PAINT, k, .08); z = 1.35*tall; cyl(s, (0, 0, z-.06), (0, 0, z+.1), .1, None, 10, MECH, STEEL); box(s, (0, 0, z+.32), (.52, .44, .44), PAINT, CREAM, .06); box(s, (0, -.225, z+.34), (.4, .02, .18), PAINT, BLK); [cyl(s, (e*.09, -.236, z+.34), (e*.09, -.245, z+.34), .045, None, 10, BAY if i % 4 else GREEN, OFF) for e in (-1, 1)]; [(cyl(s, (e*.38, 0, 1.15*tall), (e*.42, -.1, .55*tall), .07, None, 8, PAINT, STEEL), cabin.blob(s, (e*.42, -.1, .5*tall), (.09, .09, .1), PAINT, BLK, 1, 8)) for e in (-1, 1)]; cyl(s, (.15, 0, z+.54), (.15, 0, z+.8), .015, None, 5, PAINT, STEEL); cabin.blob(s, (.15, 0, z+.82), (.04,)*3, RED if i % 3 else GREEN, OFF, 1, 8)
def robots(s, c):
    n = 0
    for r_ in range(3):
        for i in range(10):
            x = -15.3+3.4*i; y = -.6+2.3*r_; n += 1; plate_(s, x-.8, y-.8, x+.8, y+.8, YEL if (i+r_) % 2 else WHT); plate_(s, x-.7, y-.7, x+.7, y+.7, (.12, .14, .16), .016)
            if n in (7, 14): T_(s, 'OUT', .3, (x, y+.7, .3), YEL); continue
            old = s.M; s.mat(old @ M.Translation((x, y, 0))); robot(s, K_[n % 6], n, 1+.25*(n % 3)); s.mat(old); box(c, (x, y, 1.), (.7, .7, 2.)); box(s, (x, y+.75, .5), (.3, .1, 1.), PAINT, GREY); box(s, (x, y+.69, .9), (.1, .02, .06), GREEN)
    d = proto('Dancer'); robot(d, PINK, 1, 1.1); lathe(d, (0, 0, .55), [(.75, 0), (.34, .3)], 18, CLOTH, PINK, False); item('Spin_Y_21_Dancer', d, (1.7, -3.3, .02)); box(c, (1.7, -3.3, 1), (.8, .8, 2)); notice(s, -3.4, -2.9, 'ROBOTS, RESTING', 'DO NOT WAKE.  DO NOT DUST', 'NUMBER 7 IS OUT.  LOOK BUSY')
K_ = [ORANGE, SEA, LAG, YEL, LILAC, DRED]
def gnome(s, c):
    z = .5; box(s, (3, 1.4, .25), (6.4, 6., .5), PAINT, WOOD, .02); box(c, (3, 1.4, 4.), (6.4, 6., 8.)); [box(s, (3+a*3.05, 1.4+b*2.85, 4.4), (.3, .3, 7.8), PAINT, WOOD) for a in (-1, 1) for b in (-1, 1)]; [box(s, (3, 4.25, 1.3+1.1*i), (6., .1, .7), PAINT, shade(WOOD, .9)) for i in range(7)]; [box(s, (3+e*3.05, 1.4, zz), (.12, 5.6, .4), PAINT, WOOD) for e in (-1, 1) for zz in (2., 5., 8.1)]
    [cabin.blob(s, (3+e*.8, -.1, z+.35), (.62, 1., .45), PAINT, BLK, 1, 16) for e in (-1, 1)]; lathe(s, (3, 1.2, z+.3), [(1.3, 0), (1.75, .9), (1.8, 1.8), (1.5, 3.), (.9, 3.8)], 32, PAINT, (.08, .20, .50)); lathe(s, (3, 1.2, z+1.75), [(1.82, 0), (1.86, .1), (1.86, .4), (1.8, .5)], 32, PAINT, BLK, False); box(s, (3, -.68, z+2.), (.7, .12, .6), PAINT, BRASS, .04)
    cabin.blob(s, (3, 1.1, z+4.5), (1.05, 1., 1.), PAINT, (.80, .55, .42), 1, 24); cabin.blob(s, (3, -.02, z+4.5), (.3, .32, .28), PAINT, (.85, .45, .38), 1, 16); [cabin.blob(s, (3+e*.38, .16, z+4.85), (.12, .08, .15), PAINT, BLK, 1, 10) for e in (-1, 1)]; cabin.blob(s, (3, .35, z+3.45), (.95, .7, 1.3), CLOTH, WHT, 1, 20); lathe(s, (3, 1.2, z+4.95), [(1.2, 0), (1.05, .4), (.55, 1.9), (.12, 3.1), (0, 3.2)], 30, PAINT, DRED); [cabin.blob(s, (3+e*1.75, .5, z+2.5), (.42, .55, 1.), PAINT, (.08, .20, .50), 1, 14) for e in (-1, 1)]
    T_(s, 'THIS WAY UP', .42, (3, -1.62, .25), DRED); notice(s, -2.8, -2.2, 'ONE GNOME', 'ORDERED: 90 CM', 'DELIVERED: 9 M.  RETURNS: NO'); q = random.Random(4); [stores.gnome(s, q.uniform(-16, -5), q.uniform(-1.5, 4.5), 0, q.uniform(-.6, .6)) for i in range(26)]; [box(s, (9.5+1.4*i, 3.6, .55), (1.2, 1.2, 1.1), PAINT, WOOD, .02) for i in range(5)]; box(c, (12.3, 3.6, .6), (7, 1.2, 1.2)); T_(s, 'SPARE HATS', .3, (12.3, 2.98, .6), WHT); mach.chest(s, 8, -1., -.2)
SCENES = [pipes_, pitch, parcels, depot, wool, sofas] if STAR else [bales, karts, xmas, pictures, robots, gnome]
for i, (c, fn) in enumerate(zip(SL, SCENES)): FRAME = M.Translation(P3(12.2, c, F)) @ M.Rotation(A_IN, 4, 'Z'); place(pr, FRAME, fn)
# the tram: under its rail, clear of the catwalks
tr = proto('Tram'); tr.mat(M.Rotation(math.pi/2, 4, 'Z')); tram(tr, 16., DRED if STAR else (.08, .20, .46)); tr.mat(M()); ITEMS.append((f'Slide_Z_1_12800_Tram', tr, M.Translation(P3(12.4, (YA+YB)/2, C-3.62-6.86))))
for i, c in enumerate(SL):                                                                 # small life on the gallery
    q = [lambda s, c_: bench(s, c_, 0, 0), lambda s, c_: cabin.plant(s, 0, 0, 0, 1.4, R), lambda s, c_: bench(s, c_, 0, 0), lambda s, c_: pods.bucket(s, 0, 0, YEL)][i % 4]; place(pr, M.Translation(P3(3.05 if i % 2 == 0 else 3.3, c-6, G)) @ M.Rotation(math.pi/2, 4, 'Z'), q)
    if i % 2: place(pr, M.Translation(P3(20.4, c-9, G)), lambda s, c_: mach.chest(s, 0, 0, sx*1.57))
SOCK += [(f'Light_Bay_{i}{k}', P3(x, c+d, z)) for i, c in enumerate(SL) for k, (x, d, z) in enumerate(((9.5, -11, 7.), (9.5, 11, 7.), (12, 0, -2.6)))]
masts(pr, SOCK, [P3(21.4, y, F) for y in ((-168.4, -22.) if STAR else (-168.3, -24., 126.))], P3(10, -20, F), 5.)
escape.fit('spine', [sh, gal, mc, pr], SOCK, sx)
for y in SL:                                                                                # the windows of the main corridor
    for d in H['win']: T = escape.frame((sx*X0, y+d, G), (sx, 0)); w = H['win_w']/2; n = escape.cut(sh, T, (-w, -.1, H['win_z'][0]), (w, .28, H['win_z'][1])); assert n, (y, d); escape.report([sh, gal, mc, pr], T, (-w, -1., H['win_z'][0]), (w, .28, H['win_z'][1]), f'window {y+d}')

# ================================================================== -> BLENDER
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
mc.fine = gal.fine = pr.fine = (0, 0); sh.fine = (22, 6); root = add('SpineBays'+SIDE, None); obs = [add(s.name+'_'+SIDE, mesh(s), root) for s in (sh, gal, mc, pr)]; made = []
for n, s, m in ITEMS: made.append(add(n+'_'+SIDE, mesh(s), root, m))
for n, p in SOCK: add(f'Socket_{n}_{SIDE}', None, root, M.Translation(p))
QUICK = REN and len(sys.argv) > 6; lo = SIDE.lower(); vis = list(bpy.data.objects)
if not QUICK: bake_ao(obs, made, 8, 32, .38)
print('tris', {o.name: len(o.data.polygons) for o in vis if o.data and len(o.data.polygons) > 2000}, 'nodes', len(vis), 'lights', len(SOCK)); export(f'{OUT}/interior_spine_{lo}.glb', vis, export_tangents=True)
croot = add('SpineCollisionRoot'+SIDE, None); cs = [croot, add('SpineCollision'+SIDE, mesh(col, True), croot)]; export(f'{OUT}/interior_spine_{lo}_collider.glb', cs, export_materials='NONE'); print('collider faces', len(cs[1].data.polygons))
a, b = sorted((sx*(X0-.4), sx*X1)); json.dump(dict(name='spine_bays_'+lo, label='Spine cargo bays, '+('starboard' if STAR else 'port'), file=f'interior_spine_{lo}.glb', collider=f'interior_spine_{lo}_collider.glb', min=[a, F, -YB], max=[b, C, -YA], lights=[]), open(f'{OUT}/hall_spine_{lo}.json', 'w'))
for o in cs: bpy.data.objects.remove(o)
if REN:
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND').inputs[0].default_value = (.055, .06, .065, 1)
    for n, p in SOCK: l = bpy.data.lights.new('l', 'POINT'); l.energy = 2200 if 'Bay' in n else 200; l.color = (1, .92, .8); l.shadow_soft_size = .5; add('l', l, None, M.Translation(p))
    cam = add('c', bpy.data.cameras.new('c')); cam.data.clip_start = .05; sc.camera = cam; sc.render.resolution_x, sc.render.resolution_y = (800, 480) if QUICK else (1600, 960); sc.cycles.samples = 8 if QUICK else 32; sc.cycles.max_bounces = 4; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = .3
    VW = {'long': (P3(5, -169, 1.7), P3(12, -100, -2), 14), 'door': (P3(3, 2, 1.7), P3(20, 2, 2.5), 14), 'cat': (P3(11, 2.5-1, 1.7), P3(14, 40, -4), 14), 'end': (P3(12, 112, 1.7), P3(13, 128, 3), 14), 'out': (P3(20, -60, 1.7), P3(5, -30, -3), 14)}
    VW.update({f's{i+1}': (P3(5.9, c-9, 1.9), P3(13.5, c+2, -9.5), 14) for i, c in enumerate(SL)}); VW.update({f'f{i+1}': (P3(7.5, c-13, F+1.8), P3(14, c+1, F+2.4), 14) for i, c in enumerate(SL)}); VW.update(escape.VIEWS)
    for k in (sys.argv[5].split(',') if len(sys.argv) > 5 and sys.argv[5] else VW): p, t, f = VW[k]; p, t = V(p), V(t); cam.matrix_local = M.Translation(p) @ (t-p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); cam.data.lens = f; sc.render.filepath = f'{REN}/sb_{k}{lo}.png'; bpy.ops.render.render(write_still=True)
