"""Club rooms (10) and training rooms (10). Clubs: theatre, model railway, giant chess, art and dancing, two of each. Training: class room (4), first aid (2), emergencies (2) and repairs (2). commons.py lays the rooms out."""
from commons import *
import commons, mess
from wintergarden import GREENS, tuft, back
TPAL = (dict(w=(.62, .66, .70), a=(.09, .17, .34), b=(.68, .34, .08), wood=PALEW), dict(w=(.70, .68, .60), a=(.10, .28, .26), b=(.62, .14, .08), wood=OAKW), dict(w=(.66, .62, .58), a=(.34, .12, .08), b=(.64, .48, .12), wood=PALEW)); GREY_ = (.30, .31, .32); SKINS = ((.62, .40, .26), (.36, .20, .12), (.74, .54, .40))
def ring_(n, r, z, a0=0.): return [V((r*math.cos(a0+2*math.pi*i/n), r*math.sin(a0+2*math.pi*i/n), z)) for i in range(n)]
# ================================================================== CLUBS
def costumes(s, c, p, g):
    """rail of costumes, a chest and hats"""
    changing.rail(s, c, g, ('band', 0)) if False else None
    cyl(s, (-.95, .32, 1.80), (.95, .32, 1.80), .018, None, 8, PAINT, CHROME); [cyl(s, (e*.93, y, 0), (e*.93, .32, 1.80), .016, None, 7, PAINT, CHROME) for e in (-1, 1) for y in (.06, .58)]; hit(c, -.95, .95, .05, .6, 1.8)
    for i in range(6): changing.coat(s, -.72+.29*i, .32, 1.72, (.95, .7, 1.1)[i % 3], ((.46, .05, .10), (.12, .18, .40), (.62, .46, .10), (.10, .30, .16), (.78, .76, .70), (.30, .08, .30))[i], ((.80, .62, .16), PAPERW)[i % 2], i)
def chest(s, c, p, g):
    bx(s, -.5, .5, .05, .55, 0, .42, OAKW, PAINT, .01); [bx(s, x-.03, x+.03, .045, .555, 0, .43, BRASSW) for x in (-.35, .35)]; s.mat(M.Translation((0, .06, .42)) @ M.Rotation(1.2, 4, 'X')); bx(s, -.5, .5, 0, .5, 0, .10, shade(OAKW, .8), PAINT, .01); s.mat(M()); hit(c, -.5, .5, .05, .55, .6); [blob(s, (g.uniform(-.35, .35), g.uniform(.2, .45), .43), (.13, .10, .07), CLOTH, q, .9, 9) for q in (REDD, NAVYW, (.70, .52, .10), LEAFG, PAPERW)]
    stores.hat(s, -.2, .35, .48, .4, INKW, .2); lathe(s, (.25, .33, .46), [(.085, 0), (.09, .05), (.11, .10), (.075, .05), (.08, 0)], 10, FOIL, (.70, .52, .16))
def bigstage(s, c, p, i, w):
    d = 3.0; bx(s, -w/2, w/2, 0, d, 0, .36, DARKW, PAINT, .01); [bx(s, -w/2+.04+k*(w-.08)/10, -w/2+.02+(k+1)*(w-.08)/10, .02, d-.02, .36, .366, shade(OAKW, .8+.05*(k % 4))) for k in range(10)]; bx(s, w/2-.95, w/2-.15, d, d+.32, 0, .18, OAKW); hit(c, -w/2, w/2, 0, d, .36); hit(c, w/2-.95, w/2-.15, d, d+.32, .18)
    [cloth(s, lambda u, v, e=e: V((e*(w/2-.02-u*w*.19), d-.12+.05*math.sin(u*40), .37+2.62*v)), 34, 1, p['a']) for e in (-1, 1)]; bx(s, -w/2, w/2, d-.22, d-.02, 2.95, 3.3, p['a'], CLOTH, .02); bx(s, -w/2, w/2, d-.02, d-.01, 2.95, 2.99, BRASSW)
    quad_(s, -w/2+.05, w/2-.05, .366, 2.9, .03, ((.10, .14, .30), (.46, .28, .16))[i]); [disc(s, (x, .04, z), RT, UPV, r, PAINT, q, 20) for x, z, r, q in (((-1.2, 2.3, .26, (.84, .80, .60)),) if i == 0 else ((1.1, 2.0, .34, (.86, .42, .08)),))]
    if i == 0:                                                                          # a balcony for Juliet
        bx(s, .3, 1.5, .05, .8, .36, 1.7, STONE_, PAINT, .01); [bx(s, .32+.16*k, .40+.16*k, .74, .82, 1.70, 2.05, STONE_) for k in range(8)]; bx(s, .26, 1.54, .72, .84, 2.05, 2.12, STONE_); hit(c, .3, 1.5, .05, .82, 2.1); [tuft(s, (x, .82, z), .16, .06, 5, GREENS[1], random.Random(k)) for k, (x, z) in enumerate(((.4, 1.0), (.6, 1.3), (.5, 1.55), (.42, .7), (.9, 1.6)))]
    else:                                                                               # a paper boat and three waves
        for k in range(3): F = [(-1.6, .5+.35*k, .37)]+[(-1.6+.1*q, .5+.35*k, .62+.09*math.sin(q*.9+k)) for q in range(33)]+[(1.6, .5+.35*k, .37)]; lounge.extrude(s, F, V((0, .02, 0)), PAINT, ((.08, .26, .40), (.12, .34, .48), (.18, .42, .54))[k])
        lounge.extrude(s, [(-.7, .66, .62), (-.45, .66, .42), (.45, .66, .42), (.7, .66, .62)], V((0, .05, 0)), PAINT, PAPERW); cyl(s, (0, .68, .6), (0, .68, 1.7), .015, None, 6, PAINT, OAKW); lounge.extrude(s, [(.04, .68, .75), (.04, .68, 1.65), (.6, .68, .8)], V((0, .01, 0)), CLOTH, REDD)
    T(s, ('ROMEO AND JULIET. IN SPACE. AGAIN', 'THE TEMPEST. BRING A TOWEL')[i], .13, -.3, .18, PAPERW, d+.002)
