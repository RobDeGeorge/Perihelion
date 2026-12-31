"""Draws every display on the ship into two emissive pictures, four cells of 512 px across. The first holds rows 0 to 15 (8192 px, the largest size most graphics cards take), the second the rows after that. usage: from textures.py, or python screens.py <outdir>
CELLS gives each display's place (column, row from the top, width in cells); interior_kit.screen() looks them up by name."""
import re
import math, random
CELLS = {'ship': (0, 0, 2), 'nav': (2, 0, 2), 'reactor': (0, 1, 1), 'life': (1, 1, 1), 'radar': (2, 1, 1), 'comms': (3, 1, 1), 'rota': (0, 2, 2), 'planet': (2, 2, 1), 'log': (3, 2, 1),
         'flight': (0, 3, 2), 'decks': (2, 3, 1), 'drinks': (3, 3, 1), 'mail': (0, 4, 1), 'film': (1, 4, 1), 'service': (2, 4, 2),
         'helm': (0, 5, 2), 'guns': (2, 5, 1), 'orders': (3, 5, 1),
         'menu': (0, 6, 2), 'match': (2, 6, 2),
         'core': (0, 7, 2), 'loop': (2, 7, 2), 'alarms': (0, 8, 2), 'rods': (2, 8, 1), 'power': (3, 8, 1),
         'vitals': (0, 9, 2), 'body': (2, 9, 1), 'scan': (3, 9, 1),
         'crop': (0, 10, 2), 'water': (2, 10, 1), 'plant': (3, 10, 1),
         'cinema': (0, 11, 2), 'arcade': (2, 11, 1), 'arcade2': (3, 11, 1), 'stars': (0, 12, 2), 'juke': (2, 12, 1), 'scores': (3, 12, 1),
         'turbine': (0, 13, 2), 'vibes': (2, 13, 1), 'jobs': (3, 13, 1),
         'ladder': (0, 14, 2), 'classes': (2, 14, 1), 'form': (3, 14, 1),
         'plan': (0, 15, 2), 'budget': (2, 15, 1), 'cards': (3, 15, 1),
         'cut': (0, 16, 2), 'print': (2, 16, 1), 'scope': (3, 16, 1), 'bots': (0, 17, 2), 'draw': (2, 17, 1), 'weld': (3, 17, 1),
         'covers': (0, 18, 2), 'oven': (2, 18, 1), 'larder': (3, 18, 1),
         'atlas': (0, 19, 2), 'seen': (2, 19, 1), 'shower': (3, 19, 1),
         'stock': (0, 20, 2), 'order': (2, 20, 1), 'tally': (3, 20, 1),
         'pods': (0, 21, 2), 'muster': (2, 21, 1), 'podnav': (3, 21, 1),
         'suits': (0, 22, 2), 'airlock': (2, 22, 1), 'outside': (3, 22, 1),
         'elements': (0, 23, 2), 'spectrum': (2, 23, 1), 'gerald': (3, 23, 1), 'cultures': (0, 24, 1),
         'nora': (1, 24, 2), 'heat': (3, 24, 1), 'work': (0, 25, 2), 'queue': (2, 25, 1), 'weather': (3, 25, 1),
         'sim': (0, 26, 2), 'flyers': (2, 26, 1), 'landings': (3, 26, 1),
         'myday': (0, 27, 2), 'letters': (2, 27, 1), 'sleep': (3, 27, 1),
         'mission': (0, 28, 2), 'theplan': (2, 28, 1), 'questions': (3, 28, 1),
         'allship': (0, 29, 2), 'where': (2, 29, 1), 'callers': (3, 29, 1),
         'caplog': (0, 30, 2), 'todo': (2, 30, 1), 'fishes': (3, 30, 1)}
ROWS, MORE, N = 16, 15, 512                                            # rows in the first picture, rows in the second, size of a cell
CY, AM, GR, WH, RD = (80, 205, 255), (255, 158, 48), (90, 240, 140), (225, 236, 240), (255, 70, 45)
lerp_ = lambda a, b, t: a+(b-a)*t
dim = lambda c, k: tuple(int(v*k) for v in c)