STONE_ = (.48, .46, .42)
def railway(s, c, p, i):
    """a model landscape 4.4 x 2.6 m with a railway going round it"""
    g = random.Random(40+i); a, b, h = 2.2, 1.3, .80; bx(s, -a, a, -b, b, .62, h, OAKW, PAINT, .01); [bx(s, x-.05, x+.05, y-.05, y+.05, 0, .62, DARKW) for x in (-a+.12, 0, a-.12) for y in (-b+.12, b-.12)]; hit(c, -a, a, -b, b, .85); land = ((.22, .36, .12), (.70, .66, .60))[i]; bx(s, -a+.05, a-.05, -b+.05, b-.05, h, h+.012, land)
    X, Y = a-.32, b-.32; tr = lambda t, o=0.: (lambda q: V(((X+o)*math.copysign(abs(math.cos(q))**.62, math.cos(q)), (Y+o)*math.copysign(abs(math.sin(q))**.62, math.sin(q)), h+.035)))(2*math.pi*t); n = 72
    for k in range(n):
        for o in (-.022, .022): cyl(s, tr(k/n, o), tr((k+1)/n, o), .004, None, 4, MECH, CHROME, False)
        u = (tr((k+.6)/n)-tr((k+.4)/n)).normalized(); w = V((-u.y, u.x, 0)); q = tr((k+.5)/n)-UPV*.012; s.face([q-u*.008-w*.04, q+u*.008-w*.04, q+u*.008+w*.04, q-u*.008+w*.04][::1 if u.cross(w).z > 0 else -1], PAINT, DARKW)
    for k in range(6):                                                                  # the train
        t = .10+.0245*k; q = tr(t); u = (tr(t+.004)-tr(t-.004)).normalized(); s.mat(M.Translation(q) @ M.Rotation(math.atan2(u.y, u.x), 4, 'Z')); q = (REDD, p['b'], p['b'], p['a'], p['a'], LEAFG)[5-k]
        if k == 5: bx(s, -.09, -.02, -.032, .032, .015, .10, REDD); cyl(s, (-.03, 0, .05), (.09, 0, .05), .028, None, 12, PAINT, REDD); cyl(s, (.06, 0, .07), (.06, 0, .115), .008, .014, 8, PAINT, INKW); [blob(s, (.06-.05*m, .01*m, .14+.035*m), (.018+.008*m,)*3, CLOTH, PAPERW, 1, 8) for m in range(4)]
        else: bx(s, -.085, .085, -.032, .032, .015, .085, q); [bx(s, x-.012, x+.012, -.0335, .0335, .05, .072, (.80, .74, .46)) for x in (-.05, 0, .05)]
        [cyl(s, (x, -.03, .012), (x, .03, .012), .012, None, 8, PAINT, INKW) for x in (-.05, .05)]; s.mat(M())
    for x, y, r, z in ((-.9, .25, .55, .55), (-.45, .45, .42, .38), (-1.2, -.1, .35, .28)):       # mountains
        R = [ring_(9, r*f*1., h+.01+z*(1-f)**1.1, .3*m) for m, f in enumerate((1., .62, .30, .02))]; R = [[V((x+q.x*g.uniform(.85, 1.1), y+q.y*g.uniform(.85, 1.1), q.z)) for q in o] for o in R]
        for m, (o, e) in enumerate(zip(R, R[1:])): [s.face([o[k], o[(k+1) % 9], e[(k+1) % 9], e[k]], PAINT, ((.30, .30, .22), (.40, .38, .35), (.82, .84, .86))[m]) for k in range(9)]
    for k in range(16):                                                                 # a town
        x, y = .15+.27*(k % 6)+g.uniform(-.04, .04), -.62+.36*(k//6)+g.uniform(-.03, .03); w, z = g.uniform(.05, .07), g.uniform(.08, .16); bx(s, x-w, x+w, y-w*.8, y+w*.8, h+.01, h+z, g.choice((PAPERW, (.62, .40, .24), (.70, .60, .36), (.44, .52, .56)))); q = [(x-w*1.1, y-w*.95, h+z), (x+w*1.1, y-w*.95, h+z), (x+w*1.1, y+w*.95, h+z), (x-w*1.1, y+w*.95, h+z)]; t0, t1 = (x-w*1.1, y, h+z+.05), (x+w*1.1, y, h+z+.05); [s.face(f, PAINT, (.46, .12, .06)) for f in ([q[0], q[1], t1, t0], [q[2], q[3], t0, t1], [q[1], q[2], t1], [q[3], q[0], t0])]
    for k in range(34): x, y = g.uniform(-X+.2, X-.2), g.uniform(-Y+.15, Y-.15); abs(x+.9) < .6 and y > -.45 or x > 0 and y < .35 or (cyl(s, (x, y, h+.01), (x, y, h+.03), .006, None, 4, PAINT, DARKW, False), cyl(s, (x, y, h+.03), (x, y, h+.03+.12), .035, .002, 7, CLOTH, shade((.08, .24, .08), g.uniform(.8, 1.3)), False))
    bx(s, .5, 1.3, Y-.30, Y-.13, h+.01, h+.05, STONE_); bx(s, .65, 1.15, Y-.29, Y-.16, h+.05, h+.17, (.62, .30, .14)); text(s, ('LITTLE EARTH', 'NORTH POLE')[i], .07, (0, -b-.003, .71), (1, 0, 0), UPV, PAINT, PAPERW, 2); text(s, 'THE 8:15 IS ON TIME. IT ALWAYS IS', .055, (0, b+.003, .71), RT, UPV, PAINT, PAPERW, 1); bx(s, 1.6, 2.0, b, b+.16, .70, .80, INKW); [cyl(s, (1.7+.1*k, b+.08, .80), (1.7+.1*k, b+.08, .83), .025, None, 10, PAINT, (REDD, LEAFG, PAPERW)[k]) for k in range(3)]
def giantchess(s, c, p, i):
    """a board of 4.4 m with pieces to be carried"""
    q = .55; bx(s, -2.3, 2.3, -2.3, 2.3, 0, .012, DARKW, CLOTH); g = random.Random(7+i)
    for a in range(8):
        for b in range(8): x, y = (a-4)*q, (b-4)*q; s.face([(x, y, .014), (x+q, y, .014), (x+q, y+q, .014), (x, y+q, .014)], PAINT, (.76, .70, .56) if (a+b) % 2 else (.13, .08, .06))
    PR = {'P': [(.13, 0), (.13, .05), (.06, .12), (.045, .30), (.09, .33), (.04, .35)], 'R': [(.16, 0), (.16, .07), (.09, .16), (.08, .46), (.13, .50), (.13, .62), (.09, .62), (.09, .56), (0, .56)], 'B': [(.16, 0), (.16, .07), (.07, .18), (.05, .50), (.10, .54), (.05, .57), (.085, .66), (.06, .76), (0, .84)], 'Q': [(.18, 0), (.18, .08), (.08, .22), (.055, .66), (.12, .72), (.06, .75), (.13, .92), (.05, .90), (0, .96)], 'K': [(.18, 0), (.18, .08), (.08, .22), (.06, .72), (.13, .78), (.07, .81), (.12, .98), (0, 1.02)], 'N': [(.16, 0), (.16, .07), (.10, .16), (.10, .24)]}
    for e, col in ((-1, (.80, .74, .60)), (1, (.09, .06, .055))):
        for k in range(16):
            t = 'RNBQKBNR'[k] if k < 8 else 'P'; x, y = (k % 8-3.5)*q, e*(3.5 if k < 8 else 2.5)*q
            if t == 'P' and g.random() < .4: y -= e*q*g.choice((1, 2))
            if t in 'NB' and g.random() < .5 and i: x += q*(1 if k < 4 else -1); y -= e*2*q
            lathe(s, (x, y, .014), PR[t], 14, PAINT, col); hit(c, x-.12, x+.12, y-.12, y+.12, .6)
            if t == 'P': blob(s, (x, y, .42), (.085,)*3, PAINT, col, 1, 12)
            if t == 'K': bx(s, x-.012, x+.012, y-.012, y+.012, 1.02, 1.16, col); bx(s, x-.045, x+.045, y-.012, y+.012, 1.08, 1.105, col)
            if t == 'N': F = [(-.10, .24), (.10, .24), (.09, .40), (.04, .52), (.16, .50), (.17, .57), (.04, .70), (-.03, .74), (-.10, .60), (-.12, .42)]; lounge.extrude(s, [(x-.04, y-e*a, b) for a, b in F], V((.08, 0, 0)), PAINT, col)
def easel(s, c, g, v):
    """easel with somebody's masterpiece"""
    [cyl(s, (e*.30, -.05, 0), (e*.05, .08, 1.75), .016, None, 6, PAINT, PALEW) for e in (-1, 1)]; cyl(s, (0, .55, 0), (0, .10, 1.65), .016, None, 6, PAINT, PALEW); hit(c, -.3, .3, -.1, .5, 1.6); bx(s, -.38, .38, -.08, 0, .72, .75, PALEW); s.mat(M.Translation((0, -.06, .75)) @ M.Rotation(-.09, 4, 'X')); bx(s, -.36, .36, 0, .02, 0, .80, PAPERW, CLOTH); R_ = V((1, 0, 0)); f = lambda x, z, r, q, n=14: disc(s, (x, -.002-.0006*(len(s.f) % 9), z), R_, UPV, r, PAINT, q, n)
    if v == 0: s.face([(-.33, -.001, .03), (.33, -.001, .03), (.33, -.001, .77), (-.33, -.001, .77)], PAINT, (.10, .16, .36)); f(.12, .55, .12, (.84, .70, .24)); [f(g.uniform(-.3, .3), g.uniform(.35, .74), .012, PAPERW, 6) for _ in range(14)]; f(-.12, .16, .13, (.14, .28, .14))
    elif v == 1: [f(g.uniform(-.24, .24), g.uniform(.12, .66), g.uniform(.03, .12), g.choice((REDD, (.80, .60, .08), NAVYW, LEAFG, INKW)), g.choice((3, 4, 14))) for _ in range(16)]
    else: f(0, .42, .20, (.72, .52, .38)); [f(e*.07, .47, .025, INKW) for e in (-1, 1)]; f(.02, .38, .035, (.62, .34, .24), 3); s.face([(-.09, -.012, .31), (.09, -.012, .31), (.05, -.012, .28), (-.05, -.012, .28)], PAINT, REDD)
    s.mat(M())
def stilllife(s, c, g, v):
    """plinth with what everybody is painting"""
    bx(s, -.45, .45, -.45, .45, 0, .78, PAPERW); hit(c, -.45, .45, -.45, .45, .9); cloth(s, lambda a, b: V(((a-.5)*1.1, .47-1.0*b if b < .92 else -.47, .79+.02*math.sin(a*14)*b if b < .92 else .79-(b-.92)*4)), 14, 12, (.40, .08, .10)); lathe(s, (-.15, .1, .80), [(.06, 0), (.13, .12), (.10, .26), (.05, .32), (.075, .38), (.05, .37), (0, .3)], 16, PAINT, (.12, .28, .38)); [blob(s, (x, y, .85), (.05,)*3, PAINT, q, 1, 9) for x, y, q in ((.12, -.1, REDD), (.22, 0, (.82, .60, .08)), (.10, .05, (.24, .42, .10)))]; wash.duck_(s, .25, -.22, .80, 1., 3.)
def sculpture(s, c, p, i):
    cyl(s, (0, 0, 0), (0, 0, .55), .38, .36, 24, PAINT, PAPERW); hit(c, -.36, .36, -.36, .36, 1.7); q = (FOIL, (.52, .34, .14)) if i else (PAINT, (.70, .68, .62))
    if i: [gym.ring(s, (0, 0, 1.12+.02*k), V((math.cos(k*.8), math.sin(k*.8), 0)), V((-.3*math.sin(k*.8), .3*math.cos(k*.8), .95)), .50-.09*k, .028, q[1], 26, q[0]) for k in range(5)]
    else: [blob(s, (0, 0, z), r, q[0], q[1], .9, 14) for z, r in ((.75, (.22, .18, .20)), (1.10, (.19, .15, .24)), (1.52, (.13, .15, .17)))]; [cyl(s, (e*.17, 0, 1.25), (e*.30, -.10, .95), .05, .04, 10, PAINT, q[1]) or cyl(s, (e*.30, -.10, .95), (e*.05, -.20, 1.36), .04, .035, 10, PAINT, q[1]) for e in (-1, 1)]; blob(s, (0, -.15, 1.5), (.03, .04, .05), PAINT, q[1], 1, 8)
    text(s, ('THE THINKER, THINKING ABOUT LUNCH', 'SATURN, FROM MEMORY')[i], .038, (0, -.385, .3), (1, 0, 0), UPV, PAINT, INKW, 1)
def mirror(s, c, w):
    bx(s, -w/2, w/2, 0, .03, .15, 2.35, INKW); n = round(w/1.2); [quad_(s, -w/2+w*k/n+.02, -w/2+w*(k+1)/n-.02, .18, 2.32, .032, (.50, .58, .62), FOIL) for k in range(n)]; cyl(s, (-w/2, .22, 1.02), (w/2, .22, 1.02), .022, None, 10, PAINT, PINE); [cyl(s, (x, 0, .98), (x, .22, 1.02), .012, None, 6, PAINT, CHROME) for x in [-w/2+.1+(w-.2)*k/n for k in range(n+1)]]; hit(c, -w/2, w/2, 0, .24, 1.05)
def dancefloor(s, c, p, i, w):
    n = int(w/.6); g = random.Random(i)
    for a in range(n):
        for b in range(n): x, y = (a-n/2)*.6, (b-n/2)*.6; lit = g.random() < .3; bx(s, x+.01, x+.59, y+.01, y+.59, 0, .012, ((.20, .10, .24), (.10, .18, .30), (.32, .12, .10))[(a+2*b) % 3]); lit and s.face([(x+.03, y+.03, .013), (x+.57, y+.03, .013), (x+.57, y+.57, .013), (x+.03, y+.57, .013)], PAINT, ((.80, .30, .50), (.20, .60, .74), (.84, .66, .14))[(a+b) % 3])
    o = V((0, 0, 2.62)); cyl(s, o+UPV*.28, (0, 0, 3.38), .008, None, 6, PAINT, CHROME); R = [[o+V((.28*math.sin(math.pi*v/9)*math.cos(math.pi*u/8), .28*math.sin(math.pi*v/9)*math.sin(math.pi*u/8), -.28*math.cos(math.pi*v/9))) for u in range(16)] for v in range(10)]; [s.face([R[v][u], R[v][(u+1) % 16], R[v+1][(u+1) % 16], R[v+1][u]], FOIL, shade((.60, .64, .68), g.uniform(.5, 1.3))) for v in range(9) for u in range(16)]
def deck(s, c, p):
    """disc jockey's desk with two boxes"""
    bx(s, -.9, .9, .45, 1.05, 0, .95, INKW, PAINT, .01); quad_(s, -.8, .8, .15, .8, 1.053, p['a']); T(s, 'DJ KEVIN', .24, 0, .52, PAPERW, 1.056); T(s, 'NO REQUESTS. ESPECIALLY YOURS, MARCO', .05, 0, .26, PAPERW, 1.056); hit(c, -.9, .9, .45, 1.05, 1.); [(cyl(s, (x, .75, .95), (x, .75, .97), .17, None, 24, PAINT, GREY_), cyl(s, (x, .75, .97), (x, .75, .976), .15, None, 24, PAINT, INKW), cyl(s, (x, .75, .976), (x, .75, .979), .05, None, 12, PAINT, REDD)) for x in (-.5, .5)]; bx(s, -.18, .18, .58, .92, .95, .99, GREY_); [cyl(s, (-.12+.08*(k % 4), .66+.09*(k//4), .99), (-.12+.08*(k % 4), .66+.09*(k//4), 1.01), .015, None, 7, PAINT, PAPERW) for k in range(12)]
    for e in (-1, 1): bx(s, e*1.35-.3, e*1.35+.3, .05, .60, 0, 1.6, INKW, PAINT, .015); hit(c, e*1.35-.3, e*1.35+.3, .05, .6, 1.6); [(cyl(s, (e*1.35, .60, z), (e*1.35, .615, z), r, None, 20, PAINT, GREY_), cyl(s, (e*1.35, .615, z), (e*1.35, .618, z), r*.8, None, 20, PAINT, INKW), cyl(s, (e*1.35, .618, z), (e*1.35, .635, z), r*.3, r*.2, 12, PAINT, CHROME)) for z, r in ((.42, .24), (1.0, .20), (1.4, .09))]
def cl_theatre(r, i, j, p, g, A):
    wall(r, 6.2, 3.4, bigstage, p, i, 6.0) or wall(r, 4.6, 3.4, bigstage, p, i, 4.4); n = 0
    while n < min(5, int(A/38)) and island_at(r, 2.6, 1.6, f'Audience_{j % 4}', commons.audience, j % 4, clear=.7): n += 1
    wall(r, 2.0, .65, costumes, p, g); wall(r, 1.1, .6, chest, p, g); A > 200 and cosy(r, j % 4, p, 1, A); return (('THE GLOBE', 'ALL THE SHIP IS A STAGE'), ('LITTLE THEATRE', 'BIG FEELINGS'))[i]
def cl_trains(r, i, j, p, g, A): mid(r, 4.5, 2.8, railway, p, i, clear=1.0, far=24); wall(r, 1.7, .62, changing_bench, p, g); books(r, j % 4, 3, 1.2, 'L'); cosy(r, j % 4, p, 1+(A > 200), A); hang(r, 2.4, chart, 9+2*i); return (('RAILWAY CLUB', 'THE ONLY TRAIN FOR 9 LIGHT YEARS'), ('MIND THE GAP', 'IT IS 40 TRILLION KM WIDE'))[i]
def changing_bench(s, c, p, g): import wintergarden; wintergarden.potting(s, c, p, g)
def cl_chess(r, i, j, p, g, A):
    mid(r, 4.7, 4.7, giantchess, p, i, clear=.9, far=24); n = 0
    while n < int(A/70) and island_at(r, 2.5, 2.5, f'Cards_{j % 4}{n % 2}', cardtable, (j % 4, n % 2)): n += 1
    books(r, j % 4, 2); cosy(r, j % 4, p, 1, A); hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, ('LADDER', '1  THE COOK', '2  THE COMPUTER', '9  MARCO'), z)); return (('CHECKMATES', 'LIFT WITH YOUR KNEES'), ('KNIGHT SHIFT', 'TOUCHED IS MOVED. SO IS YOUR BACK'))[i]
def cl_art(r, i, j, p, g, A):
    n = 0; island_at(r, 1.0, 1.0, 'Still', stilllife, 0, clear=1.1)
    while n < min(8, int(A/22)) and island_at(r, .75, .75, f'Easel{n % 3}', easel, n % 3, clear=.75): n += 1
    [mid(r, .85, .85, sculpture, p, q, clear=.8, far=24) for q in (0, 1)]; wall(r, 1.7, .62, changing_bench, p, g); [hang(r, .7, picture, f'{r.id}a{q}', z=1.72) for q in range(5)]; cosy(r, j % 4, p, 1, A); return (('ART CLUB', 'IT IS SUPPOSED TO BE A HORSE'), ('THE STUDIO', 'PAINT WHAT YOU SEE. SORRY, DUCK'))[i]
def cl_dance(r, i, j, p, g, A): w = 6.0 if A > 170 else 4.8; mid(r, w, w, dancefloor, p, i, w, clear=.9, far=24) or mid(r, 3.6, 3.6, dancefloor, p, i, 3.6, clear=.9, far=24); wall(r, 3.4, 1.4, deck, p); wall(r, 6.1, .26, mirror, 6.0) or wall(r, 3.7, .26, mirror, 3.6); cosy(r, j % 4, p, 2, A); [island_at(r, 2.5, 2.5, f'Cards_{j % 4}{q}', cardtable, (j % 4, q)) for q in range(2)]; return (('LAST DANCE', 'IT NEVER IS'), ('TWO LEFT FEET', 'BOTH WELCOME'))[i]
# ================================================================== TRAINING
def teach(s, c, i):
    L = (('LESSON 41: AIR', '1. HAVE SOME', '2. KEEP IT INSIDE', '3. SEE 1'), ('MEETING ALIENS', 'WAVE. NOT THAT HAND', 'NO SUDDEN PUDDING', 'IF IN DOUBT: BE FURNITURE'), ('NAVIGATION', 'LEFT. NO, THE OTHER LEFT', 'SPACE IS MOSTLY AHEAD', 'HOMEWORK: FIND EARTH'), ('REACTOR BASICS', 'HOT IS BAD', 'VERY HOT IS WORSE', 'QUIET IS THE WORST'))[i]
    board(s, c, 2.6, 1.25, L, 1.65); display(s, ('planet', 'comms', 'nav', 'reactor')[i], (-1.95, .02, 1.65), RT, UPV, 1.0 if i != 2 else 1.2, 1.0 if i != 2 else .6, 0, .03); s.mat(M.Translation((1.3, .75, 0))); bx(s, -.35, .35, -.2, .2, 0, 1.0, OAKW, PAINT, .01); bx(s, -.4, .4, -.26, .24, 1.0, 1.04, DARKW); sheets(s, 0, 0, 1.04, 3, random.Random(i)); s.mat(M()); hit(c, .95, 1.65, .5, 1.0, 1.05)
def pupil(s, c, g, v):
    """double desk with two chairs, facing -y: the board is in front"""
    p = TPAL[v % 3]; bx(s, -.7, .7, -.30, .22, .70, .74, p['wood'], PAINT, .008); [bx(s, e*.64-.02, e*.64+.02, -.26, .18, 0, .70, GREY_) for e in (-1, 1)]; bx(s, -.62, .62, -.27, -.255, .35, .70, shade(p['a'], 1.2)); hit(c, -.7, .7, -.3, .22, .74); [chair(s, e*.34+g.uniform(-.04, .04), .48, math.pi+g.uniform(-.15, .15), p['b'], GREY_) for e in (-1, 1)]; hit(c, -.55, .55, .28, .68, .46); sheets(s, -.3, -.02, .741, 2, g); lounge.book(s, .32, 0, .741, g.uniform(-.2, .2), SPINES[v]); cyl(s, (.05, -.1, .745), (.17, -.04, .745), .005, None, 5, PAINT, (.80, .55, .08))
def dummy(s, c, g, v):
    """rescue dummy on a mat"""
    bx(s, -1.0, 1.0, -.42, .42, 0, .05, ((.10, .24, .42), (.46, .12, .10))[v], CLOTH, .015); hit(c, -1.0, 1.0, -.42, .42, .2); q = SKINS[v]; t = ((.72, .30, .06), (.16, .40, .36))[v]; blob(s, (-.72, 0, .16), (.12, .095, .11), PAINT, q, 1, 14); blob(s, (-.74, 0, .245), (.02, .018, .03), PAINT, q, 1, 7); [blob(s, (-.77, e*.035, .245), (.012, .012, .008), PAINT, INKW, 1, 6) for e in (-1, 1)]; cyl(s, (-.62, 0, .15), (-.52, 0, .15), .05, None, 9, PAINT, q); blob(s, (-.28, 0, .16), (.30, .19, .115), CLOTH, t, .7, 14)
    [cyl(s, (-.48, e*.19, .15), (.05, e*.30, .09), .05, .04, 9, CLOTH, t) or blob(s, (.10, e*.31, .09), (.06, .04, .03), PAINT, q, 1, 8) for e in (-1, 1)]; [cyl(s, (.02, e*.09, .14), (.72, e*.13, .11), .075, .055, 9, CLOTH, NAVYW) or blob(s, (.80, e*.13, .13), (.05, .05, .10), CLOTH, INKW, .8, 8) for e in (-1, 1)]; bx(s, -.38, -.18, -.08, .08, .272, .277, PAPERW); bx(s, -.33, -.23, -.015, .015, .277, .279, REDD); bx(s, -.295, -.265, -.05, .05, .277, .2795, REDD)
def aidwall(s, c, z):
    bx(s, -1.1, 1.1, 0, .03, z-.6, z+.6, PAPERW); bx(s, -1.05, -.45, .03, .10, z-.35, z+.35, (.10, .42, .16), PAINT, .01); bx(s, -.80, -.70, .10, .105, z-.18, z+.18, PAPERW); bx(s, -.93, -.57, .10, .105, z-.05, z+.05, PAPERW)
    for i, t in enumerate(('1. IS IT SAFE? GO', '2. IS IT ALIVE? ASK', '3. IS IT MARCO? SIGH', '4. PRESS HARD AND FAST', '5. SING. ANY SONG', '6. CALL THE MEDICS')): T(s, t, fitted(t, .095, 1.35), .33, z+.42-.17*i, (INKW, REDD)[i % 2], .033)
def airlockset(s, c, p):
    """practice door with a wheel, a frame and a sign; behind it is a wall"""
    bx(s, -.9, .9, 0, .16, 0, 2.6, GREY_, HULL, .02); bx(s, -.62, .62, .16, .24, .12, 2.25, (.70, .50, .06), PAINT, .03); [bx(s, -.9+.225*k, -.9+.225*k+.11, .16, .165, 2.30, 2.45, INKW) for k in range(8)]; gym.ring(s, (0, .34, 1.15), V((1, 0, 0)), UPV, .24, .02, REDD, 20); [cyl(s, V((0, .34, 1.15)), V((.24*math.cos(a), .34, 1.15+.24*math.sin(a))), .012, None, 6, PAINT, REDD) for a in (.5, 2.6, 4.7)]; cyl(s, (0, .24, 1.15), (0, .36, 1.15), .03, None, 9, MECH, CHROME); cyl(s, (0, .24, 1.75), (0, .25, 1.75), .17, None, 20, PAINT, (.02, .02, .03)); hit(c, -.9, .9, 0, .3, 2.6); T(s, 'PRACTICE DOOR', .10, 0, 2.52, PAPERW, .163); T(s, 'LEADS TO A WALL. BE BRAVE', .055, 0, .42, INKW, .243)
def raft(s, c, p):
    """escape pod seat trainer: four seats in a ring under a frame"""
    cyl(s, (0, 0, 0), (0, 0, .12), 1.35, None, 28, PAINT, GREY_); cyl(s, (0, 0, .12), (0, 0, .125), 1.25, None, 28, FLOOR, p['a']); hit(c, -.95, .95, -.95, .95, .12); cyl(s, (0, 0, .12), (0, 0, 2.3), .06, None, 12, PAINT, p['b']); hit(c, -.1, .1, -.1, .1, 2.2)
    for k in range(4):
        a = k*math.pi/2+.785; s.mat(M.Rotation(a, 4, 'Z') @ M.Translation((0, .55, .12))); bx(s, -.25, .25, -.20, .28, .25, .42, INKW, CLOTH, .03); bx(s, -.25, .25, -.32, -.18, .25, 1.35, INKW, CLOTH, .04); [bx(s, e*.12-.025, e*.12+.025, -.18, -.165, .45, 1.2, (.80, .50, .05), CLOTH) for e in (-1, 1)]; s.mat(M()); q = M.Rotation(a, 4, 'Z') @ V((0, .6, 0)); hit(c, q.x-.28, q.x+.28, q.y-.28, q.y+.28, 1.3)
        [cyl(s, (1.25*math.cos(a+.785+.196*m), 1.25*math.sin(a+.785+.196*m), 2.3), (1.25*math.cos(a+.785+.196*(m+1)), 1.25*math.sin(a+.785+.196*(m+1)), 2.3), .03, None, 7, PAINT, p['b'], False) for m in range(8)]; cyl(s, (0, 0, 2.27), (1.25*math.cos(a+.785), 1.25*math.sin(a+.785), 2.3), .025, None, 7, PAINT, p['b'])
def workb(s, c, g, v):
    """bench with a broken thing on it"""
    bx(s, -.9, .9, -.38, .38, .84, .90, PALEW, PAINT, .01); [bx(s, e*.8-.04, e*.8+.04, f*.30-.04, f*.30+.04, 0, .84, GREY_) for e in (-1, 1) for f in (-1, 1)]; bx(s, -.8, .8, -.32, .32, .20, .23, GREY_); hit(c, -.9, .9, -.38, .38, .9); [bx(s, x-.2, x+.2, -.2, .2, .23, .5, q, PAINT, .01) for x, q in ((-.45, REDD), (.1, NAVYW), (.55, (.62, .46, .10)))]
    if v == 0: cyl(s, (-.35, 0, 1.06), (.25, 0, 1.06), .15, None, 18, MECH, STEEL); [cyl(s, (x, 0, 1.06), (x+.03, 0, 1.06), .175, None, 18, MECH, GUN) for x in (-.35, -.05, .22)]; bx(s, -.3, .2, -.1, .1, .90, .94, GUN); [cyl(s, (.45+.09*k, .1*(-1)**k, .90), (.45+.09*k, .1*(-1)**k, .93), .03, None, 6, MECH, CHROME) for k in range(4)]
    else: bx(s, -.4, .1, -.2, .2, .90, 1.2, (.16, .28, .20), PAINT, .01); bx(s, -.36, .06, -.205, -.2, .95, 1.15, INKW); [cyl(s, (-.3+.08*k, -.2, 1.0+.03*(k % 3)), (-.2+.12*k, -.33, .91), .006, None, 5, PAINT, (REDD, NAVYW, (.8, .6, .1), LEAFG)[k % 4]) for k in range(5)]; blob(s, (.5, .05, .95), (.05, .05, .05), GLASS, OFF, 1, 9)
    cyl(s, (.3, -.25, .912), (.6, -.2, .912), .009, None, 6, MECH, CHROME); cyl(s, (.22, -.263, .912), (.3, -.25, .912), .017, None, 8, PAINT, REDD); lamp(s, .75, .22, .90, .42, (.62, .14, .06), GUN, .11)
def toolwall(s, c, p, z):
    bx(s, -1.1, 1.1, 0, .03, z-.55, z+.55, shade(p['a'], .9)); T(s, 'EVERYTHING BACK IN ITS PLACE. WE COUNT', .055, 0, z+.48, PAPERW, .032)
    for k in range(7): x = -.95+.16*k; h = .20+.03*k; cyl(s, (x, .05, z+.34), (x, .05, z+.34-h), .010, None, 6, MECH, CHROME); gym.ring(s, (x, .05, z+.34-h-.02), V((1, 0, 0)), UPV, .024, .009, CHROME, 8, MECH)
    for k in range(6): x = .28+.13*k; cyl(s, (x, .05, z+.34), (x, .05, z+.22), .018, None, 8, PAINT, (REDD, NAVYW, (.8, .6, .1))[k % 3]); cyl(s, (x, .05, z+.22), (x, .05, z+.05), .006, None, 5, MECH, CHROME)
    [(cyl(s, (x, .05, z-.42), (x, .05, z-.12), .014, None, 6, PAINT, PINE), bx(s, x-.09, x+.09, .03, .08, z-.14, z-.07, GUN, MECH, .006)) for x in (-.7, -.35, 0)]; bx(s, .4, .95, .03, .06, z-.35, z-.12, CHROME, MECH); quad_(s, .5, .8, z-.30, z-.16, .062, PAPERW)
def rows_of(r, key, fn, v, w, d, gx, gy, most, face):
    """desks in rows, all looking at the wall `face`"""
    t, n = face['t'], face['n']; o = face['a']+t*face['L']/2; k = 0
    for b in range(9):
        for a in sorted(range(-5, 6), key=abs):
            q = o+t*a*gx+n*(2.6+b*gy)
            if k < most and r.poly.buffer(-.72, join_style=2).contains(Point(q+t*(w/2-.05))) and r.poly.buffer(-.72, join_style=2).contains(Point(q-t*(w/2-.05))) and r.free(q, t, n, w, d, .0): unit(r, f'{key}{k % 4}', fn, (v, k % 4)[1], q, t, n); k += 1
    return k
def tr_class(r, i, j, p, g, A):
    e = wall(r, 5.1, 1.1, teach, i) or wall(r, 3.0, .12, lambda s, c: board(s, c, 2.6, 1.1, ('SMALL CLASS', 'BIG WORDS', 'BREATHE IN TURNS'), 1.65)); n = rows_of(r, 'Pupil_', pupil, 0, 1.45, 1.05, 2.15, 1.65, 18, e) if e else 0; n or [back(r, 1.45, .95, f'Pupil_{k}', pupil, k) for k in range(4)]; books(r, j % 4, 2); return (('CLASS ROOM 1', 'THERE WILL BE A TEST'), ('CLASS ROOM 2', 'THERE WAS A TEST'), ('CLASS ROOM 3', 'YOU MISSED THE TEST'), ('CLASS ROOM 4', 'THE TEST MISSED YOU'))[i]
def tr_aid(r, i, j, p, g, A):
    n = 0; hang(r, 2.3, aidwall)
    while n < min(10, 2+int(A/22)) and island_at(r, 2.1, .95, f'Dummy{n % 2}', dummy, n % 2): n += 1
    wall(r, 1.5, .55, changing.pc_medic, dict(p), g); wall(r, 1.65, .55, wash.basins, 2, dict(p, k=(.70, .71, .68)), r.id); return (('FIRST AID SCHOOL', 'NOBODY HAS DIED. THEY ARE RUBBER'), ('RESCUE CLASS', 'SAVE ANNIE. SHE HAS HAD A LONG DAY'))[i]
def tr_alarm(r, i, j, p, g, A): wall(r, 1.9, .9, airlockset, p); mid(r, 2.8, 2.8, raft, p, clear=.85, far=24); [mid(r, 2.8, 2.8, raft, p, clear=.85, far=24) for _ in range(min(3, int(A/90)))]; wall(r, 1.5, .5, changing.pc_fire, p, g); wall(r, 1.5, .5, changing.pc_space, dict(p, k=(.17, .19, .20)), g); [island_at(r, 2.1, .95, f'Dummy{q % 2}', dummy, q % 2) for q in range(1+min(4, int(A/60)))]; A > 120 and rows_of(r, 'Pupil_', pupil, 0, 1.45, 1.05, 2.15, 1.65, 8, max(r.edges, key=lambda e: e['L'])); hang(r, 1.45, lambda s, c, z: board(s, c, 1.4, .9, ('ALARM?', 'WALK. DO NOT RUN', 'LEAVE THE CAT. IT LEFT FIRST', 'COUNT TO 14. ALL HERE?'), z)); return (('EMERGENCY SCHOOL', 'PANIC IS LESSON NINE'), ('DRILL ROOM', 'THIS IS ONLY A DRILL. PROBABLY'))[i]
def tr_repair(r, i, j, p, g, A):
    n = 0; hang(r, 2.3, toolwall, p)
    while n < min(10, 1+int(A/20)) and island_at(r, 1.9, .85, f'Workb{n % 2}', workb, n % 2, clear=.85): n += 1
    wall(r, 1.5, .5, changing.pc_cargo, p, g); return (('REPAIR SCHOOL', 'TWO PARTS LEFT OVER IS NORMAL'), ('FIX IT YOURSELF', 'IF IT SPARKS, YOU FOUND IT'))[i]
commons.COUNT.update({tr_class: 4, tr_aid: 2, tr_alarm: 2, tr_repair: 2}); commons.KINDS['Club room'] = (cl_theatre, cl_trains, cl_chess, cl_art, cl_dance); commons.KINDS['Training room'] = (tr_class, tr_aid, tr_alarm, tr_repair); commons.ROOMY += (cl_theatre, cl_dance, cl_chess, tr_alarm); commons.LOOK['Club room'] = (PAL, None, 'clubs'); commons.LOOK['Training room'] = (TPAL, None, 'clubs')