def draw(path):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    import numpy as np
    assert len({q[:2] for q in CELLS.values()}) == len(CELLS); src = open(__file__).read(); names = re.findall(r"'(\w+)': \(\d+, \d+, \d\)", src); assert len(names) == len(set(names)), 'a display name is used twice'
    A = Image.new('RGB', (4*N, (ROWS+MORE)*N), (0, 0, 0)); rnd = random.Random(12); F = {}
    def font(z): return F.setdefault(z, ImageFont.load_default(z))
    class P:                                                         # one display, drawn in its own pixel space
        def __init__(p, name, title, c, tag=''):
            p.name = name; p.c = c; x, y, w = CELLS[name]; p.o = (x*N, y*N); p.w, p.h = w*N-12, N-12; p.im = Image.new('RGB', (p.w, p.h), dim(c, .035)); p.d = ImageDraw.Draw(p.im)
            for yy in range(0, p.h, 4): p.d.line((0, yy, p.w, yy), dim(c, .05))
            if title: p.d.rectangle((0, 0, p.w, 40), dim(c, .75)); p.t(14, 7, title, 24, (6, 10, 12)); p.t(p.w-14, 9, tag, 20, (6, 10, 12), 'ra')
            p.d.rectangle((0, 0, p.w-1, p.h-1), outline=dim(c, .5), width=2)
        def t(p, x, y, s, z=18, c=None, a='la'): p.d.text((x, y), str(s), font=font(z), fill=c or p.c, anchor=a)
        def l(p, pts, c=None, w=2): p.d.line([tuple(q) for q in pts], c or p.c, w, 'curve')
        def bar(p, x, y, w, h, k, c=None): p.d.rectangle((x, y, x+w, y+h), dim(c or p.c, .16)); p.d.rectangle((x, y, x+max(1, w*k), y+h), c or p.c)
        def box(p, x, y, w, h, c=None, f=None): p.d.rectangle((x, y, x+w, y+h), fill=f, outline=c or dim(p.c, .5), width=2)
        def graph(p, x, y, w, h, c, j=.12, base=.5):
            p.box(x, y, w, h); v = base; pts = []
            for k in range(1, 5): p.l([(x, y+h*k/5), (x+w, y+h*k/5)], dim(p.c, .15), 1)
            for i in range(0, int(w), 4): v = min(.93, max(.07, v+rnd.uniform(-j, j)*.5+(base-v)*.08)); pts.append((x+i, y+h*(1-v)))
            p.l(pts, c)
        def done(p): A.paste(p.im, (p.o[0]+6, p.o[1]+6))

    # ---- ship status: side view and plan view
    p = P('ship', 'ISV PERIHELION   SHIP STATUS', CY, 'ALL DECKS')
    side = [(960, 172), (840, 146), (742, 128), (722, 92), (690, 84), (668, 118), (590, 134), (560, 150), (330, 150), (318, 122), (210, 116), (150, 132), (60, 140), (60, 196), (150, 206), (318, 214), (560, 196), (640, 204), (668, 236), (762, 234), (790, 206), (900, 192)]
    plan = [(960, 350), (860, 312), (700, 276), (600, 284), (560, 322), (330, 326), (300, 296), (200, 288), (190, 262), (70, 262), (70, 290), (120, 306), (120, 394), (70, 410), (70, 438), (190, 438), (200, 412), (300, 404), (330, 374), (560, 378), (600, 416), (700, 424), (860, 388)]
    for q in (side, plan): p.d.polygon(q, fill=dim(CY, .13)); p.l(q+q[:1], CY, 3)
    for a, b, c, y0, y1 in ((740, 662, AM, 90, 234), (560, 334, GR, 152, 196), (318, 160, RD, 120, 210)): p.d.rectangle((b, y0, a, y1), outline=dim(c, .9), width=2)
    for x in range(345, 555, 30): p.l([(x, 152), (x, 196)], dim(GR, .5), 1); p.l([(x, 328), (x, 372)], dim(CY, .5), 1)
    for x in range(620, 940, 12):
        for y in range(142, 200, 9):
            if y > 128+(x-740)*.22+16 and rnd.random() < .5: p.d.rectangle((x, y, x+4, y+3), dim(WH, .8))
    for tx, ty, s, x, y, c in ((760, 52, 'BRIDGE', 700, 90, WH), (800, 246, 'HANGAR', 716, 228, AM), (420, 100, 'CARGO  84%', 440, 152, GR), (180, 62, 'REACTOR  NOMINAL', 240, 122, WH), (20, 222, 'MAIN ENGINES 1-7', 66, 180, WH)): p.l([(tx+4, ty+22 if ty < y else ty), (x, y)], dim(c, .7), 1); p.t(tx, ty, s, 18, c)
    for i, (s, k, c) in enumerate((('HULL', .98, GR), ('AIR', .96, GR), ('POWER', .81, GR), ('SHIELD', .64, AM), ('WATER', .73, GR))): x = 24+i*196; p.t(x, 452, s, 18, WH); p.t(x+168, 452, f'{int(k*100)}%', 18, c, 'ra'); p.bar(x, 476, 168, 10, k, c)
    p.done()
    # ---- star chart
    p = P('nav', 'NAVIGATION   COURSE PLOT', AM, 'LEG 7 OF 12')
    for i in range(13): x = 40+i*50; p.l([(x, 60), (x, 480)], dim(AM, .13), 1)
    for i in range(9): y = 72+i*50; p.l([(20, y), (680, y)], dim(AM, .13), 1)
    for _ in range(170): x, y, r = rnd.uniform(20, 680), rnd.uniform(60, 480), rnd.choice((1, 1, 1, 2, 3)); p.d.ellipse((x-r, y-r, x+r, y+r), dim(rnd.choice((WH, AM, CY)), rnd.uniform(.3, .9)))
    trk = [(70+560*u, 430-300*u-90*math.sin(u*4.2)) for u in [i/40 for i in range(41)]]; p.l(trk[:26], WH, 3)
    for a, b in zip(trk[25::2], trk[26::2]): p.l([a, b], AM, 3)
    for k, s in ((0, 'TARN GATE'), (12, 'HESPER'), (25, 'PERIHELION'), (33, 'CORVUS RELAY'), (40, 'MERIDIAN')): x, y = trk[k]; r = 9; dx, dy, an = {0: (16, 8, 'la'), 12: (16, 8, 'la'), 25: (-8, -38, 'ra'), 33: (0, 18, 'ma'), 40: (12, -40, 'ra')}[k]; p.d.ellipse((x-r, y-r, x+r, y+r), outline=CY if k == 25 else AM, width=3); p.t(x+dx, y+dy, s, 18, CY if k == 25 else WH, an)
    p.box(700, 60, 290, 420); [(p.t(714, 72+i*46, a, 17, dim(AM, .75)), p.t(976, 70+i*46, b, 21, WH, 'ra')) for i, (a, b) in enumerate((('HEADING', '041.7 M 12'), ('SPEED', '0.312 C'), ('RANGE', '4.18 LY'), ('ARRIVAL', '61 D 07 H'), ('DRIFT', '+0.0021'), ('BURN IN', '02:14:38'), ('FUEL', '71.4%'), ('FIX', '9 STARS')))]; p.graph(714, 440, 262, 32, GR, .3)
    p.done()
    # ---- reactor
    p = P('reactor', 'REACTOR', AM, 'CORE 1'); cx, cy = 160, 190
    for r, c, w in ((118, AM, 3), (96, dim(AM, .5), 2), (62, WH, 3), (34, AM, 10)): p.d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=c, width=w)
    for i in range(12): a = math.pi*i/6; p.l([(cx+64*math.cos(a), cy+64*math.sin(a)), (cx+94*math.cos(a), cy+94*math.sin(a))], GR if i != 4 else RD, 7)
    p.t(cx, cy, '81', 30, WH, 'mm')
    for i, (a, b) in enumerate((('OUTPUT', '1.62 TW'), ('CORE', '4,210 K'), ('COOLANT', '1,200 K'), ('FIELD', '12.4 T'), ('PUMPS', '4 OF 4'))): p.t(300, 62+i*50, a, 15, dim(AM, .7)); p.t(300, 78+i*50, b, 23, WH)
    for i in range(7): k = (.8, .8, .79, .82, .8, .62, .8)[i]; x = 26+i*66; p.d.rectangle((x, 350, x+40, 450), dim(AM, .14)); p.d.rectangle((x, 450-100*k, x+40, 450), AM if i != 5 else RD); p.t(x+20, 458, i+1, 20, WH, 'ma')
    p.t(26, 324, 'THRUSTERS', 16, dim(AM, .7)); p.done()
    # ---- life support
    p = P('life', 'LIFE SUPPORT', GR, 'DECK 1-38')
    for i, (a, b, u, c, k) in enumerate((('OXYGEN', '20.9', '%', GR, .7), ('PRESSURE', '101.2', 'kPa', GR, .6), ('CO2', '612', 'ppm', GR, .3), ('TEMP', '19.5', 'C', AM, .5), ('HUMIDITY', '43', '%', GR, .45))):
        y = 54+i*88; p.t(18, y, a, 17, dim(GR, .7)); p.t(18, y+20, b, 40, WH); p.t(140, y+38, u, 18, c); p.graph(206, y+4, 276, 66, c, .10, k)
    p.done()
    # ---- radar
    p = P('radar', 'CONTACTS', GR, '500 KM'); cx, cy = 250, 268
    yy, xx = np.mgrid[:p.h, :p.w]; d = np.hypot(xx-cx, yy-cy); an = (np.arctan2(yy-cy, xx-cx)+.9) % (2*np.pi); im = np.asarray(p.im).astype(float); im += (np.clip(1-an/1.3, 0, 1)*(d < 208)*(yy > 42))[..., None]*np.array(GR)*.40; p.im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); p.d = ImageDraw.Draw(p.im)
    for r in (52, 104, 156, 208): p.d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=dim(GR, .6), width=2); p.t(cx+4, cy-r+2, r*500//208, 13, dim(GR, .7))
    for a in range(0, 360, 30): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); p.l([(cx+(0 if a % 90 == 0 else 196)*c, cy+(0 if a % 90 == 0 else 196)*s), (cx+208*c, cy+208*s)], dim(GR, .4), 1)
    p.d.polygon([(cx, cy-13), (cx+8, cy+10), (cx-8, cy+10)], WH)
    for x, y, s, c in ((330, 140, 'KESTREL 2', CY), (352, 178, 'KESTREL 6', CY), (128, 214, 'ORE HAULER', AM), (210, 412, 'UNKNOWN', RD), (392, 330, 'BUOY 14', WH)): p.d.rectangle((x-6, y-6, x+6, y+6), outline=c, width=3); p.t(x+12, y-9, s, 15, c)
    p.done()
    # ---- comms
    p = P('comms', 'COMMS', CY, 'SECURE'); p.box(16, 54, 468, 150)
    p.l([(18+i, 129-60*math.sin(i*.21)*math.sin(i*.013+.3)**2*math.cos(i*.047)-6*math.sin(i*.9)) for i in range(464)], WH, 2)
    for i in range(46): k = max(.04, math.exp(-((i-14)/6)**2)+.6*math.exp(-((i-33)/4)**2)+rnd.uniform(0, .18)); x = 18+i*10; p.d.rectangle((x, 300-80*min(1, k), x+6, 300), CY if i % 3 else dim(CY, .6))
    for i, (a, b, c) in enumerate((('CH 1  FLIGHT CONTROL', 'OPEN', GR), ('CH 2  BRIDGE', 'OPEN', GR), ('CH 3  ENGINEERING', 'HOLD', AM), ('CH 4  RELAY CORVUS', '-41 dB', CY), ('CH 5  EMERGENCY', 'CLEAR', GR))): p.t(18, 318+i*35, a, 20, WH); p.t(484, 318+i*35, b, 20, c, 'ra')
    p.done()
    # ---- duty rota
    p = P('rota', 'DUTY ROTA', AM, 'WEEK 31'); X = (20, 220, 410, 524, 638, 752, 866)
    for x, s in zip(X, ('CREW', 'POST', 'MON', 'TUE', 'WED', 'THU', 'FRI')): p.t(x, 54, s, 19, AM)
    for i, (a, b) in enumerate((('A. OKORO', 'ENGINES'), ('M. LINDQVIST', 'FLIGHT DECK'), ('T. HARADA', 'MEDBAY'), ('J. VARGA', 'CARGO'), ('S. ADEYEMI', 'NAVIGATION'), ('P. NOVAK', 'GALLEY'), ('R. CASTELLAN', 'HANGAR'), ('E. BRANDT', 'REACTOR'), ('K. TAMSIN', 'COMMS'))):
        y = 86+i*44; p.d.rectangle((8, y-4, p.w-8, y+34), dim(AM, .10 if i % 2 else .05)); p.t(20, y+3, a, 21, WH); p.t(220, y+3, b, 19, dim(WH, .7))
        for j, x in enumerate(X[2:]): s, c = (('EARLY', CY), ('LATE', AM), ('NIGHT', (120, 110, 255)), ('OFF', None))[(i*2+j//2) % 4]; p.d.rectangle((x-6, y, x+98, y+29), dim(c, .75) if c else dim(WH, .10)); p.t(x+46, y+15, s, 17, (8, 10, 14) if c else dim(WH, .5), 'mm')
    p.done()
    # ---- outside camera: planet, rings of light, stars
    p = P('planet', '', CY); xx, yy = np.meshgrid(np.arange(p.w), np.arange(p.h)); X_, Y_ = (xx-330)/300, (yy-420)/300; r2 = X_**2+Y_**2; z = np.sqrt(np.clip(1-r2, 0, 1)); g = np.random.default_rng(5)
    from scipy.ndimage import gaussian_filter
    n1 = gaussian_filter(g.standard_normal((p.h, p.w)), (6, 34)); n1 /= np.abs(n1).max(); n2 = gaussian_filter(g.standard_normal((p.h, p.w)), 14); n2 /= np.abs(n2).max(); lat = Y_*9+n1*3+n2; band = .5+.5*np.sin(lat*2.2)
    light = np.clip(-.55*X_-.55*Y_+.62*z, 0, 1); col = (np.array([.92, .62, .36])*band[..., None]+np.array([.45, .22, .16])*(1-band[..., None]))*light[..., None]*1.15; im = np.where((r2 < 1)[..., None], col, 0.); halo = np.clip(1-(np.sqrt(r2)-1)*14, 0, 1)*(r2 >= 1)*np.clip(-.7*X_-.7*Y_, 0, 1); im += halo[..., None]*np.array([.5, .55, .8])*.7
    st = (g.random((p.h, p.w)) > .9975)*(r2 > 1.03)*g.uniform(.3, 1, (p.h, p.w)); im += st[..., None]; im *= (.86+.14*(yy % 3 > 0))[..., None]; p.im = Image.fromarray((np.clip(im, 0, 1)*255).astype(np.uint8)); p.d = ImageDraw.Draw(p.im)
    p.t(16, 12, 'EXT CAM 04', 22, WH); p.t(484, 12, 'LIVE', 22, RD, 'ra'); p.t(16, 466, 'HESPER   RANGE 212,400 KM', 18, WH)
    for a, b in ((180, 200), (300, 200), (180, 300), (300, 300)): sx, sy = (1 if a == 180 else -1), (1 if b == 200 else -1); p.l([(a+24*sx, b), (a, b), (a, b+24*sy)], dim(WH, .8), 2)
    p.done()
    # ---- system log
    p = P('log', 'SYSTEM LOG', GR, 'DECK NET')
    for i, (a, b, c) in enumerate((('14:02', 'AIRLOCK 23P SEALED', GR), ('14:03', 'LIFT 2 CALLED DECK 9', GR), ('14:07', 'FILTER 11 AT 82%', AM), ('14:07', 'WORK ORDER 4471 RAISED', GR), ('14:12', 'KESTREL 3 FUELLED', GR), ('14:15', 'PUMP 6 VIBRATION HIGH', AM), ('14:15', 'PUMP 6 STANDBY ON', GR), ('14:21', 'MESSAGE FOR R. CASTELLAN', CY), ('14:26', 'GALLEY: SOUP AGAIN', CY), ('14:31', 'STARBOARD GUNS TESTED', GR), ('14:38', 'CAT SEEN IN DUCT 18', AM), ('14:40', 'NO FAULTS', GR))): p.t(14, 54+i*34, a, 18, dim(GR, .6)); p.t(78, 54+i*34, b, 19, c)
    p.d.rectangle((14, 468, 28, 488), GR); p.done()
    # ---- flight operations: pads as built in the hangar
    p = P('flight', 'FLIGHT OPERATIONS', CY, 'BAY DOORS CLEAR'); X = (20, 110, 330, 540, 760)
    for x, s in zip(X, ('PAD', 'CRAFT', 'STATUS', 'FUEL', 'CREW')): p.t(x, 54, s, 18, dim(CY, .7))
    for i, (a, b, c, f, w) in enumerate((('KESTREL 1', 'READY', GR, .97, 'LINDQVIST'), ('CLEAR', 'OPEN', CY, 0, ''), ('KESTREL 2', 'LOADING', AM, .88, 'CASTELLAN'), ('KESTREL 3', 'READY', GR, 1., 'OYELARAN'), ('KESTREL 4', 'SERVICE', RD, .31, 'UNASSIGNED'), ('CLEAR', 'OPEN', CY, 0, ''))):
        y = 84+i*50; p.box(8, y, p.w-18, 44, dim(CY, .25), dim(CY, .08)); p.d.rectangle((14, y+6, 52, y+38), dim(c, .8)); p.t(33, y+22, i+1, 24, (6, 10, 12), 'mm'); p.t(110, y+10, a, 22, WH if f else dim(WH, .4)); p.t(330, y+10, b, 22, c)
        if f: p.bar(540, y+14, 180, 16, f, c); p.t(760, y+10, w, 21, WH)
    p.t(20, 398, 'LAUNCH QUEUE', 18, dim(CY, .7)); p.t(20, 424, 'KESTREL 1   T-00:12:40', 28, WH); p.t(20, 460, 'WIND NIL   FIELD STABLE   DEBRIS LOW', 18, GR); p.graph(560, 398, 426, 88, CY, .16); p.done()
    # ---- deck list, for lifts
    p = P('decks', 'DECKS', AM, 'LIFT'); L = ((1, 'BRIDGE'), (3, 'OPERATIONS, OBSERVATION'), (4, 'CREW CABINS, OFFICES'), (5, 'COMPUTERS, REACTOR'), (7, 'OFFICER CABINS, GYM'), (8, 'CREW CABINS, LOUNGES'), (9, 'HYDROPONICS'), (10, 'MEDBAY'), (11, 'CREW CABINS'), (12, 'MESS HALL'), (23, 'MAIN DECK'), (24, 'LOWER MAIN DECK'), (35, 'PILOT QUARTERS'), (36, 'FLIGHT CONTROL'), (38, 'HANGAR'))
    for i, (n, s) in enumerate(L): y = 50+i*30; p.d.rectangle((14, y, 70, y+25), dim(AM, .3)); p.t(42, y+12, n, 20, WH, 'mm'); p.t(86, y+1, s, 20, WH)
    p.l([(440, 60), (440, 480)], dim(AM, .5), 6); [p.d.polygon([(420, a), (460, a), (440, b)], AM) for a, b in ((90, 60), (450, 480))]; p.done()
    # ---- drinks machine
    p = P('drinks', 'HOT DRINKS', AM, '92 C')
    for i, (s, c) in enumerate((('COFFEE', AM), ('TEA', GR), ('COCOA', (220, 110, 60)), ('BROTH', (255, 200, 90)), ('WATER', CY), ('CLEAN', RD))): x, y = 14+(i % 2)*240, 56+(i//2)*144; p.box(x, y, 226, 130, c, dim(c, .22)); p.t(x+113, y+92, s, 32, WH, 'mm'); p.d.rounded_rectangle((x+88, y+20, x+130, y+62), 6, outline=c, width=5); p.d.arc((x+122, y+28, x+148, y+54), -90, 90, c, 5)
    p.done()
    # ---- personal mail, film
    p = P('mail', 'MESSAGES', CY, '3 NEW')
    for i, (a, b, c) in enumerate((('HOME', 'Happy birthday from all of us!', CY), ('QUARTERMASTER', 'Your boots have arrived', CY), ('T. HARADA', 'Card game tonight, deck 8?', CY), ('SHIP NOTICES', 'Water limits end on Friday', None), ('HOME', 'Photos from the lake', None), ('MEDBAY', 'Checkup booked for Tuesday', None))): y = 52+i*73; p.box(10, y, 480, 66, dim(CY, .3), dim(CY, .16 if c else .05)); p.d.ellipse((22, y+24, 38, y+40), fill=c or dim(CY, .2)); p.t(54, y+8, a, 20, WH if c else dim(WH, .6)); p.t(54, y+35, b, 18, dim(WH, .75 if c else .45))
    p.done()
    p = P('film', '', AM); im = np.zeros((p.h, p.w, 3)); yy, xx = np.mgrid[:p.h, :p.w]; t = np.clip((yy-70)/260, 0, 1)[..., None]; im = np.array([.22, .10, .28])*(1-t)+np.array([1., .48, .16])*t; im[np.hypot(xx-330, yy-262) < 62] = (1, .86, .52)
    for k, (h, c) in enumerate(((300, (.45, .16, .20)), (345, (.25, .08, .14)), (395, (.07, .03, .06)))): rg = h+26*np.sin(xx/ (61-k*9)+k*2)+13*np.sin(xx/(23-k*3)+k); im[yy > rg] = c
    im[(yy < 62) | (yy > p.h-62)] = 0; p.im = Image.fromarray((im*230).astype(np.uint8)); p.d = ImageDraw.Draw(p.im); p.d.polygon([(118, 402), (124, 330), (118, 318), (128, 306), (138, 318), (132, 330), (142, 402)], (8, 4, 8)); p.t(250, 468, 'You came back for the ship.', 21, WH, 'mm'); p.bar(20, 488, 460, 5, .37, RD); p.done()
    # ---- fighter service sheet
    p = P('service', 'KESTREL 4   SERVICE', AM, 'WORK ORDER 4471'); q = lambda x, y: (300+x*40, 230-y*40)
    def line(pts, c=WH, w=3): p.l([q(*a) for a in pts], c, w)
    line([(5.2, .9), (4.4, 1.5), (3.2, 1.5), (2.2, .9), (1.8, 1.15), (-3.7, 1.15), (-4.9, 1.28), (-4.9, -1.28), (-3.7, -1.15), (1.8, -1.15), (2.2, -.9), (3.2, -1.5), (4.4, -1.5), (5.2, -.9), (5.2, .9)]); line([(-4.9, .35), (-5.4, .6), (-6.6, 1.), (-6.6, -1.), (-5.4, -.6), (-4.9, -.35)], RD, 4); line([(-2.4, 1.15), (-2.4, -1.15)], AM); line([(.2, 1.15), (.2, -1.15)], AM)
    line([(-2.1, 3.75), (1.4, 3.75), (3., 0), (1.4, -3.35), (-2.1, -3.35), (-3.7, 0), (-2.1, 3.75)], CY, 2); [line([(-.35, 0), a], dim(CY, .5), 1) for a in ((-2.1, 3.75), (1.4, 3.75), (3., 0), (1.4, -3.35), (-2.1, -3.35), (-3.7, 0))]
    for a, b, s, x, y, c in ((34, 440, 'MAIN BELL: CRACKED', -6, -1, RD), (360, 440, 'BOOSTERS: OK', .5, -1.15, GR), (360, 52, 'SOLAR CELLS: 94%', 1.4, 3.6, CY)): p.t(a, b, s, 20, c); p.l([(a+60, b if b > 200 else b+24), q(x, y)], dim(c, .6), 1)
    p.box(600, 56, 390, 430)
    for i, (s, k) in enumerate((('DRAIN TANKS', 1), ('PULL MAIN BELL', 1), ('INSPECT INJECTORS', 1), ('FIT NEW BELL', 0), ('LEAK TEST', 0), ('REFUEL', 0), ('SIGN OFF', 0))): y = 72+i*46; p.box(616, y, 26, 26, AM, AM if k else None); p.t(660, y, s, 22, dim(WH, .5) if k else WH)
    p.t(616, 400, 'PARTS DUE', 17, dim(AM, .7)); p.t(616, 424, 'DECK 13 STORES  16:00', 24, WH); p.done()
    # ---- helm: attitude ball between speed and drift tapes, with the path ahead
    p = P('helm', 'HELM', CY, 'MANUAL   RCS ARMED'); cx, cy, r = 500, 268, 176; yy, xx = np.mgrid[:p.h, :p.w]; X_, Y_ = (xx-cx)/r, (yy-cy)/r; a = math.radians(-9); U_, V_ = X_*math.cos(a)+Y_*math.sin(a), -X_*math.sin(a)+Y_*math.cos(a); r2 = X_**2+Y_**2; z = np.sqrt(np.clip(1-r2, 0, 1)); lat = np.degrees(np.arcsin(np.clip(V_, -1, 1)))+7; lon = np.degrees(np.arctan2(U_, z))
    im = np.asarray(p.im).astype(float); ball = np.where((lat < 0)[..., None], np.array([22, 70, 100.]), np.array([92, 52, 14.]))*(.35+.75*z[..., None]); line = (np.abs((lat+7.5) % 15-7.5) < .5) | (np.abs((lon+15) % 30-15) < .5); ball[line] = ball[line]*.5+np.array([110, 130, 140])*.6; ball[np.abs(lat) < .8] = (235, 240, 245); im[r2 < 1] = ball[r2 < 1]; p.im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); p.d = ImageDraw.Draw(p.im)
    p.d.ellipse((cx-r, cy-r, cx+r, cy+r), outline=CY, width=3); p.l([(cx-90, cy), (cx-34, cy), (cx-34, cy+16)], AM, 5); p.l([(cx+90, cy), (cx+34, cy), (cx+34, cy+16)], AM, 5); p.d.rectangle((cx-4, cy-4, cx+4, cy+4), AM)
    for i in range(36): b = math.radians(i*10); k = 14 if i % 3 == 0 else 7; p.l([(cx+(r+6)*math.cos(b), cy+(r+6)*math.sin(b)), (cx+(r+6+k)*math.cos(b), cy+(r+6+k)*math.sin(b))], CY if i % 3 == 0 else dim(CY, .6))
    for x, s, v, st, c in ((40, 'SPEED  KM/S', 93512, 50, GR), (770, 'DRIFT  M/S', 12, 5, AM)):
        p.t(x, 54, s, 18, dim(c, .8)); p.box(x, 82, 170, 372)
        for i in range(-3, 4): y = 268+i*50; p.l([(x, y), (x+22, y)], c, 2); (p.t(x+158, y, v-i*st, 20, dim(WH, .7), 'rm') if i else None)
        p.box(x-8, 246, 186, 44, c, (6, 10, 12)); p.t(x+160, 268, f'{v:,}', 28, WH, 'rm')
    p.t(500, 470, 'PITCH -07.0    ROLL +09.0    YAW 041.7', 20, WH, 'ma'); p.done()
    # ---- gunnery: the ship's 14 turrets
    p = P('guns', 'GUNNERY', AM, 'SAFE'); hull = [(250, 60), (292, 150), (300, 230), (262, 250), (262, 360), (300, 380), (300, 440), (200, 440), (200, 380), (238, 360), (238, 250), (200, 230), (208, 150)]; p.d.polygon(hull, fill=dim(AM, .12)); p.l(hull+hull[:1], AM, 2)
    for i in range(14): sd = 1 if i % 2 == 0 else -1; row = i//2; y = (92, 134, 178, 222, 300, 392, 428)[row]; x = 250+sd*(18, 30, 40, 42, 16, 40, 40)[row]; c = RD if i == 9 else GR; p.d.ellipse((x-6, y-6, x+6, y+6), c); p.l([(x, y), (x+sd*18, y-12)], c, 3); tx = 340 if sd > 0 else 16; ty = 56+row*56; p.box(tx, ty, 146, 46, dim(c, .5), dim(c, .12)); p.t(tx+8, ty+4, f'T{i+1:02d}', 19, WH); p.t(tx+138, ty+6, 'JAMMED' if i == 9 else 'READY', 16, c, 'ra'); p.bar(tx+8, ty+32, 130, 6, (.98, .9, .86, .95, .7, .92, .88, .97, .8, .34, .9, .76, .93, .85)[i], c)
    p.t(250, 462, 'NO TARGETS', 24, GR, 'ma'); p.done()
    # ---- captain's orders
    p = P('orders', 'STANDING ORDERS', WH, 'WATCH B')
    for i, (a, b) in enumerate((('HOLD COURSE', 'Until Corvus relay'), ('WAKE THE CAPTAIN', 'For any contact inside 50 km'), ('THRUSTER 6', 'Keep below 65% until repaired'), ('KESTREL 4', 'Grounded. No exceptions.'), ('WATER', 'Limits end Friday 06:00'), ('THE CAT', 'Is not to sit on the helm'))): y = 54+i*72; p.t(20, y, i+1, 34, AM); p.t(60, y, a, 21, WH); p.t(60, y+28, b, 18, dim(WH, .65)); p.l([(16, y+60), (484, y+60)], dim(WH, .2), 1)
    p.done()
    # ---- the galley's menu
    p = P('menu', 'MESS   TODAY', AM, 'DAY 412   WATCH B')
    for c, (h, w, rows) in enumerate((('BREAKFAST', '06-09', (('Oat porridge', 310), ('Egg, more or less', 240), ('Toast and jam', 280))), ('LUNCH', '11-14', (('Noodle broth', 420), ('Deck 7 salad', 190), ('Flatbread', 350))), ('SUPPER', '17-21', (('Lentil stew', 560), ('Rice and greens', 430), ('Rolls', 220), ('Plum cake', 390))))):
        x = 18+c*326; on = c == 2; p.box(x, 56, 312, 330, AM if on else dim(AM, .4), dim(AM, .12) if on else None); p.t(x+14, 66, h, 28, WH if on else dim(WH, .6)); p.t(x+298, 72, w, 20, AM if on else dim(AM, .6), 'ra'); p.l([(x+14, 104), (x+298, 104)], dim(AM, .5), 1)
        for i, (a, k) in enumerate(rows): y = 116+i*66; p.t(x+14, y, a, 25, WH if on else dim(WH, .6)); p.bar(x+14, y+38, 200, 6, k/600, GR if on else dim(GR, .5)); p.t(x+298, y+30, f'{k} kcal', 17, dim(GR, 1 if on else .6), 'ra')
    p.box(18, 398, 964, 88, dim(CY, .6), dim(CY, .08)); p.t(34, 408, 'NOW SERVING', 19, CY); p.t(34, 434, 'Lentil stew.  Seconds after 19:30.', 26, WH); p.t(966, 412, 'QUEUE', 18, dim(WH, .7), 'ra'); p.t(966, 434, '4 MIN', 32, GR, 'ra'); p.done()
    # ---- a zero-g ball game
    p = P('match', 'ORBIT LEAGUE   SEMI-FINAL', GR, 'RECORDED 9 D AGO'); p.d.rectangle((14, 52, 986, 124), (10, 14, 16)); p.t(40, 64, 'HESPER MINERS', 34, AM); p.t(960, 64, 'TARN GATE', 34, CY, 'ra'); p.t(500, 58, '14 : 11', 50, WH, 'ma')
    x0, y0, x1, y1 = 40, 140, 960, 440
    for i in range(6): k = i/6*.42; p.box(x0+(x1-x0)*k, y0+(y1-y0)*k, (x1-x0)*(1-2*k), (y1-y0)*(1-2*k), dim(GR, .65-.09*i))
    for cx, cy in ((x0, y0), (x1, y0), (x0, y1), (x1, y1)): p.l([(cx, cy), (500+(cx-500)*.3, 290+(cy-290)*.3)], dim(GR, .45), 2)
    for cx, c in ((150, AM), (850, CY)): p.d.ellipse((cx-34, 230, cx+34, 350), outline=c, width=8)
    for i, (x, y, a, c) in enumerate(((330, 215, .5, AM), (420, 350, 2.4, AM), (560, 260, 4.1, AM), (250, 330, 1.2, AM), (640, 330, 3.0, CY), (700, 210, 5.4, CY), (510, 190, .9, CY), (780, 350, 2.0, CY))):
        R_ = lambda u, v: (x+u*math.cos(a)-v*math.sin(a), y+u*math.sin(a)+v*math.cos(a)); p.l([R_(-12, 0), R_(14, 0)], c, 14); p.l([R_(12, 0), R_(30, 12)], c, 6); p.l([R_(12, 0), R_(28, -16)], c, 6); p.l([R_(-12, 0), R_(-34, 10)], c, 7); p.l([R_(-12, 0), R_(-32, -10)], c, 7); hx, hy = R_(24, 0); p.d.ellipse((hx-9, hy-9, hx+9, hy+9), WH)
    for i in range(9): r = 3+i*.7; x, y = 455+i*13, 300-i*5; p.d.ellipse((x-r, y-r, x+r, y+r), dim(WH, .15+i*.09))
    p.t(40, 456, '3RD PERIOD   07:41', 24, WH); p.t(960, 456, 'Okafor to Lindqvist, off the wall', 24, dim(WH, .75), 'ra'); p.done()
    # ---- reactor control: core map
    p = P('core', 'CORE 1   CHANNEL MAP', AM, 'POWER 81%'); cx, cy, c_ = 250, 268, 19; rk = random.Random(41)
    for i in range(-10, 11):
        for j in range(-10, 11):
            if i*i+j*j > 108: continue
            x, y = cx+i*c_*1.02, cy+j*c_*1.02; h = max(0, 1-(i*i+j*j)/125)*.8+rk.uniform(-.10, .14); rod = i % 4 == 0 and j % 4 == 0; c = CY if rod else RD if (i, j) == (6, -3) else tuple(int(a*(1-h)+b*h) for a, b in zip((70, 40, 20), (255, 190, 70))); p.d.rectangle((x-8, y-8, x+8, y+8), fill=dim(c, .9) if not rod else (6, 10, 12), outline=c, width=2)
    p.l([(cx+6.6*c_, cy-3*c_), (500, 140), (520, 140)], RD, 2); p.t(528, 126, 'CHANNEL 16-07', 22, RD); p.t(528, 152, 'Flow low. Watch it.', 20, WH)
    for i, (a, b, k, c) in enumerate((('THERMAL', '1.62 TW', .81, AM), ('PEAK CHANNEL', '4,390 K', .88, AM), ('MEAN CHANNEL', '4,210 K', .84, AM), ('NEUTRON FLUX', '6.1 E14', .61, CY), ('FIELD', '12.4 T', .93, GR))): y = 196+i*46; p.t(528, y, a, 19, dim(WH, .7)); p.t(980, y-2, b, 23, WH, 'ra'); p.bar(528, y+28, 452, 7, k, c)
    p.graph(528, 432, 452, 56, AM, .10, .7); p.done()
    # ---- coolant loops
    p = P('loop', 'COOLANT LOOPS', CY, '4 PUMPS OF 4'); HOT, COLD = (255, 110, 60), (70, 170, 255); p.box(400, 150, 200, 230, AM, dim(AM, .2)); p.t(500, 250, 'CORE', 34, WH, 'mm'); p.t(500, 290, '4,210 K', 22, AM, 'mm')
    for sd in (-1, 1):
        for k, y in ((0, 170), (1, 320)):
            X = lambda u: 500+sd*u; p.l([(X(100), y), (X(330), y)], HOT, 7); p.l([(X(330), y+44), (X(100), y+44)], COLD, 7); hx = X(380); p.box(min(X(330), X(470)), y-26, 140, 96, dim(WH, .6), dim(CY, .12)); [p.l([(X(340+i*20), y-14), (X(350+i*20), y+56)], dim(HOT if i < 3 else COLD, .9), 4) for i in range(6)]
            px = X(215); p.d.ellipse((px-22, y+22, px+22, y+66), fill=(8, 14, 18), outline=GR, width=4); p.d.polygon([(px+sd*12, y+32), (px+sd*12, y+56), (px-sd*14, y+44)], GR); n = k+1+(0 if sd < 0 else 2); p.t(px, y+70, f'P{n}', 18, GR, 'ma'); p.t(X(165), y-26, f'{('1,561', '1,558', '1,564', '1,556')[n-1]} K', 18, HOT, 'ma'); p.t(hx, y-52, f'EXCHANGER {n}', 17, dim(WH, .8), 'ma')
    for i, (a, b, c) in enumerate((('LEAD', '66.0 t/s', GR), ('COLD LEG', '1,200 K', GR), ('ARGON OVER IT', '104 kPa', GR), ('FINS', '604 K', AM))): p.t(24+i*246, 440, a, 18, dim(WH, .7)); p.t(24+i*246, 460, b, 25, c)
    p.done()
    # ---- annunciator
    p = P('alarms', 'ALARMS', RD, '3 STANDING   0 NEW'); L_ = ('FIELD LOW', 'FLOW LOW', 'PUMP 1 TRIP', 'PUMP 2 TRIP', 'PUMP 3 TRIP', 'PUMP 4 TRIP', 'ROD DRIVE', 'CORE TEMP', 'FLUX HIGH', 'FLUX RATE', 'EXCH 1 LEAK', 'EXCH 2 LEAK', 'EXCH 3 LEAK', 'EXCH 4 LEAK', 'FIN TEMP', 'BUS A', 'BUS B', 'BATTERY', 'RAD LEVEL', 'DOOR OPEN', 'FIRE AFT', 'FILTERS', 'DRAIN TANK', 'CHAT FAULT')
    for i, s in enumerate(L_): x, y = 14+(i % 6)*163, 54+(i//6)*108; on = {1: AM, 14: AM, 21: WH}.get(i); p.d.rectangle((x, y, x+154, y+98), fill=dim(on, .85) if on else dim(WH, .09), outline=dim(on or WH, .5), width=2); w = s.split(); [p.t(x+77, y+49+(j-(len(w)-1)/2)*26, q, 22, (10, 10, 10) if on else dim(WH, .45), 'mm') for j, q in enumerate(w)]
    p.done()
    # ---- control rods, power
    p = P('rods', 'CONTROL RODS', CY, 'AUTO')
    for i in range(12): k = (.34, .36, .35, .33, .36, .35, .62, .35, .34, .36, .33, .35)[i]; x = 20+i*39; p.d.rectangle((x, 60, x+26, 420), dim(CY, .12)); p.d.rectangle((x, 60, x+26, 60+360*k), AM if i == 6 else CY); p.t(x+13, 428, i+1, 18, WH, 'ma')
    [p.l([(14, 60+36*q), (486, 60+36*q)], dim(WH, .12), 1) for q in range(1, 10)]; p.t(20, 460, 'GROUP 7 HELD FOR TEST', 20, AM); p.done()
    p = P('power', 'POWER', GR, 'LOAD FOLLOW'); p.t(250, 50, '1.62', 92, WH, 'ma'); p.t(250, 146, 'TERAWATTS', 20, dim(GR, .8), 'ma')
    for i, (a, k, c) in enumerate((('MAIN ENGINES', .74, AM), ('FIELD COILS', .41, CY), ('SHIP SERVICE', .22, GR), ('LIFE SUPPORT', .12, GR), ('WEAPONS', .03, RD))): y = 184+i*44; p.t(20, y, a, 19, WH); p.bar(200, y+4, 220, 16, k, c); p.t(484, y, f'{int(k*100)}%', 20, c, 'ra')
    p.graph(16, 412, 468, 72, GR, .10, .6); p.done()
    # ---- medbay: patient monitor
    p = P('vitals', 'PATIENT   J. VARGA', GR, 'BED 2   STABLE')
    beat = lambda t: 1.0*math.exp(-((t-.30)/.012)**2)-.22*math.exp(-((t-.265)/.012)**2)-.30*math.exp(-((t-.335)/.014)**2)+.16*math.exp(-((t-.14)/.03)**2)+.26*math.exp(-((t-.58)/.05)**2)
    W4 = (('HEART', '64', 'bpm', GR, lambda t: beat(t*5.2 % 1)*.9), ('OXYGEN', '98', '%', CY, lambda t: (max(0, math.sin(2*math.pi*(t*5.2 % 1)))**1.4+.35*max(0, math.sin(2*math.pi*(t*5.2 % 1)-1.6)))*.8), ('PRESSURE', '118/76', 'mmHg', RD, lambda t: (math.exp(-((t*5.2 % 1)-.25)**2/.012)+.45*math.exp(-((t*5.2 % 1)-.52)**2/.02))*.85), ('BREATH', '14', '/min', AM, lambda t: .45+.42*math.sin(2*math.pi*t*1.7)))
    for i, (a, b, u, c, f) in enumerate(W4):
        y = 54+i*108; [p.l([(16, y+k*24), (690, y+k*24)], dim(c, .10), 1) for k in range(5)]; p.l([(16+k*2, y+78-66*f(k/337)) for k in range(338)], c, 3); p.t(712, y+2, a, 19, dim(c, .8)); p.t(712, y+24, b, 58, c); p.t(984, y+58, u, 19, dim(c, .8), 'ra')
    p.done()
    # ---- medbay: whole-body scan
    p = P('body', 'BODY SCAN', CY, 'SLICE 212'); yy, xx = np.mgrid[:p.h, :p.w].astype(float); X_, Y_ = (xx-170)/1., yy-52
    def cap(ax, ay, bx, by, r0, r1): dx, dy = bx-ax, by-ay; t = np.clip(((np.abs(X_)-ax)*dx+(Y_-ay)*dy)/(dx*dx+dy*dy), 0, 1); return np.hypot(np.abs(X_)-ax-t*dx, Y_-ay-t*dy)-(r0+(r1-r0)*t)
    D = np.minimum.reduce([np.hypot(X_/.82, Y_-36)-32, cap(0, 60, 0, 90, 13, 15), cap(0, 112, 0, 200, 44, 34), cap(0, 200, 0, 222, 36, 38), cap(44, 98, 66, 172, 14, 11), cap(66, 172, 80, 238, 11, 8), cap(80, 238, 84, 262, 9, 6), cap(20, 226, 24, 320, 22, 14), cap(24, 320, 25, 408, 14, 8), cap(25, 410, 36, 416, 8, 6)])
    k_ = np.clip(1+D/26, 0, 1)**2*(D < 0)*.62+.16*(D < 0)+np.exp(-(D/2.2)**2); im = np.asarray(p.im).astype(float)+k_[..., None]*np.array(CY)*.62
    B = np.minimum.reduce([cap(0, 66, 0, 214, 4, 5), cap(48, 98, 66, 172, 3, 3), cap(66, 172, 80, 238, 3, 2), cap(4, 92, 44, 96, 2.5, 2.5), cap(18, 232, 24, 320, 4, 3), cap(24, 320, 25, 404, 4, 2.5), cap(0, 214, 18, 230, 6, 6)]+[np.abs(np.hypot(X_/(30-abs(q-2)*2.5), (Y_-112-q*15)/9)-1)*9-1.3 for q in range(5)]); im += (np.clip(1.5-B, 0, 1)*.55)[..., None]*np.array(WH)
    im += (np.exp(-(((X_-10)/11)**2+((Y_-122)/12)**2)))[..., None]*np.array(RD)*.9; im += (np.exp(-(((X_+46)/9)**2+((Y_-168)/9)**2)))[..., None]*np.array(AM)*.0; im[int(52+246)-1:int(52+246)+2, 40:300] = np.array(GR)*.9
    p.im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)); p.d = ImageDraw.Draw(p.im); p.l([(182, 174), (300, 110), (318, 110)], RD, 2); p.t(322, 98, 'HEART', 19, RD); p.t(322, 120, 'Normal', 18, WH)
    for i, (a, b, c) in enumerate((('BONE', 'Healed', GR), ('LUNGS', 'Clear', GR), ('DOSE', '14 mSv', AM), ('MASS', '71.2 kg', WH), ('IMPLANTS', 'None', WH), ('PARASITES', 'None found', GR))): y = 168+i*50; p.t(322, y, a, 17, dim(WH, .6)); p.t(322, y+19, b, 22, c)
    p.done()
    # ---- medbay: head scan slices
    p = P('scan', 'HEAD SCAN', WH, 'T2'); g = np.random.default_rng(9)
    for q in range(4):
        n = 208; yy, xx = np.mgrid[:n, :n]; X_, Y_ = (xx-n/2)/84, (yy-n/2)/101; z = 1-.13*abs(q-1); r_ = np.hypot(X_, Y_)/z; nz = gaussian_filter(g.standard_normal((n, n)), 4.5); nz /= np.abs(nz).max(); an = np.arctan2(Y_, X_)
        fold = .5+.5*np.sin(26*r_+7*nz+3*np.sin(an*(7+q))); v = np.where(r_ < .86, .34+.34*fold*(r_ > .30)+.12*nz, 0); v = np.where((r_ > .93) & (r_ < 1.0), .95, v); v = np.where((r_ > 1.03) & (r_ < 1.09), .45, v); v[(np.abs(X_) < .02) & (r_ < .84)] = .1
        for sd in (-1, 1): v[np.hypot((X_-sd*(.13+.03*q)-.10*sd*Y_)/.09, (Y_+.02)/.30) < 1] = .06
        t = (np.clip(v, 0, 1)[..., None]*np.array([205, 222, 235])).astype(np.uint8); x, y = 30+(q % 2)*226, 52+(q//2)*220; p.im.paste(Image.fromarray(t), (x, y)); p.d = ImageDraw.Draw(p.im); p.box(x, y, n, n, dim(WH, .3)); p.t(x+8, y+6, f'{q*18+24} mm', 16, dim(WH, .8))
    p.done()
    # ---- hydroponics: what is growing where
    p = P('crop', 'CROPS', GR, 'DAY 212   FEEDS 1,140'); L_ = (('LETTUCE', .92, 'Pick now', GR), ('RED LEAF', .74, '6 days', GR), ('BASIL', .81, '4 days', GR), ('CHARD', .55, '11 days', CY), ('BERRIES', .88, 'Pick now', GR), ('TOMATO', .63, '9 days', CY), ('WHEAT', .97, 'Pick now', GR), ('MAIZE', .70, '14 days', CY), ('CABBAGE', .48, '20 days', CY), ('PUMPKIN', .31, 'Growing', AM))
    for i, (a, v, b, c) in enumerate(L_):
        x, y = 16+(i % 2)*492, 54+(i//2)*70; p.box(x, y, 476, 60, dim(c, .3), dim(c, .07)); cx, cy = x+32, y+52; p.l([(cx, cy), (cx, cy-16-26*v)], c, 3)
        for q in range(2+int(v*2)): h = cy-10-q*10; sd = 1 if q % 2 else -1; p.d.polygon([(cx, h), (cx+sd*10, h-9), (cx+sd*22, h-8), (cx+sd*12, h)], fill=c)
        p.t(x+66, y+6, a, 22, WH); p.t(x+462, y+8, b, 19, c, 'ra'); p.bar(x+66, y+40, 396, 9, v, c)
    p.t(18, 412, 'LIGHT', 17, dim(GR, .7)); p.graph(18, 434, 640, 54, (255, 110, 190), .08, .7); p.t(690, 412, 'OXYGEN TODAY', 17, dim(GR, .7)); p.t(690, 434, '212 kg', 44, WH); p.done()
    # ---- hydroponics: water
    p = P('water', 'WATER', CY, 'LOOP 1'); g = ((('PH', '5.9', GR), ('FEED', '1.8 mS', GR), ('TEMP', '20.4 C', GR)))
    for i, (a, k, c) in enumerate((('A', .78, GR), ('B', .64, CY), ('PH', .22, AM), ('CLEAN', .91, (120, 170, 255)))): x = 24+i*116; p.box(x, 60, 88, 230, dim(WH, .5)); pts = [(x+3, 288)]+[(x+3+q*2, 288-222*k+4*math.sin(q*.35+i)) for q in range(42)]+[(x+86, 288)]; p.d.polygon(pts, fill=dim(c, .75)); p.t(x+44, 298, a, 20, WH, 'ma'); p.t(x+44, 176, f'{int(k*100)}%', 22, WH, 'mm')
    for i, (a, b, c) in enumerate(g): p.t(24+i*158, 336, a, 17, dim(WH, .6)); p.t(24+i*158, 356, b, 30, c)
    p.t(24, 408, 'TOP UP PH TANK', 20, AM); p.graph(24, 436, 452, 48, CY, .10); p.done()
    # ---- hydroponics: one plant looked at closely
    p = P('plant', 'PLANT HEALTH', GR, 'TOMATO 07'); r2 = random.Random(3); stem = [(170+16*math.sin(q*.5), 440-q*22) for q in range(17)]; p.l(stem, GR, 5)
    for q in range(1, 16):
        x, y = stem[q]; sd = 1 if q % 2 else -1; L = 96-3.6*q; hot = q == 6; c = AM if hot else GR; tip = (x+sd*L, y-26); up_ = (x+sd*L*.5, y-44); dn = (x+sd*L*.62, y+4); p.d.polygon([(x, y), up_, tip, dn], fill=dim(c, .35), outline=c); p.l([(x, y), tip], c, 2); [p.l([(x+sd*L*t, y-26*t), (x+sd*L*(t+.12), y-26*t-15)], dim(c, .8), 1) for t in (.3, .5, .7)]
    for x, y in ((150, 330), (196, 268), (148, 214)): [p.d.ellipse((x+a-10, y+b-10, x+a+10, y+b+10), fill=RD, outline=WH) for a, b in ((0, 0), (12, 16), (-8, 20))]
    [p.l([(170, 440), (170+a, 476-abs(a)*.12)], dim(WH, .6), 2) for a in (-70, -40, -15, 12, 38, 72)]; x, y = stem[6]; p.l([(x-70, y-20), (x-86, y-86), (300, y-86+0), (318, y-86)], AM, 1); p.t(322, y-98, 'LEAF 6', 19, AM); p.t(322, y-76, 'Needs iron', 18, WH)
    for i, (a, b, c) in enumerate((('HEIGHT', '1.94 m', WH), ('FRUIT', '27', WH))): p.t(322, 60+i*62, a, 17, dim(WH, .6)); p.t(322, 80+i*62, b, 28, c)
    for i, (a, k, c) in enumerate((('NITROGEN', .82, GR), ('IRON', .28, AM), ('LIGHT', .74, GR))): p.t(322, 330+i*48, a, 16, dim(WH, .7)); p.bar(322, 352+i*48, 160, 9, k, c)
    p.done()
    # ---- lounge: a film on the big screen
    p = P('cinema', '', AM); yy, xx = np.mgrid[:p.h, :p.w]; t = np.clip((yy-60)/330, 0, 1)[..., None]; im = np.array([.03, .05, .13])*(1-t)+np.array([.62, .26, .16])*t; r3 = np.random.default_rng(4)
    for x, y in zip(r3.integers(0, p.w, 150), r3.integers(60, 250, 150)): im[y:y+2, x:x+2] = .75
    d_ = np.hypot(xx-700, yy-235); g = np.clip(1-(xx-590)/330+.10*np.sin(yy/9.)+.05*np.sin(yy/3.7), .06, 1)[..., None]; im = np.where((d_ < 165)[..., None], np.array([.95, .66, .38])*g*(.86+.14*np.sin(yy/13.))[..., None], im); im = np.where(((d_ >= 165) & (d_ < 171))[..., None], np.array([1., .8, .55])*g, im)
    e = np.hypot((xx-700)*.94+(yy-235)*.34, ((yy-235)*.94-(xx-700)*.34)*5.2); im = np.where(((e > 215) & (e < 300) & (np.abs(e-262) > 5) & ((d_ >= 170) | (yy > 235-(700-xx)*.36)))[..., None], np.array([.98, .82, .60])*(.55+.35*np.sin(e/4.))[..., None], im)
    for h, a, b, c in ((352, 30, 97., (.22, .08, .08)), (392, 16, 41., (.10, .035, .05)), (424, 6, 19., (.03, .012, .025))): im[yy > h+a*np.sin(xx/b+h)+a*.4*np.sin(xx/(b*.31))] = c
    im[(yy < 54) | (yy > p.h-54)] = 0; p.im = Image.fromarray((np.clip(im, 0, 1)*235).astype(np.uint8)); p.d = ImageDraw.Draw(p.im); B_ = (6, 3, 6)
    p.d.ellipse((238, 268, 272, 304), fill=B_); p.d.rounded_rectangle((232, 298, 280, 372), 12, fill=B_); p.d.rounded_rectangle((222, 304, 244, 356), 6, fill=B_); p.d.polygon([(236, 366), (256, 366), (248, 432), (230, 432)], B_); p.d.polygon([(256, 366), (278, 366), (288, 432), (268, 432)], B_); p.d.line([(276, 310), (304, 348), (330, 330)], B_, 10); p.d.line([(330, 300), (330, 428)], B_, 4); p.d.polygon([(330, 300), (374, 312), (330, 326)], (200, 60, 30)); p.d.ellipse((254, 276, 268, 292), fill=(240, 180, 110))
    p.t(p.w//2, 434, 'We were only supposed to be gone a year.', 24, WH, 'mm'); p.done()
    # ---- two arcade games
    p = P('arcade', '', CY); rs = random.Random(8); [p.d.point((rs.randint(0, 500), rs.randint(0, 500)), WH) for _ in range(140)]; p.t(20, 14, '0214900', 28, WH); p.t(480, 14, 'HI 9999990', 22, AM, 'ra')
    for x, y, r in ((110, 130, 46), (350, 110, 30), (420, 280, 52), (210, 230, 22), (80, 330, 26)): q = [(x+r*rs.uniform(.72, 1.12)*math.cos(i*.628), y+r*rs.uniform(.72, 1.12)*math.sin(i*.628)) for i in range(10)]; p.l(q+q[:1], AM, 3); p.l([(x+r, y-r*.4), (x+r*2.1, y-r*1.4)], dim(AM, .4), 2); p.l([(x+r*.5, y-r), (x+r*1.4, y-r*1.9)], dim(AM, .3), 2)
    p.d.polygon([(250, 392), (274, 450), (250, 436), (226, 450)], outline=CY, width=4); p.d.polygon([(242, 444), (258, 444), (250, 474)], RD); [p.l([(250, y), (250, y+18)], GR, 4) for y in (360, 316, 272)]; [p.d.polygon([(22+i*28, 480), (32+i*28, 456), (42+i*28, 480)], CY) for i in range(2)]; p.t(480, 456, 'LEVEL 7', 22, GR, 'ra'); p.done()
    p = P('arcade2', '', GR); p.t(16, 10, 'DEEP MINER', 26, AM); p.t(484, 12, '38 GEMS', 22, WH, 'ra'); rs = random.Random(5); hole = {(4, j) for j in range(5)} | {(i, 4) for i in range(1, 9)} | {(2, j) for j in range(4, 8)} | {(i, 7) for i in range(2, 7)} | {(8, j) for j in range(2, 5)} | {(6, 8)}
    for i in range(11):
        for j in range(9):
            x, y = 14+i*43, 52+j*48
            if (i, j) in hole: continue
            c = ((150, 78, 34), (120, 58, 34), (92, 46, 44))[min(2, j//3)]; p.d.rectangle((x, y, x+41, y+46), dim(c, rs.uniform(.75, 1.1))); [p.d.rectangle((x+a, y+b, x+a+7, y+b+5), dim(c, .5)) for a, b in ((6, 9), (25, 28))]
            if rs.random() < .16: cc = rs.choice((CY, GR, (255, 90, 190))); p.d.polygon([(x+20, y+8), (x+34, y+22), (x+20, y+38), (x+7, y+22)], cc)
    x, y = 14+6*43, 52+7*48; p.d.rounded_rectangle((x+8, y+12, x+34, y+44), 6, fill=AM); p.d.rectangle((x+16, y+16, x+36, y+26), CY); x, y = 14+2*43, 52+5*48; p.d.ellipse((x+4, y+10, x+38, y+40), fill=RD); [p.d.ellipse((x+a, y+18, x+a+7, y+26), fill=WH) for a in (10, 24)]; p.done()
    # ---- the telescope's finder chart
    p = P('stars', 'TONIGHT', CY, 'POINT AND LOOK'); rs = random.Random(11); [(lambda x, y, r: p.d.ellipse((x-r, y-r, x+r, y+r), fill=dim(WH, rs.uniform(.35, .9))))(rs.randint(16, 700), rs.randint(56, 484), rs.choice((1, 1, 1, 2))) for _ in range(420)]
    [p.d.ellipse((350-r, 270-r, 350+r, 270+r), outline=dim(CY, .28)) for r in (70, 140, 210)]; [p.l([(350+212*math.cos(a), 270+212*math.sin(a)), (350-212*math.cos(a), 270-212*math.sin(a))], dim(CY, .2), 1) for a in (0, .785, 1.571, 2.356)]
    for nm, pts, lk in (('THE KETTLE', ((120, 150), (190, 120), (250, 160), (235, 225), (150, 230), (80, 200)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (4, 5))), ('LONG DOG', ((420, 380), (480, 350), (550, 360), (610, 330), (640, 390), (500, 430)), ((0, 1), (1, 2), (2, 3), (2, 4), (1, 5))), ('OLD SPOON', ((470, 120), (520, 150), (580, 140), (620, 190), (565, 215)), ((0, 1), (1, 2), (2, 3), (3, 4), (4, 1)))):
        [p.l([pts[a], pts[b]], dim(CY, .7), 2) for a, b in lk]; [p.d.ellipse((x-5, y-5, x+5, y+5), fill=WH) for x, y in pts]; p.t(pts[0][0]-10, max(y for x, y in pts)+14, nm, 18, AM)
    p.d.ellipse((334, 254, 366, 286), outline=RD, width=3); p.t(376, 262, 'YOU ARE LOOKING HERE', 15, RD); p.t(735, 62, 'SOL', 34, AM); p.t(735, 104, 'The small yellow one.', 20, WH); p.t(735, 130, '41 light years behind us.', 20, WH); p.t(735, 180, 'ALSO UP', 17, dim(CY, .8))
    for i, (a, b) in enumerate((('Tarn', 'gas giant'), ('Hesper', 'rocky'), ('Hesper II', 'moon'), ('Veil', 'nebula'))): p.box(735, 206+i*52, 260, 44, dim(CY, .3)); p.t(747, 216+i*52, a, 21, WH); p.t(985, 218+i*52, b, 18, CY, 'ra')
    p.t(735, 436, 'Please put the', 18, dim(WH, .7)); p.t(735, 458, 'cap back on.', 18, dim(WH, .7)); p.done()
    # ---- jukebox and score board
    p = P('juke', 'NOW PLAYING', (255, 120, 190), 'A7'); PK = (255, 120, 190); p.t(20, 54, 'Slow Boat to Orion', 34, WH); p.t(20, 98, 'The Airlock Trio', 22, PK); p.bar(20, 134, 460, 7, .44, PK); [p.bar(20+i*23, 215-h, 17, h, 1, (PK, AM)[h > 48]) for i, h in enumerate([int(14+50*abs(math.sin(i*1.9+.4))) for i in range(20)])]
    for i, (a, b, c) in enumerate((('A8', 'Rust and Roses', '3:12'), ('B1', 'Gravity Always Wins', '4:05'), ('B2', 'Letters from Home', '2:58'), ('B3', 'Deck 14 Shuffle', '3:33'), ('B4', 'Not That One Again', '9:47'))): p.t(20, 238+i*49, a, 22, AM); p.t(66, 238+i*49, b, 23, WH); p.t(480, 240+i*49, c, 20, PK, 'ra'); p.l([(20, 274+i*49), (480, 274+i*49)], dim(PK, .3), 1)
    p.done()
    p = P('scores', 'LEAGUE', AM, 'WEEK 30'); p.t(250, 54, 'POOL', 20, WH, 'ra'); p.t(340, 54, 'DARTS', 20, WH, 'ra'); p.t(480, 54, 'POINTS', 20, WH, 'ra')
    for i, (a, b, c) in enumerate((('Engines', 9, 7), ('Bridge', 8, 6), ('Medical', 5, 8), ('Pilots', 7, 4), ('Galley', 4, 6), ('Cargo', 3, 5), ('Officers', 1, 0))): y = 86+i*50; p.box(14, y, 472, 44, dim(AM, .3), dim(AM, .12 if i == 0 else .03)); p.t(28, y+9, f'{i+1}  {a}', 23, AM if i == 0 else WH); p.t(250, y+9, b, 23, WH, 'ra'); p.t(340, y+9, c, 23, WH, 'ra'); p.t(476, y+9, b*2+c*2, 24, GR, 'ra')
    p.t(250, 456, 'Final: Engines v Bridge, Friday', 20, CY, 'ma'); p.done()
    # ---- machinery rooms: turbine, vibration, job list
    p = P('turbine', 'TURBINE 2', GR, 'ON LOAD'); HOT, COLD = (255, 110, 60), (70, 170, 255); y = 230
    p.l([(40, y), (960, y)], dim(WH, .7), 7); p.d.rounded_rectangle((60, y-70, 300, y+70), 14, outline=CY, fill=dim(CY, .14), width=3); [p.l([(x, y-60), (x, y+60)], dim(CY, .5), 3) for x in range(90, 290, 20)]; p.t(180, y+80, 'GENERATOR', 18, CY, 'ma'); p.d.rectangle((338, y-22, 362, y+22), fill=AM)
    for x0, x1, a, b, n in ((420, 580, 34, 62, 6), (650, 900, 56, 118, 7)):
        p.d.polygon([(x0, y-a), (x1, y-b), (x1, y+b), (x0, y+a)], fill=dim(HOT, .16), outline=HOT)
        for i in range(n): x = x0+(i+.6)*(x1-x0)/n; h = a+(b-a)*(x-x0)/(x1-x0)-8; p.l([(x, y-h), (x, y+h)], WH, 4); p.l([(x+8, y-h-4), (x+8, y-14)], dim(HOT, .9), 3); p.l([(x+8, y+14), (x+8, y+h+4)], dim(HOT, .9), 3)
    p.l([(436, 60), (436, y-38)], HOT, 9); p.d.polygon([(424, y-52), (448, y-52), (436, y-34)], HOT); p.l([(570, y-64), (570, 92), (668, 92), (668, y-62)], HOT, 9); p.l([(890, y+118), (890, 374), (985, 374)], COLD, 9); p.t(456, 58, 'STEAM 541 C', 19, HOT); p.t(500, y+72, 'HIGH PRESSURE', 16, HOT, 'ma'); p.t(770, y+126, 'LOW PRESSURE', 16, HOT, 'ma')
    for i, (a, b, u, c) in enumerate((('SPEED', '3,000', 'rpm', GR), ('OUTPUT', '48.2', 'MW', GR), ('OIL', '61', 'C', GR), ('VACUUM', '0.06', 'bar', AM))): x = 24+i*244; p.box(x, 398, 232, 88, dim(c, .4), dim(c, .06)); p.t(x+14, 406, a, 17, dim(WH, .7)); p.t(x+14, 428, b, 42, c); p.t(x+218, 448, u, 20, dim(WH, .7), 'ra')
    p.done()
    p = P('vibes', 'VIBRATION', CY, 'LIVE'); r4 = random.Random(6)
    for i, (a, v, c) in enumerate((('BEARING 1', 1.1, GR), ('BEARING 2', 1.4, GR), ('BEARING 3', 3.8, AM), ('BEARING 4', .9, GR))):
        y = 54+i*108; p.t(20, y, a, 19, WH); p.t(480, y, f'{v} mm/s', 19, c, 'ra'); p.box(20, y+26, 460, 66, dim(c, .3)); p.l([(22+x, y+59-v*6.5*(math.sin(x*.21+i)+.5*math.sin(x*.53+i*2)+r4.uniform(-.35, .35))) for x in range(0, 457, 3)], c, 2)
    p.done()
    p = P('jobs', 'JOBS', AM, 'WATCH 3')
    for i, (a, b, done, c) in enumerate((('Grease fan 6', 'Nobody', 0, AM), ('Swap pump 3 seal', 'Okafor', 0, RD), ('Tighten cooler 1', 'Lind', 1, GR), ('Bearing 3 noise', 'Reyes', 0, AM), ('Find 10 mm socket', 'Everybody', 0, RD), ('Remove hammock', 'Chief', 0, AM), ('Return hammock', 'Reyes', 1, GR))):
        y = 54+i*61; p.box(16, y, 468, 53, dim(c, .3), dim(c, .07)); p.box(28, y+14, 24, 24, c); done and p.l([(32, y+26), (39, y+34), (50, y+16)], c, 4); p.t(66, y+13, a, 23, dim(WH, .55) if done else WH); p.t(474, y+16, b, 19, c, 'ra')
    p.done()
    # ---- gym: lifting table, class list, form coach
    p = P('ladder', 'SHIP RECORDS', AM, 'WEEK 212')
    for x, a, k in ((24, 'NAME', 'la'), (420, 'SQUAT', 'ra'), (560, 'BENCH', 'ra'), (700, 'LIFT', 'ra'), (850, 'TOTAL', 'ra')): p.t(x+(46 if x == 24 else 0), 52, a, 17, dim(WH, .6), k)
    for i, (n, a, b, c, m) in enumerate((('COOK', 212, 140, 255, 0), ('OKAFOR', 205, 146, 240, 1), ('REYES', 180, 118, 231, 2), ('LIND', 176, 102, 220, -1), ('CHIEF', 150, 95, 190, 1), ('PARK', 142, 88, 185, -1), ('CAT', 0, 0, 5, 0))):
        y = 80+i*58; c_ = (AM, CY, GR)[i] if i < 3 else dim(WH, .8); p.box(16, y, 968, 50, dim(c_, .3), dim(c_, .08)); p.t(36, y+10, i+1, 26, c_); p.t(70, y+10, n, 26, WH); [p.t(x, y+12, v, 23, dim(WH, .8), 'ra') for x, v in ((420, a), (560, b), (700, c))]; p.t(850, y+8, a+b+c, 30, c_, 'ra'); p.bar(874, y+19, 96, 12, (a+b+c)/620, c_)
    p.done()
    p = P('classes', 'CLASSES', GR, 'TODAY')
    for i, (h, a, b, c) in enumerate((('0600', 'Dawn run', '3 laps of deck 7', GR), ('0900', 'Low gravity yoga', 'Full', RD), ('1200', 'Climb for beginners', '4 places', GR), ('1500', 'Boxing with Sparky', 'He counts for you', CY), ('1800', 'Heavy lifting', 'Cook leads', GR), ('2100', 'Stretch and groan', 'Everyone', AM))):
        y = 52+i*72; p.box(16, y, 468, 64, dim(c, .3), dim(c, .07)); p.t(28, y+18, h, 24, c); p.t(108, y+8, a, 24, WH); p.t(108, y+37, b, 17, dim(c, .9))
    p.done()
    p = P('form', 'FORM COACH', CY, 'SQUAT 4 / 8'); [p.l([(20, y), (480, y)], dim(CY, .14), 1) for y in range(80, 480, 40)]; [p.l([(x, 52), (x, 488)], dim(CY, .14), 1) for x in range(40, 490, 40)]
    J = dict(head=(268, 112), neck=(250, 152), hip=(188, 300), knee=(306, 318), foot=(238, 440), toe=(300, 444), elb=(300, 206), hand=(262, 150)); bone = lambda *n: p.l([J[q] for q in n], CY, 9)
    p.d.ellipse((240, 80, 298, 138), outline=CY, width=7); bone('neck', 'hip'); bone('hip', 'knee'); bone('knee', 'foot'); bone('foot', 'toe'); bone('neck', 'elb'); bone('elb', 'hand'); [p.d.ellipse((x-9, y-9, x+9, y+9), fill=WH) for k_, (x, y) in J.items() if k_ != 'head']
    p.d.ellipse((186, 82, 262, 158), outline=AM, width=5); p.d.ellipse((214, 110, 234, 130), fill=AM); p.l([(224, 60), (224, 470)], dim(AM, .7), 2); p.l([(20, 444), (480, 444)], dim(WH, .6), 3); p.d.arc((262, 274, 350, 362), 110, 190, fill=GR, width=5); p.t(330, 326, 'KNEE 88', 20, GR); p.t(60, 252, 'BACK 38', 20, GR); p.box(338, 60, 142, 92, GR, dim(GR, .10)); p.t(409, 66, 'DEPTH', 17, dim(WH, .7), 'ma'); p.t(409, 90, 'GOOD', 38, GR, 'ma'); p.t(20, 456, 'Chest up. Breathe. Stop looking at the cat.', 20, AM)
    p.done()
    # ---- offices: work plan, budget, a card game somebody should not be playing
    p = P('plan', 'WORK PLAN', CY, 'QUARTER 3')
    for i in range(9): x = 250+i*82; p.t(x+41, 50, f'WK {27+i}', 16, dim(WH, .6), 'ma'); p.l([(x, 74), (x, 488)], dim(CY, .16), 1)
    for i, (n, a, b, k, c) in enumerate((('Refit deck 12', 0, 3.4, 1, GR), ('Paint the hangar', 1, 5, .6, GR), ('Audit the spoons', 2.2, 6.5, .35, AM), ('Move the plants', 3, 4.2, .9, GR), ('Fix the copier', 0, 9, .05, RD), ('Fire drill', 5, 5.6, 0, CY), ('Plan next plan', 5.5, 8.6, 0, CY), ('Biscuit budget', 6.4, 7.6, 0, AM))):
        y = 84+i*50; p.t(16, y+9, n, 21, WH); x0, x1 = 250+a*82, 250+b*82; p.d.rounded_rectangle((x0+3, y+5, x1-3, y+37), 6, fill=dim(c, .22), outline=c, width=2); k and p.d.rounded_rectangle((x0+3, y+5, x0+3+(x1-x0-6)*k, y+37), 6, fill=dim(c, .7)); x1-x0 > 120 and p.t(x1-12, y+11, f'{int(k*100)}%', 17, WH, 'ra'); p.l([(16, y+45), (984, y+45)], dim(CY, .13), 1)
    p.l([(250+3.7*82, 74), (250+3.7*82, 488)], AM, 3); p.t(250+3.7*82+6, 474, 'TODAY', 14, AM, 'lm'); p.done()
    p = P('budget', 'BUDGET', GR, 'V 41 FINAL 2')
    for i in range(12):
        y = 48+i*30; f = i == 0; p.d.rectangle((14, y, 486, y+28), outline=dim(GR, .28), fill=dim(GR, .16) if f else None); [p.l([(x, y), (x, y+28)], dim(GR, .28), 1) for x in (210, 302, 394)]
        n, a, b = (('ITEM', 'PLAN', 'SPENT'), ('Reactor parts', 940, 912), ('Hull paint', 210, 344), ('Food', 880, 861), ('Coffee', 60, 402), ('Biscuits', 15, 97), ('Lamps', 44, 39), ('Rope', 12, 12), ('Cat food', 8, 31), ('Cat toys', 0, 26), ('Copier', 5, 288), ('Misc', 100, 733))[i]; c = WH if f else RD if b > a*1.2 else dim(WH, .85); p.t(22, y+5, n, 17, GR if f else WH); p.t(294, y+5, a, 17, dim(WH, .8), 'ra'); p.t(386, y+5, b, 17, c, 'ra'); p.t(478, y+5, 'DIFF' if f else f'{a-b:+d}', 17, GR if f else c, 'ra')
    p.box(14, 418, 472, 70, RD, dim(RD, .14)); p.t(28, 428, 'OVER BY', 18, RD); p.t(28, 452, 'Do not show the captain', 17, dim(WH, .8)); p.t(474, 430, '1,471', 40, RD, 'ra'); p.done()
    p = P('cards', '', GR); p.d.rectangle((3, 3, p.w-4, p.h-4), fill=(6, 62, 38)); p.d.rectangle((0, 0, p.w, 32), fill=(20, 50, 110)); p.t(12, 5, 'Card game', 20, WH); p.t(p.w-12, 5, 'Game 4,118', 18, WH, 'ra'); r5 = random.Random(8)
    def card(x, y, v, s_):
        c = (200, 30, 25) if s_ in 'HD' else (20, 22, 26); p.d.rounded_rectangle((x, y, x+60, y+84), 6, fill=(232, 230, 220), outline=(60, 60, 60), width=1); p.t(x+6, y+3, v, 20, c); q = (x+43, y+15)
        if s_ == 'D': p.d.polygon([(q[0], q[1]-9), (q[0]+7, q[1]), (q[0], q[1]+9), (q[0]-7, q[1])], fill=c)
        elif s_ == 'H': p.d.ellipse((q[0]-8, q[1]-7, q[0], q[1]+1), fill=c); p.d.ellipse((q[0], q[1]-7, q[0]+8, q[1]+1), fill=c); p.d.polygon([(q[0]-8, q[1]-1), (q[0]+8, q[1]-1), (q[0], q[1]+9)], fill=c)
        else: [p.d.ellipse((q[0]+a-4, q[1]+b-4, q[0]+a+4, q[1]+b+4), fill=c) for a, b in ((-4, 1), (4, 1), (0, -5))]; p.d.rectangle((q[0]-1, q[1], q[0]+1, q[1]+9), fill=c)
    def back(x, y): p.d.rounded_rectangle((x, y, x+60, y+84), 6, fill=(40, 70, 150), outline=(225, 225, 225), width=3); p.d.rectangle((x+12, y+12, x+48, y+72), outline=(130, 160, 220), width=2)
    back(16, 44); card(86, 44, 'Q', 'H'); [card(224+i*69, 44, v, s_) for i, (v, s_) in enumerate((('A', 'S'), ('3', 'H'), ('2', 'C'), ('A', 'D')))]
    for i in range(7):
        x = 13+i*69; [back(x, 146+j*14) for j in range(i)]; [card(x, 146+i*14+j*27, v, s_) for j, (v, s_) in enumerate((((('K', 'S'), ('Q', 'D'), ('J', 'C'), ('10', 'H')), (('9', 'C'),), (('J', 'H'), ('10', 'S')), (('6', 'D'),), (('8', 'S'), ('7', 'D')), (('5', 'C'),), (('K', 'H'), ('Q', 'C'), ('J', 'D')))[i]))]
    p.d.rounded_rectangle((116, 418, 384, 480), 8, fill=(225, 225, 220), outline=(40, 40, 40), width=2); p.t(250, 428, 'BOSS COMING?', 20, (30, 30, 30), 'ma'); p.t(250, 453, 'Press any key', 17, (90, 90, 90), 'ma'); p.done()
    # ---- second picture. Workshops: cutter, printer, oscilloscope, robot league, drawing, welder
    p = P('cut', 'MILLIE   PART 118 OF 200', CY, 'CUTTING'); p.box(20, 60, 560, 420); [p.l([(20+i*40, 60), (20+i*40, 480)], dim(CY, .13), 1) for i in range(1, 14)]; [p.l([(20, 60+i*42), (580, 60+i*42)], dim(CY, .13), 1) for i in range(1, 10)]
    for q in range(9): r = 176-q*17; pts = [(300+r*(1+.16*math.cos(6*t))*math.cos(t)*1.25, 270+r*(1+.16*math.cos(6*t))*math.sin(t)) for t in [i*math.pi/60 for i in range(121)]]; p.l(pts if q < 5 else pts[:60] if q == 5 else [], GR if q < 5 else AM, 3); q > 5 and [p.l(pts[i:i+2], dim(CY, .5), 1) for i in range(0, 120, 3)]
    p.d.ellipse((300-28, 270-28, 300+28, 270+28), outline=dim(CY, .6), width=2); p.d.ellipse((187, 261, 205, 279), fill=WH); p.t(214, 252, 'TOOL', 16, WH)
    for i, (a, b, c) in enumerate((('X', '104.220', WH), ('Y', '038.915', WH), ('Z', '-12.400', WH), ('SPEED', '9,600', GR), ('FEED', '0.42', GR), ('TOOL', '6 MM', AM), ('COOLANT', 'LOW', RD))): p.t(604, 62+i*46, a, 21, dim(CY, .9)); p.t(p.w-22, 60+i*46, b, 27, c, 'ra')
    p.t(604, 398, 'DONE', 18, WH); p.t(p.w-22, 398, '59%', 18, GR, 'ra'); p.bar(604, 424, p.w-626, 14, .59, GR); p.t(604, 450, 'BACK IN 2 H 10', 20, AM); p.done()
    p = P('print', 'PRINTASAURUS', AM, 'LAYER 412')
    for i in range(38): y = 440-i*9; k = i/38; w = 150*(1-.45*k)+14*math.sin(i*.9); d_ = i < 25; p.l([(200-w, y), (200+w, y)], AM if d_ else dim(AM, .22), 5 if d_ else 1)
    p.d.polygon([(196, 190), (224, 190), (210, 212)], fill=WH); p.l([(210, 60), (210, 190)], dim(WH, .6), 3); p.l([(20, 456), (390, 456)], WH, 3)
    for i, (a, b, c) in enumerate((('BED', '110', GR), ('HEAD', '245', AM), ('LEFT', '6 H', WH), ('FAILS', '31', RD))): p.t(486, 62+i*74, a, 18, dim(WH, .7), 'ra'); p.t(486, 84+i*74, b, 34, c, 'ra')
    p.t(486, 400, '66%', 40, AM, 'ra'); p.t(20, 466, 'Please do not cheer', 18, dim(WH, .8)); p.done()
    p = P('scope', 'SCOPE', GR, '2 MS'); [p.l([(20+i*46, 56), (20+i*46, 424)], dim(GR, .2), 1) for i in range(11)]; [p.l([(20, 56+i*46), (480, 56+i*46)], dim(GR, .2), 1) for i in range(9)]
    p.l([(x, 170-74*math.sin(x*.041)*(1 if x < 330 else .3)) for x in range(20, 481, 3)], GR, 4); p.l([(x, 330-(48 if (x//46) % 2 else -34)-3*math.sin(x)) for x in range(20, 481, 2)], AM, 3); p.t(24, 440, 'A  4.2 V', 24, GR); p.t(200, 440, 'B  9.0 V', 24, AM); p.t(484, 440, 'HUM?', 24, RD, 'ra'); p.done()
    p = P('bots', 'ROBOT LEAGUE   GRAND FINAL', RD, 'ROUND 3'); p.d.rectangle((14, 54, 496, 300), fill=dim(AM, .14), outline=AM, width=3); p.d.rectangle((516, 54, 998, 300), fill=dim(GR, .14), outline=GR, width=3)
    for x, n, v, c, sub_ in ((255, 'TOAST', '2', AM, 'Saw. Toaster. Angry.'), (757, 'NAN', '2', GR, 'Hammer. Kettle. Patient.')): p.t(x, 62, n, 62, c, 'ma'); p.t(x, 128, v, 118, WH, 'ma'); p.t(x, 268, sub_, 19, dim(WH, .85), 'ma')
    for x, k, c in ((14, .38, AM), (516, .71, GR)): p.t(x, 312, 'HEALTH', 18, WH); p.bar(x, 338, 482, 22, k, c)
    [p.t(16+(i//2)*340, 380+(i % 2)*30, s_, 20, dim(WH, .8)) for i, s_ in enumerate(('SEMI   Nan beat Fan Club', 'SEMI   Toast beat Gary', 'Gary is still on fire', 'Bets: biscuits only', 'Judge: the cat', 'No lasers. We mean it'))]; p.t(p.w/2, 448, 'FIGHT', 34, RD, 'ma'); p.done()
    p = P('draw', 'DRAWING 88', CY, 'REV 9'); [p.l([(20+i*23, 52), (20+i*23, 480)], dim(CY, .10), 1) for i in range(21)]; [p.l([(20, 52+i*23), (480, 52+i*23)], dim(CY, .10), 1) for i in range(19)]
    [p.d.ellipse((170-r, 200-r, 170+r, 200+r), outline=WH, width=3) for r in (110, 78, 26)]; [p.d.ellipse((170+94*math.cos(t)-9, 200+94*math.sin(t)-9, 170+94*math.cos(t)+9, 200+94*math.sin(t)+9), outline=CY, width=2) for t in [i*math.pi/4 for i in range(8)]]; p.l([(40, 200), (300, 200)], dim(AM, .8), 1); p.l([(170, 70), (170, 330)], dim(AM, .8), 1); p.box(340, 90, 60, 220, WH); p.box(400, 150, 40, 100, WH); p.l([(60, 345), (280, 345)], CY, 2); p.t(170, 350, '220', 20, CY, 'ma'); p.l([(340, 330), (440, 330)], CY, 2); p.t(390, 336, '34', 20, CY, 'ma'); p.t(24, 400, 'BRACKET, LEFT', 24, WH); p.t(24, 430, 'Make two. One will be wrong.', 19, dim(WH, .8)); p.done()
    p = P('weld', 'SPARKY', AM, 'AUTO'); p.t(24, 56, '148', 110, AM); p.t(270, 118, 'AMPS', 30, dim(WH, .8)); p.t(24, 190, '22.6', 76, CY); p.t(216, 222, 'VOLTS', 26, dim(WH, .8)); p.graph(20, 290, 466, 110, AM, .3, .6); p.t(24, 416, 'GAS', 20, WH); p.bar(84, 420, 400, 16, .34, RD); p.t(24, 452, 'JOINT 7 OF 9', 24, GR); p.done()
    # ---- galley: tonight's orders, bread oven, cold room
    p = P('covers', 'TONIGHT   412 HUNGRY PEOPLE', AM, '18:50')
    for i, (n, a, b, c) in enumerate((('Lentil stew', 140, 122, GR), ('Fish, probably', 61, 44, GR), ('Pie of the day', 95, 38, AM), ('Greens', 72, 70, GR), ('Little cakes', 412, 9, RD))): y = 56+i*62; p.box(16, y, 650, 54, dim(c, .5), dim(c, .10)); p.t(30, y+13, n, 25, WH); p.bar(270, y+20, 250, 14, b/a, c); p.t(652, y+12, f'{b} / {a}', 25, c, 'ra')
    p.box(686, 56, 304, 302, dim(AM, .6), dim(AM, .08)); p.t(838, 68, 'DINNER IN', 22, AM, 'ma'); p.t(838, 100, '10', 150, WH, 'ma'); p.t(838, 276, 'MINUTES', 28, AM, 'ma'); p.t(838, 318, 'Do not panic', 20, dim(WH, .8), 'ma')
    for i, (t, c) in enumerate((('Table 9 says the soup is looking at them', RD), ('Captain: no onions. Again', WH), ('Somebody has counted the cakes', AM))): p.d.ellipse((22, 386+i*32, 34, 398+i*32), fill=c); p.t(46, 379+i*32, t, 21, WH)
    p.done()
    p = P('oven', 'BERTHA', RD, 'LIT'); p.d.arc((60, 80, 440, 460), 180, 360, fill=dim(RD, .3), width=26); p.d.arc((60, 80, 440, 460), 180, 312, fill=AM, width=26); p.t(250, 176, '265', 100, WH, 'ma'); p.t(250, 284, 'DEGREES', 24, dim(WH, .8), 'ma')
    for i, (a, b, c) in enumerate((('LOAVES', '3', WH), ('LEFT', '14 MIN', GR), ('WOOD', 'LOW', RD))): p.t(24, 340+i*46, a, 24, dim(WH, .8)); p.t(484, 336+i*46, b, 32, c, 'ra')
    p.done()
    p = P('larder', 'COLD ROOM', CY, '-4')
    for i, (n, q, c) in enumerate((('Potatoes', '310 KG', GR), ('Cabbages', '96', GR), ('Milk', '210 L', GR), ('Cheese', '44 KG', AM), ('Butter', '12 KG', AM), ('Fish', '0', RD), ('Fish last night', '18', WH))): y = 52+i*44; p.t(20, y+6, n, 23, WH); p.t(484, y+4, q, 26, c, 'ra'); p.l([(16, y+40), (484, y+40)], dim(CY, .2), 1)
    p.box(14, 372, 472, 112, RD, dim(RD, .14)); p.t(28, 384, 'DOOR OPENED 03:12', 23, RD); p.t(28, 416, 'Suspect: orange, 4 legs', 23, WH); p.t(28, 448, 'Not sorry', 21, dim(WH, .7)); p.done()
    # ---- observation room: star finder, log of sightings, next meteor shower
    p = P('atlas', 'WHAT AM I LOOKING AT', CY, 'WINDOW 7'); R_ = random.Random(77); p.box(14, 54, 640, 430, dim(CY, .5), (4, 7, 20))
    for i in range(420): t = R_.uniform(0, 640); y = 54+215+(t-320)*-.35+R_.gauss(0, 62); x = 14+t; q = R_.choice((1, 1, 1, 2)); 58 < y < 480 and p.d.ellipse((x-q, y-q, x+q, y+q), fill=R_.choice(((210, 220, 255), (255, 225, 180), (120, 140, 230), (170, 120, 200))))
    for r in range(46, 0, -2): p.d.ellipse((470-r, 330-r, 470+r, 330+r), fill=(int(70+120*(1-r/46)), int(34+76*(1-r/46)), int(20+30*(1-r/46))))
    p.d.arc((390, 306, 550, 354), 0, 360, fill=(225, 190, 130), width=4)
    for x, y, n, c in ((470, 266, 'Tarn. Big. Friendly.', AM), (150, 150, 'A star', WH), (270, 372, 'Another star', WH), (124, 420, 'Smudge (clean window)', dim(WH, .7)), (430, 118, 'Not on the chart', RD)): p.d.rectangle((x-13, y-13, x+13, y+13), outline=c, width=2) if n[0] != 'T' else None; p.t(x+20 if n[0] != 'T' else x-60, y-12, n, 20, c)
    p.t(676, 56, 'IN VIEW', 24, AM)
    for i, (a, b, c) in enumerate((('Tarn', '0.8 AU', WH), ('Hesper II', '1.1 AU', WH), ('Veil nebula', '9 ly', WH), ('Home', '41 ly', CY), ('Unknown', '300 m', RD))): y = 94+i*50; p.box(676, y, 312, 42, dim(c, .4), dim(c, .06)); p.t(688, y+9, a, 22, WH); p.t(978, y+9, b, 22, c, 'ra')
    p.t(676, 362, 'The unknown one is', 21, dim(WH, .85)); p.t(676, 390, 'getting closer.', 21, dim(WH, .85)); p.box(676, 430, 312, 54, RD, dim(RD, .2)); p.t(832, 443, 'TELL SOMEBODY', 26, WH, 'ma'); p.done()
    p = P('seen', 'SEEN TODAY', AM, 'DAY 412')
    for i, (a, b, c) in enumerate((('Stars', '9,412', WH), ('Comets', '3', WH), ('Whales', '1', CY), ('Other ships', '0', WH), ('Socks', '1', AM), ('Eyes', '1', RD))): y = 56+i*58; p.box(14, y, 472, 50, dim(c, .4), dim(c, .07)); p.t(28, y+12, a, 25, WH); p.t(474, y+8, b, 32, c, 'ra')
    p.t(250, 418, 'Do not log Dave.', 23, dim(WH, .8), 'ma'); p.t(250, 448, 'Dave is a reflection.', 23, dim(WH, .8), 'ma'); p.done()
    p = P('shower', 'NEXT SHOWER', (190, 150, 255), 'METEORS'); PU = (190, 150, 255); [p.l([(x, y), (x+L, y-L*.45)], c, w) or p.d.ellipse((x-w-2, y-w-2, x+w+2, y+w+2), fill=WH) for x, y, L, w, c in ((60, 190, 150, 4, PU), (200, 130, 90, 2, dim(PU, .7)), (260, 230, 180, 5, PU), (120, 270, 80, 2, dim(PU, .6)), (380, 160, 90, 3, dim(PU, .8)))]
    p.t(250, 290, '22:00', 96, WH, 'ma'); p.t(250, 400, '120 AN HOUR', 28, PU, 'ma'); p.t(250, 442, 'Bring a blanket', 22, dim(WH, .8), 'ma'); p.done()
    # ---- stores: what there is, who asked for what, the robot's running count
    p = P('stock', 'STORES   WHAT WE THINK WE HAVE', AM, 'COUNTED TODAY')
    for i, (n, a, b, c) in enumerate((('Bolts, assorted', '41,208', .92, GR), ('Loo roll', '6,140', .71, GR), ('Soup, tinned', '9,377', .98, AM), ('Light bulbs', '212', .34, AM), ('Socks, left', '803', .80, GR), ('Socks, right', '12', .04, RD), ('Biscuits', '???', .5, RD))): y = 54+i*50; p.box(16, y, 636, 44, dim(c, .4), dim(c, .07)); p.t(30, y+10, n, 23, WH); p.bar(290, y+16, 200, 12, b, c); p.t(640, y+7, a, 27, c, 'ra')
    p.box(676, 54, 314, 168, dim(CY, .5), dim(CY, .07)); p.t(833, 64, 'THIS SHELF SAYS', 20, CY, 'ma'); p.t(833, 92, '100', 72, WH, 'ma'); p.t(833, 182, 'There are 99', 24, RD, 'ma'); p.box(676, 236, 314, 162, dim(AM, .5), dim(AM, .07)); p.t(692, 248, 'NEXT DELIVERY', 20, AM); p.t(692, 278, '9 months', 44, WH); p.t(692, 340, 'Please go easy on', 21, dim(WH, .85)); p.t(692, 366, 'the loo roll', 21, dim(WH, .85))
    for i, (t, c) in enumerate((('Aisle 2 is wound shut. Knock first', AM), ('Whoever has the long ladder: we know', RD))): p.d.ellipse((22, 424+i*34, 34, 436+i*34), fill=c); p.t(46, 417+i*34, t, 22, WH)
    p.done()
    p = P('order', 'REQUEST FORM', GR, 'NO. 7,031')
    for i, (a, b, c) in enumerate((('NAME', 'Dave', WH), ('ITEM', 'Rope', WH), ('HOW MUCH', 'Lots', WH), ('WHAT FOR', 'Reasons', AM), ('BACK BY', 'Maybe', AM))): y = 56+i*58; p.t(20, y+14, a, 20, dim(GR, .9)); p.box(170, y, 316, 48, dim(GR, .5), dim(GR, .08)); p.t(184, y+9, b, 28, c)
    p.d.rectangle((170, 358, 486, 414), outline=RD, width=4); p.t(328, 368, 'REFUSED', 36, RD, 'ma'); p.t(20, 432, 'He has a boat in lost property.', 20, dim(WH, .85)); p.t(20, 460, 'Do not give him the rope.', 20, dim(WH, .85)); p.done()
    p = P('tally', 'COUNTING', CY, 'TALLY'); p.t(250, 54, '9,412', 122, WH, 'ma'); p.t(250, 196, 'THINGS SO FAR', 26, CY, 'ma'); p.bar(24, 244, 452, 20, .63, GR)
    [p.l([(40+(i//5)*88+(i % 5)*14, 290), (40+(i//5)*88+(i % 5)*14, 354)] if i % 5 < 4 else [(30+(i//5)*88, 346), (96+(i//5)*88, 298)], AM, 5) for i in range(23)]
    p.t(250, 384, 'DO NOT TALK TO ME', 30, RD, 'ma'); p.t(250, 428, 'I will have to start again', 24, dim(WH, .85), 'ma'); p.done()
    # ---- escape pods: state of each pod, roll call, and the little screen inside a pod
    p = P('pods', 'ESCAPE PODS   READY TO GO', AM, 'WE ARE NOT GOING')
    for i, (n, st_, c, k) in enumerate((('OPTIMIST', 'READY', GR, 1.), ('DOROTHY', 'DOOR OPEN', AM, .62), ('PLAN B', 'READY', GR, 1.), ('PLAN C', 'READY', GR, .94))):
        x = 16+i*245; p.box(x, 54, 232, 300, dim(c, .6), dim(c, .07)); p.t(x+116, 62, f'{i+1}', 56, WH, 'ma'); p.t(x+116, 128, n, 26, c, 'ma'); p.d.rounded_rectangle((x+40, 170, x+192, 232), 30, outline=c, width=4); [p.d.ellipse((x+58+q*22, 192, x+72+q*22, 206), fill=c if (i, q) != (1, 5) else dim(c, .3)) for q in range(6)]; p.t(x+116, 244, st_, 28, c, 'ma'); p.t(x+14, 290, 'AIR', 20, WH); p.bar(x+62, 296, 154, 12, k, c); p.t(x+14, 318, 'SNACKS', 20, WH); p.bar(x+100, 324, 116, 12, (.8, .15, .9, .7)[i], (GR, RD, GR, GR)[i])
    p.t(20, 372, 'SEATS IN THIS ROOM   24', 30, WH); p.t(20, 414, 'Dorothy is short of snacks again', 24, AM); p.t(20, 450, 'Last real launch: never. Please keep it that way', 24, dim(WH, .85)); p.box(690, 372, 290, 104, dim(RD, .7), dim(RD, .1)); p.t(835, 382, 'ALL LEAVE', 40, RD, 'ma'); p.t(835, 434, 'locked. It is not a bell', 22, WH, 'ma'); p.done()
    p = P('muster', 'ROLL CALL', CY, 'LAST DRILL')
    for i, (n, t, c) in enumerate((('Bridge', '2:10', GR), ('Medbay', '2:45', GR), ('Galley', '4:02', AM), ('Offices', '9:51', AM), ('Gym', 'ran past', AM), ('Cat', 'first', GR), ('Dave', 'asleep', RD))): y = 54+i*50; p.box(14, y, 472, 43, dim(c, .4), dim(c, .07)); p.t(28, y+9, n, 25, WH); p.t(472, y+7, t, 27, c, 'ra')
    p.t(20, 414, 'Best time: 14 min 19 s', 26, WH); p.t(20, 450, 'Allowed time: 5 min', 26, RD); p.done()
    p = P('podnav', 'WHERE TO', GR, 'POD 2'); p.d.ellipse((150, 90, 350, 290), outline=dim(GR, .6), width=3); p.d.ellipse((200, 140, 300, 240), outline=dim(GR, .4), width=2); p.d.ellipse((240, 180, 260, 200), fill=WH); p.d.ellipse((330, 120, 356, 146), fill=AM); p.l([(250, 190), (290, 180), (320, 155), (343, 133)], GR, 4); p.t(364, 112, 'here-ish', 26, AM); p.t(266, 200, 'you', 26, WH)
    p.t(250, 306, 'NEAREST LAND', 26, GR, 'ma'); p.t(250, 338, '4 years', 64, WH, 'ma'); p.t(250, 416, 'Snacks for 3 days', 32, AM, 'ma'); p.t(250, 460, 'Pick a good film', 26, dim(WH, .85), 'ma'); p.done()
    # ---- EVA prep: suit check, airlock, who is outside
    p = P('suits', 'SUIT CHECK', CY, 'TICK THEM ALL')
    for i, (n, st_, c, a, b) in enumerate((('IRIS', 'READY', GR, 1., .96), ('OKORO', 'READY', GR, .98, 1.), ('BEA', 'ITCHY', AM, .92, .81), ('TOVE', 'PATCHED', AM, .88, .70), ('SPARE', 'WAVING', CY, 1., 1.))):
        x = 14+i*197; p.box(x, 54, 187, 306, dim(c, .6), dim(c, .07)); p.t(x+93, 60, n, 28, WH, 'ma'); p.d.ellipse((x+72, 98, x+114, 140), outline=c, width=4); p.d.rounded_rectangle((x+62, 144, x+124, 206), 14, outline=c, width=4); [p.d.line((x+93+e*31, 156, x+93+e*56, 196), fill=c, width=5) for e in (-1, 1)]; [p.d.line((x+93+e*16, 206, x+93+e*18, 246), fill=c, width=6) for e in (-1, 1)]; p.t(x+93, 254, st_, 26, c, 'ma'); p.t(x+12, 294, 'AIR', 20, WH); p.bar(x+62, 300, 112, 12, a, c); p.t(x+12, 322, 'WARM', 20, WH); p.bar(x+76, 328, 98, 12, b, c)
    p.t(20, 374, 'Helmets 9 of 10', 30, AM); p.t(20, 414, 'Whoever has the other one: the fish is fine', 24, WH); p.t(20, 450, 'Nobody goes out alone. Nobody goes out hungry', 24, dim(WH, .85)); p.box(690, 372, 290, 104, dim(GR, .7), dim(GR, .1)); p.t(835, 380, 'LEAKS  0', 42, GR, 'ma'); p.t(835, 434, 'that we know of', 24, WH, 'ma'); p.done()
    p = P('airlock', 'AIRLOCK', GR, 'AIR IN'); p.d.arc((110, 70, 390, 350), 150, 390, fill=dim(GR, .35), width=26); p.d.arc((110, 70, 390, 350), 150, 378, fill=GR, width=26); p.t(250, 150, '101', 90, WH, 'ma'); p.t(250, 246, 'kPa. Lovely', 28, GR, 'ma'); p.t(24, 350, 'INNER DOOR', 28, WH); p.t(476, 350, 'OPEN', 28, AM, 'ra'); p.t(24, 390, 'OUTER DOOR', 28, WH); p.t(476, 390, 'SHUT', 28, GR, 'ra'); p.t(250, 444, 'One door at a time. We checked why', 24, dim(WH, .85), 'ma'); p.done()
    p = P('outside', 'WHO IS OUT', AM, 'RIGHT NOW')
    for i, (n, t, c) in enumerate((('Nobody', '', GR), ('Spanner', '2 days', AM), ('Left glove', '31 days', AM), ('Sandwich', '1 year', RD))): y = 56+i*62; p.box(14, y, 472, 54, dim(c, .4), dim(c, .07)); p.t(28, y+12, n, 30, WH); p.t(472, y+12, t, 28, c, 'ra')
    p.t(20, 316, 'Outside: -270 C', 34, CY); p.t(20, 362, 'Wind: none', 34, CY); p.t(20, 408, 'Rain: none', 34, CY); p.t(20, 456, 'A nice day for it', 26, WH); p.done()
    # ---- laboratory: table of elements, rock analysis, Gerald, things growing in dishes
    p = P('elements', 'EVERYTHING THERE IS', AM, 'SO FAR'); q = "H He Li Be B C N O F Ne Na Mg Al Si P S Cl Ar K Ca Sc Ti V Cr Mn Fe Co Ni Cu Zn Ga Ge As Se Br Kr Rb Sr Y Zr Nb Mo Tc Ru Rh Pd Ag Cd In Sn Sb Te I Xe Cs Ba La Hf Ta W Re Os Ir Pt Au Hg Tl Pb Bi Po At Rn Fr Ra Ac Rf Db Sg Bh Hs Mt Ds Rg Cn Nh Fl Mc Lv Ts Og".split(); at = []
    for row in range(7): at += [(c, row) for c in ({0: [0, 17]}.get(row) or ([0, 1]+list(range(12, 18)) if row < 3 else range(18)))]
    for i, (n, (c, row)) in enumerate(zip(q, at)):
        k = RD if c == 0 and row else AM if c == 1 else CY if c < 12 else GR if c < 16 else (255, 120, 190) if c == 16 else (170, 140, 255); k = GR if i == 0 else k; x, y = 14+c*54, 52+row*52; p.box(x, y, 50, 48, dim(k, .7), dim(k, .16)); p.t(x+25, y+10, n, 25, WH, 'ma')
    p.t(130, 60, 'FOUND BY US', 34, WH); [(p.box(200+i*54, 104, 50, 48, WH, dim(k, .45)), p.t(225+i*54, 114, n, 25, WH, 'ma')) for i, (n, k) in enumerate((('Gd', GR), ('Sn', AM), ('Ot', RD), ('Zz', CY)))]; p.t(430, 116, 'pending', 26, dim(WH, .85))
    p.t(16, 430, 'New this week: Otto-ium. Heavy, noisy, falls over', 28, AM); p.t(16, 464, 'Ask before you mix any two of these. Then ask again', 26, dim(WH, .9)); p.done()
    p = P('spectrum', 'ROCK 7', CY, 'STILL A ROCK?'); p.graph(16, 56, 468, 180, GR, .05, .12)
    for x, h, n in ((70, 120, 'Fe'), (150, 70, 'Si'), (225, 150, 'Mg'), (330, 50, 'Ni'), (420, 100, '??')): c = RD if n == '??' else AM; p.d.polygon([(x-13, 236), (x, 236-h), (x+13, 236)], fill=dim(c, .8)); p.t(x, 240-h-30, n, 26, WH if c == AM else RD, 'ma')
    [p.d.line((20+i*2, 262, 20+i*2, 300), fill=tuple(int(255*max(0, 1-abs((i/230)*3-j-.5))) for j in (2.2, 1.2, .2))) for i in range(230)]; [p.d.line((x, 262, x, 300), fill=(0, 0, 0), width=4) for x in (70, 150, 225, 330, 420)]
    p.t(20, 316, 'Weight', 30, WH); p.t(480, 316, '41 kg, was 40', 30, AM, 'ra'); p.t(20, 358, 'Warm?', 30, WH); p.t(480, 358, 'a bit', 30, AM, 'ra'); p.t(20, 400, 'Heartbeat', 30, WH); p.t(480, 400, 'YES', 34, RD, 'ra'); p.t(250, 452, 'Probably fine', 28, GR, 'ma'); p.done()
    p = P('gerald', 'GERALD', (255, 120, 190), 'TODAY'); k = (255, 120, 190)
    for i, (n, v, c) in enumerate((('HAPPY', .96, GR), ('HUNGRY', .81, AM), ('SMUG', 1., k))): y = 60+i*50; p.t(20, y, n, 30, WH); p.bar(190, y+6, 290, 24, v, c)
    p.l([(16+i*4, 262+(-34 if i % 30 == 12 else 22 if i % 30 == 14 else -12 if i % 30 in (4, 20, 23) else 0)) for i in range(118)], k, 4); p.t(20, 304, 'Hearts', 30, WH); p.t(480, 304, '3, all good', 30, GR, 'ra'); p.t(20, 346, 'Arms', 30, WH); p.t(480, 346, '8 (count again)', 30, GR, 'ra'); p.t(20, 388, 'Games won', 30, WH); p.t(480, 388, '14 of 14', 30, k, 'ra'); p.t(250, 446, 'He knows where the key is', 28, AM, 'ma'); p.done()
    p = P('cultures', 'WHAT GREW', GR, 'DAY 9')
    for i, (n, c, t) in enumerate((('Dish 1', GR, 'fluff'), ('Dish 2', AM, 'fluff'), ('Dish 3', CY, 'a hat'), ('Dish 4', RD, 'waved'))):
        x, y = 128+(i % 2)*246, 126+(i//2)*176; p.d.ellipse((x-68, y-68, x+68, y+68), fill=dim(c, .15), outline=dim(WH, .7), width=3); [p.d.ellipse((a-r, b-r, a+r, b+r), fill=dim(c, rnd.uniform(.5, 1))) for a, b, r in [(x+rnd.uniform(-40, 40), y+rnd.uniform(-40, 40), rnd.uniform(5, 18)) for _ in range(12)]]; p.t(x, y+72, t, 26, c, 'ma')
    p.t(250, 420, 'Dish 4 has been moved', 28, WH, 'ma'); p.t(250, 456, 'to a higher shelf', 28, WH, 'ma'); p.done()
    # ---- computer room: NORA herself, how hot she is, what she is doing, who is waiting
    p = P('nora', 'NORA', AM, 'LISTENING'); [p.l([(40+i*4, 236+a*math.sin(i*.105+f)*math.sin(math.pi*i/230)**2*math.sin(i*.031+f)) for i in range(231)], dim(c, b), w) for a, f, c, b, w in ((120, 0, AM, 1, 6), (90, 1.1, RD, .8, 4), (70, 2.3, CY, .7, 3), (140, 3.0, AM, .35, 2))]
    p.t(500, 60, 'Good morning. I have done everything', 40, WH, 'ma'); p.t(500, 380, 'Shall I do it again?', 44, AM, 'ma'); p.t(20, 456, 'Thinking about: soup, prime numbers, you', 26, dim(WH, .9)); p.t(980, 456, 'Age 40. Feels 39', 26, dim(WH, .9), 'ra'); p.done()
    p = P('heat', 'HOW WARM', RD, 'CABINETS')
    for i in range(6):
        for j in range(4): v = [18, 21, 19, 24, 38, 22, 20, 26, 31, 22, 19, 23, 21, 20, 25, 19, 22, 18, 27, 20, 19, 21, 23, 20][i+j*6]; c = GR if v < 23 else AM if v < 32 else RD; x, y = 16+i*79, 56+j*74; p.box(x, y, 72, 66, dim(c, .8), dim(c, .28)); p.t(x+36, y+16, v, 32, WH, 'ma')
    p.t(20, 366, 'Hottest', 30, WH); p.t(480, 366, 'TOAST, 38 C', 30, RD, 'ra'); p.t(20, 408, 'Coldest', 30, WH); p.t(480, 408, 'Otto\'s chair', 30, CY, 'ra'); p.t(250, 456, 'Do not cook on the cabinets', 26, AM, 'ma'); p.done()
    p = P('work', 'WHAT I AM DOING', GR, '4,096 THINGS AT ONCE')
    for i, (n, v, c) in enumerate((('Flying the ship', .12, GR), ('Making air', .18, GR), ('Finding Dave\'s keys', .94, RD), ('Counting stars', .43, CY), ('Beating Gerald at chess', .05, AM), ('Being polite', .77, AM))): y = 58+i*54; p.t(20, y, n, 32, WH); p.bar(420, y+6, 440, 26, v, c); p.t(980, y, f'{int(v*100)}%', 32, c, 'ra')
    p.graph(20, 392, 560, 88, GR, .2, .5); p.t(610, 392, 'Spare time', 32, WH); p.t(980, 392, 'none', 32, RD, 'ra'); p.t(610, 440, 'Last asked how I am', 28, WH); p.t(980, 440, '9 days', 28, AM, 'ra'); p.done()
    p = P('queue', 'PLEASE WAIT', CY, 'IN ORDER')
    for i, (n, t, c) in enumerate((('Bridge', 'which way?', AM), ('Galley', 'eggs?', AM), ('Gym', 'music', GR), ('Medbay', 'itch?', AM), ('Dave', 'password', RD), ('Dave', 'password', RD), ('Dave', 'password', RD))): y = 54+i*54; p.box(14, y, 472, 47, dim(c, .4), dim(c, .07)); p.t(28, y+10, f'{i+1}  {n}', 27, WH); p.t(472, y+10, t, 27, c, 'ra')
    p.t(250, 446, 'It is "password", Dave', 30, WH, 'ma'); p.done()
    # ---- pilot cabins: the simulator, who flies, who landed where, the weather in space
    p = P('weather', 'WEATHER OUTSIDE', CY, 'SPACE')
    for i, (d, t, c) in enumerate((('Today', 'dark', CY), ('Tomorrow', 'dark', CY), ('Friday', 'dark, one comet', AM), ('Weekend', 'dark', CY))): y = 60+i*66; p.box(14, y, 472, 56, dim(c, .4), dim(c, .08)); p.t(28, y+12, d, 30, WH); p.t(472, y+12, t, 30, c, 'ra')
    p.t(20, 336, 'Outside', 32, WH); p.t(480, 336, '-270 C', 32, CY, 'ra'); p.t(20, 380, 'Wind', 32, WH); p.t(480, 380, 'no', 32, GR, 'ra'); p.t(250, 440, 'Take a jumper', 34, AM, 'ma'); p.done()
    p = P('sim', 'LANDING PRACTICE', GR, 'TRY 41'); k = random.Random(35)
    for _ in range(130): x, y = k.uniform(16, 984), k.uniform(52, 484); r = k.choice((1, 1, 2)); p.d.ellipse((x-r, y-r, x+r, y+r), fill=dim(WH, k.uniform(.3, .9)))
    p.d.polygon([(410, 250), (590, 250), (760, 484), (240, 484)], fill=dim(CY, .13)); p.l([(410, 250), (240, 484)], CY, 4); p.l([(590, 250), (760, 484)], CY, 4); [p.l([(500-90-170*((y-250)/234), y), (500+90+170*((y-250)/234), y)], dim(CY, .6), 2) for y in (262, 282, 314, 360, 424)]
    for y in (268, 296, 336, 392, 456): w = 6+(y-250)*.07; h = 5+(y-250)*.10; p.d.rectangle((500-w, y, 500+w, y+h), fill=WH)
    p.d.ellipse((430, 170, 570, 310), outline=GR, width=4); [p.l(q, GR, 4) for q in ([(380, 240), (430, 240)], [(570, 240), (620, 240)], [(500, 120), (500, 170)])]; [(p.l([(300, y), (350, y)], dim(GR, .7), 2), p.l([(650, y), (700, y)], dim(GR, .7), 2)) for y in (120, 160, 200, 240, 280)]
    for i, (a, b, c) in enumerate((('Speed', 'too much', RD), ('Height', 'too low', RD), ('Wheels', 'up', AM), ('Calm', '12%', AM))): p.t(20, 60+i*42, a, 30, WH); p.t(270, 60+i*42, b, 30, c, 'ra')
    p.t(980, 60, 'Crashes 40', 30, RD, 'ra'); p.t(980, 102, 'Landings 0', 30, GR, 'ra'); p.t(980, 144, 'Style 9 of 10', 30, AM, 'ra'); p.t(500, 66, 'PULL UP PLEASE', 40, AM, 'ma'); p.done()
    p = P('flyers', 'WHO FLIES TODAY', AM, 'DECK 35')
    for i, (n, t, c) in enumerate((('Magpie', '08:00', GR), ('Biscuit', '08:01', GR), ('Teapot', '10:30', GR), ('Badger', 'lost boots', AM), ('Otter', 'swimming', AM), ('The cat', 'not again', RD))): y = 56+i*58; p.box(14, y, 472, 50, dim(c, .4), dim(c, .07)); p.t(28, y+10, n, 30, WH); p.t(472, y+10, t, 30, c, 'ra')
    p.t(250, 424, 'Bring back the ship', 32, WH, 'ma'); p.t(250, 460, 'the same shape', 32, AM, 'ma'); p.done()
    p = P('landings', 'BEST LANDINGS', GR, 'THIS WEEK')
    for i, (n, v, c) in enumerate((('Teapot', .96, GR), ('Magpie', .83, GR), ('Otter', .71, GR), ('Biscuit', .55, AM), ('Badger', .32, AM), ('The cat', .99, CY))): y = 58+i*56; p.t(20, y, n, 32, WH); p.bar(170, y+5, 210, 28, v, c); p.t(480, y, f'{v*10:.1f}', 32, c, 'ra')
    p.t(250, 414, 'Biscuit: that was a', 30, WH, 'ma'); p.t(250, 450, 'cupboard, not a hangar', 30, RD, 'ma'); p.done()
    # ---- officer cabins: today's plan, letters, how well you slept
    p = P('myday', 'YOUR DAY', AM, 'DAY OFF: NO')
    for i, (t, n, d, c) in enumerate((('08:00', 'Look at the stars', 'done', GR), ('09:00', 'Point the ship', 'done', GR), ('10:30', 'Point it the other way', 'sorry', AM), ('12:00', 'Lunch', 'done twice', GR), ('14:00', 'Shout at Dave', 'now', RD), ('15:00', 'Say sorry to Dave', 'later', CY), ('22:00', 'Bath', 'please', CY))): y = 54+i*53; p.box(14, y, 700, 46, dim(c, .4), dim(c, .07)); p.t(28, y+9, t, 28, c); p.t(150, y+9, n, 28, WH); p.t(700, y+9, d, 28, c, 'ra')
    p.box(730, 54, 256, 364, dim(CY, .5), dim(CY, .07)); p.t(858, 62, 'SHIP', 30, CY, 'ma'); p.t(858, 104, 'Fine', 64, WH, 'ma'); p.t(858, 186, 'CREW', 30, CY, 'ma'); p.t(858, 226, 'Mostly', 58, AM, 'ma'); p.t(858, 306, 'DAVE', 30, CY, 'ma'); p.t(858, 346, 'Stuck', 58, RD, 'ma')
    p.t(20, 440, 'Reminder: you are in charge. Try to look it', 30, dim(WH, .9)); p.done()
    p = P('letters', 'LETTERS', CY, '3 NEW')
    for i, (n, t, c) in enumerate((('Mum', 'Are you eating?', AM), ('Mum', 'Are you sleeping?', AM), ('Mum', 'Reply to your mum', RD), ('Galley', 'Soup again', GR), ('Dave', 'I am stuck', GR), ('Dave', 'Still stuck', GR))): y = 56+i*62; p.box(14, y, 472, 54, dim(c, .45), dim(c, .08)); p.t(28, y+13, n, 28, c); p.t(472, y+13, t, 28, WH, 'ra')
    p.t(250, 446, 'Reply to your mum', 34, RD, 'ma'); p.done()
    p = P('sleep', 'SLEEP', (170, 140, 255), 'LAST NIGHT'); k = (170, 140, 255); q = [3, 3, 2, 1, 0, 0, 1, 0, 0, 3, 3, 1, 0, 0, 1, 2, 1, 3]; p.l([(24+i*26.5+e, 90+v*50) for i, v in enumerate([3-v for v in q]) for e in (0, 26)], k, 5); p.t(352-60, 60, 'cat', 26, AM, 'ma'); [p.l([(20, 90+i*50), (482, 90+i*50)], dim(k, .25), 2) for i in range(4)]
    p.t(20, 270, 'Asleep', 32, WH); p.t(480, 270, '5 h 10', 32, k, 'ra'); p.t(20, 316, 'Snoring', 32, WH); p.t(480, 316, 'deck 8 heard it', 32, RD, 'ra'); p.t(20, 362, 'Dream', 32, WH); p.t(480, 362, 'soup', 32, AM, 'ra'); p.t(250, 432, 'Bedtime was 2 hours ago', 32, k, 'ma'); p.done()
    # ---- briefing rooms: the big map, the plan, who has a question
    p = P('mission', 'MISSION 212: FETCH THE THING', AM, 'BE CAREFUL'); k = random.Random(212)
    for _ in range(170): x, y = k.uniform(16, 984), k.uniform(54, 484); r_ = k.choice((1, 1, 1, 2)); p.d.ellipse((x-r_, y-r_, x+r_, y+r_), fill=dim(WH, k.uniform(.25, .9)))
    [p.l([(x, 52), (x, 486)], dim(CY, .22), 1) for x in range(100, 1000, 100)]; [p.l([(12, y), (988, y)], dim(CY, .22), 1) for y in range(100, 480, 90)]
    for x, y, r_, c, n in ((130, 390, 34, CY, 'US'), (380, 170, 58, AM, 'HOT'), (610, 380, 46, (170, 140, 255), 'WET'), (850, 190, 72, RD, 'THE THING')): p.d.ellipse((x-r_, y-r_, x+r_, y+r_), fill=dim(c, .35), outline=c, width=4); p.t(x, y+r_+6, n, 32, c, 'ma')
    p.d.ellipse((730, 160, 970, 220), outline=dim(RD, .8), width=4); q = [(170, 370), (270, 320), (400, 285), (520, 300), (590, 280), (700, 240), (772, 215)]
    [p.l([(lerp_(a[0], b[0], i/8), lerp_(a[1], b[1], i/8)), (lerp_(a[0], b[0], (i+.55)/8), lerp_(a[1], b[1], (i+.55)/8))], GR, 6) for a, b in zip(q, q[1:]) for i in range(8)]; p.d.polygon([(792, 206), (764, 200), (774, 228)], fill=GR)
    p.box(690, 330, 292, 152, dim(AM, .7), (10, 6, 2)); p.t(836, 338, 'HOW FAR', 26, AM, 'ma'); p.t(836, 368, 'far', 48, WH, 'ma'); p.t(836, 430, 'Bring a snack', 30, GR, 'ma'); p.t(26, 62, 'This way, then that way', 32, GR); p.done()
    p = P('theplan', 'THE PLAN', GR, 'VERSION 9')
    for i, (t, c) in enumerate((('Go there', GR), ('Do not touch it', RD), ('Pick it up', AM), ('Run', AM), ('Say we were never there', CY))): y = 58+i*68; p.box(14, y, 472, 58, dim(c, .45), dim(c, .08)); p.t(30, y+10, str(i+1), 36, c); p.t(80, y+13, t, 32, WH)
    p.t(250, 414, 'Steps 2 and 3', 32, WH, 'ma'); p.t(250, 452, 'are being discussed', 32, RD, 'ma'); p.done()
    p = P('questions', 'QUESTIONS ASKED', CY, 'TODAY')
    for i, (n, v, c) in enumerate((('Dave', 41, RD), ('Magpie', 6, AM), ('Iris', 3, GR), ('Cook', 2, GR), ('Cat', 0, CY))): y = 60+i*56; p.t(20, y, n, 34, WH); p.bar(160, y+6, 240, 28, max(.02, v/41), c); p.t(480, y, str(v), 34, c, 'ra')
    p.t(250, 350, 'Good questions', 32, WH, 'ma'); p.t(250, 384, '1', 64, GR, 'ma'); p.t(250, 456, '(it was Iris)', 28, dim(WH, .9), 'ma'); p.done()
    # ---- operations: the whole ship, where everyone is, what they rang about
    p = P('allship', 'WHOLE SHIP', GR, 'ALL FINE, MOSTLY'); k = random.Random(38); L_ = 940; at = lambda t, h: (28+t*L_, 236-h*L_*.62)
    T_ = [(0, 0), (.12, .10), (.22, .15), (.25, .24), (.29, .26), (.32, .165), (.40, .12), (.44, .08), (.70, .08), (.72, .14), (.83, .155), (.90, .11), (1, .10)]; B_ = [(0, 0), (.08, .07), (.18, .10), (.22, .18), (.31, .185), (.35, .09), (.44, .07), (.70, .10), (.90, .09), (1, .07)]
    p.d.polygon([at(*q) for q in T_]+[at(t, -h) for t, h in B_[::-1]], fill=dim(GR, .16)); p.l([at(*q) for q in T_]+[at(1, -.07)], GR, 4); p.l([at(t, -h) for t, h in B_], GR, 4); hh = lambda Q, t: next((b+(d-b)*(t-a)/(c-a) for (a, b), (c, d) in zip(Q, Q[1:]) if t <= c), .07)
    for i in range(-16, 22):
        for j in range(94):
            t, h = .02+j*.0103, i*.0125
            if -hh(B_, t)+.012 < h < hh(T_, t)-.012 and k.random() < .5: x, y = at(t, h); p.d.rectangle((x-2, y-1, x+2, y+2), fill=k.choice((dim(AM, .8), dim(AM, .5), dim(GR, .8), dim(CY, .7))))
    [p.d.ellipse((974, 236+q-9, 994, 236+q+9), fill=CY) for q in (-40, -10, 20)]
    for x, n, v, c in ((14, 'AIR', 'GOOD', GR), (210, 'HEAT', 'COSY', GR), (406, 'SPEED', 'YES', CY), (602, 'SOUP', 'LOW', RD), (798, 'DAVE', 'AWAKE', AM)): p.box(x, 378, 186, 106, dim(c, .6), dim(c, .08)); p.t(x+93, 384, n, 28, dim(WH, .9), 'ma'); p.t(x+93, 420, v, 46, c, 'ma')
    p.t(980, 58, 'Something is squeaking', 28, AM, 'ra'); p.t(980, 92, 'near deck 21', 28, AM, 'ra'); p.done()
    p = P('where', 'WHERE IS EVERYONE', CY, 'NOW')
    for i, (n, v, c) in enumerate((('Asleep', 214, (170, 140, 255)), ('Eating', 131, AM), ('Working', 52, GR), ('Pretending', 48, CY), ('In a lift', 6, WH), ('Lost', 2, RD))): y = 60+i*54; p.t(20, y, n, 34, WH); p.bar(210, y+6, 190, 28, v/214, c); p.t(480, y, str(v), 34, c, 'ra')
    p.t(250, 396, 'If you are lost', 32, WH, 'ma'); p.t(250, 436, 'press any button', 32, RD, 'ma'); p.done()
    p = P('callers', 'CALLS TODAY', AM, 'RINGING')
    for i, (t, n, c) in enumerate((('What was that noise?', 31, RD), ('Is it lunch?', 28, AM), ('Is it lunch now?', 27, AM), ('Wrong number', 12, CY), ('Just breathing', 9, (170, 140, 255)), ('Actual problem', 1, GR))): y = 58+i*60; p.box(14, y, 472, 52, dim(c, .4), dim(c, .07)); p.t(28, y+11, t, 30, WH); p.t(474, y+9, str(n), 34, c, 'ra')
    p.t(250, 432, 'It was also lunch', 32, GR, 'ma'); p.done()
    # ---- senior cabins: the log, a list, the fish
    p = P('caplog', "CAPTAIN'S LOG", AM, 'PRIVATE')
    for i, (d, t, c) in enumerate(((408, 'Space.', WH), (409, 'Space.', WH), (410, 'A rock. Everyone came to look.', AM), (411, 'Space again.', WH), (412, 'Dave asked if we are lost. We are not.', WH), (413, 'We are a bit lost.', RD))): y = 58+i*56; p.box(14, y, 972, 48, dim(c, .3), dim(c, .06)); p.t(30, y+9, f'DAY {d}', 32, AM); p.t(200, y+9, t, 32, c)
    p.t(30, 410, 'Mood: calm', 32, GR); p.t(30, 446, 'Biscuits: 4', 32, RD); p.box(660, 404, 326, 78, dim(CY, .7), dim(CY, .10)); p.t(823, 424, 'ADD MORE SPACE', 34, CY, 'ma'); p.done()
    p = P('todo', 'THINGS TO DO', GR, 'CAPTAIN')
    for i, (t, ok) in enumerate((('Be in charge', 1), ('Look out of window', 1), ('Nod slowly', 1), ('Find out what', 0), ('the squeak is', None), ('Nap', 1), ('Second nap', 0))):
        y = 58+i*50
        if ok is not None: p.box(18, y+4, 34, 34, GR if ok else AM, dim(GR if ok else AM, .15))
        if ok: p.l([(24, y+20), (33, y+31), (48, y+8)], GR, 5)
        p.t(70, y+5, t, 34, dim(WH, .7) if ok else WH)
    p.t(250, 426, 'Very busy', 40, AM, 'ma'); p.done()
    p = P('fishes', 'THE FISH', CY, 'ALL 17')
    for i, (n, m, c) in enumerate((('Admiral', 'wet', CY), ('Pudding', 'wet', CY), ('Big Susan', 'wet', CY), ('Kevin', 'thinking', AM), ('Other Kevin', 'wet', CY), ('The rest', 'wet', CY))): y = 60+i*54; p.d.ellipse((22, y+8, 58, y+30), fill=(TINT := (AM, RD, CY, GR, GR, WH)[i])); p.d.polygon([(26, y+19), (10, y+8), (10, y+30)], fill=TINT); p.d.ellipse((46, y+13, 51, y+18), fill=(0, 0, 0)); p.t(76, y+2, n, 34, WH); p.t(480, y+2, m, 34, c, 'ra')
    p.t(250, 396, 'Water: yes', 34, GR, 'ma'); p.t(250, 438, 'Do not feed Dave', 32, RD, 'ma'); p.done()
    A.crop((0, 0, 4*N, ROWS*N)).save(path, optimize=True); A.crop((0, ROWS*N, 4*N, (ROWS+MORE)*N)).save(path.replace('screens_', 'screens2_'), optimize=True)
if __name__ == '__main__':
    import sys; draw(f'{sys.argv[1]}/screens_emissive.png')
