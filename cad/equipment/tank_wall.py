"""Wall across the shield tank, S-151: plate, uprights, frame and bellows ring round the tunnel, a steel piece of the tunnel with two pressure doors. Ship axes, metres.
Sizes of plate and uprights: drawings session, struct_wall.py, commit c51d026, final. The frame round the tunnel was 1,000 x 40 + 600 x 60 there, too weak by the check below. Own design: bellows, steel piece, doors, feet.   usage: python tank_wall.py   (NOSTEP=1: checks only)   writes step/tank_wall.step"""
from kit import *
import csv
from generators import overlaps
S6, SS = 'steel S690QL', 'steel 1.4404'; MAT[SS] = (7950., (.80, .82, .84)); MAT['rubber'] = (1200., (.08, .08, .09)); MAT['glass'] = (2500., (.70, .88, .92)); MAT['lamp'] = (900., (1., .98, .90)); FH, FS, E = 627., 170., 2.1e5; BAD = []
HX, F, C, WL, YW, X, ZT, G = 57., 36., 56., 55.4, -355.30, 16.5, 40., 39.; T, H1, TW, BF, TF = .020, 1.0, .014, .35, .035; TW2, BF2, TF2 = .050, .65, .070; RO, A_ = 2.75, 3.20; YS = YW-T; YF = YS-H1; ST = .08
RT, TT = 2.40, .025; Y0, Y1 = -358.95, -353.45; DOOR = dict(bow=(-354.40, -354.15, -1), stern=(-358.40, -358.15, 1)); W, HD, DB = 1.40, 2.10, .016     # tube; bulkheads from y, to y, side on which the leaf hangs; opening
B = dict(n=8, q=.080, w=.120, t=.0015, plies=2, r=2.50, cuff=.05); P0, G1 = .167, 1.10*9.81e-3; BOW = 114.; STEAM = (55.30, 55.90, (-1.5, -.5, .5)); JOIN = (30.5, 50.6)                      # MPa at the tunnel, MPa per m of water, mm to each side
def check(what, value, ok): print('  ', 'ok  ' if ok else 'FAIL', what, value, flush=True); ok or BAD.append(what)
DY_ = (0, 1, 0); C_ = lambda y0, y1, r: cyl((X, y0, ZT), (X, y1, ZT), r); ann = lambda y0, y1, a, b: cut(C_(y0, y1, b), C_(y0-.1, y1+.1, a))
XU = sorted([-56.825, 56.825]+[float(i) for i in range(-56, 57) if not 13 <= i <= 20]+[12.65, 20.35]); XS = [float(i) for i in range(14, 20)]                      # full uprights; those cut by the hole. 13 and 20 step aside for the wide flanges of the frame
def upright(z0, z1, f0=None, f1=None, tw=TW, bf=BF, tf=TF):
    w = box((-tw/2, YF, z0), (tw/2, YS, z1)); w = cut(w, *[box((-1, YW-.30, a), (1, YS+1, b)) for a, b in ((F-1, F+ST), (C-ST, C+1))]); return w, box((-bf/2, YF-tf, f0 or z0), (bf/2, YF, f1 or z1))
def wall():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); at = lambda xs: [move((x, 0, 0)) for x in xs]
    add('Plate 20, bow face smooth', cut(box((-HX, YS, F+ST), (HX, YW, C-ST)), C_(YS-1, YW+1, RO), *[box((x-.4, YS-1, STEAM[0]), (x+.4, YW+1, STEAM[1])) for x in STEAM[2]], cyl((JOIN[0], YS-1, JOIN[1]), (JOIN[0], YW+1, JOIN[1]), .15)), S6, None, (.75, .79, .80)); add('Strip 300 x 80 at floor and roof', box((-HX, YW-.30, F), (HX, YW, F+ST)), S6, [move((0, 0, 0)), move((0, 0, C-F-ST))])
    x, z = JOIN; add('Opening DN200 between the halves, sleeve 219 x 10', tube((x, YS-.10, z), (x, YW+.10, z), .1095, .010), S6); add('Opening DN200, ring 100 x 20 on both faces', cut(cyl((x, YS-.02, z), (x, YS, z), .2095), cyl((x, -400, z), (x, -300, z), .1096)), S6, [move((0, 0, 0)), move((0, T+.02, 0))])
    a, b, xs = STEAM; add('Rim 100 x 20 of the steam openings, 0.8 x 0.6 m', cut(box((-.42, YS-.10, a-.02), (.42, YS, b+.02)), box((-.4, YS-1, a), (.4, YW+1, b))), S6, at(xs))
    w, f = upright(F, C); add('Upright UW1, web 1,000 x 14', w, S6, at(XU)); add('Upright UW1, flange 350 x 35', f, S6, at(XU))
    w, f = upright(F, C, tw=TW2, bf=BF2, tf=TF2); add('Upright UW2 beside the tunnel, web 1,000 x 50', w, S6, at((X-A_, X+A_)), (.80, .55, .48)); add('Upright UW2, flange 650 x 70', f, S6, at((X-A_, X+A_)), (.80, .55, .48))
    for n, z0, z1, f0, f1 in (('under', F, ZT-A_-TW2/2, F, ZT-A_-BF2/2), ('over', ZT+A_+TW2/2, C, ZT+A_+BF2/2, C)): w, f = upright(z0, z1, f0, f1); add(f'Upright {n} the hole, web', w, S6, at(XS)); add(f'Upright {n} the hole, flange', f, S6, at(XS))
    a = A_-TW2/2; b = A_-BF2/2; add('Beam UW2 over and under the hole, web', box((X-a, YF, ZT-A_-TW2/2), (X+a, YS, ZT-A_+TW2/2)), S6, [move((0, 0, 0)), move((0, 0, 2*A_))], (.80, .55, .48)); add('Beam UW2 over and under the hole, flange', box((X-b, YF-TF2, ZT-A_-BF2/2), (X+b, YF, ZT-A_+BF2/2)), S6, [move((0, 0, 0)), move((0, 0, 2*A_))], (.80, .55, .48))
    web = sorted([(x, TW) for x in XU+XS]+[(X-A_, TW2), (X+A_, TW2)]); by = {}
    for (p, tp), (q, tq) in zip(web, web[1:]):
        for z in range(39, 55, 3):
            if abs((p+q)/2-X) < A_ and abs(z-ZT) < A_: continue
            by.setdefault(round(q-p-tp/2-tq/2, 4), []).append(((p+tp/2+q-tq/2)/2, z))
    for g, P in sorted(by.items()): add(f'Holder of the flanges, plate 14, {1e3*g:.0f} wide', cut(box((-g/2, YF, -.007), (g/2, YS, .007)), cyl((0, (YF+YS)/2, -1), (0, (YF+YS)/2, 1), min(.30, g/2-.10))), S6, [move((x, 0, z)) for x, z in P])
    return L, by
def bellows(add):
    q, w, n, r0 = B['q'], B['w'], B['n'], B['r']; t = B['t']*B['plies']; a = q/4; y0 = YS-.030-B['cuff']; r = a-t/2; mid = []      # half circles of radius q/4 at root and crest, straight sides between
    for i in range(n):
        s = y0-i*q; mid += [(s-a+a*math.cos(u), r0+t/2+a-a*math.sin(u)) for u in [pi/2*k/6 for k in range(6, -1, -1)]][0:0]
        mid += [(s-a*math.sin(u), r0+t/2+a-a*math.cos(u)) for u in [pi/2*k/6 for k in range(7)]]+[(s-2*a+a*math.cos(u), r0+t/2+w-a+a*math.sin(u)) for u in [pi*k/12 for k in range(13)]]+[(s-4*a+a*math.sin(u), r0+t/2+a-a*math.cos(u)) for u in [pi/2*k/6 for k in range(6, -1, -1)]]
    y1 = y0-n*q; mid = [(YS-.030, r0+t/2)]+mid+[(y1-B['cuff'], r0+t/2)]; P = [p for i, p in enumerate(mid) if not i or math.dist(p, mid[i-1]) > 1e-6]; nr = []
    for i in range(len(P)):
        a_, b_ = P[max(i-1, 0)], P[min(i+1, len(P)-1)]; d = math.dist(a_, b_); nr.append(((b_[1]-a_[1])/d, -(b_[0]-a_[0])/d))
    o = [(p[0]+t/2*v[0], p[1]+t/2*v[1]) for p, v in zip(P, nr)]; i_ = [(p[0]-t/2*v[0], p[1]-t/2*v[1]) for p, v in zip(P, nr)]
    add('Bellows ring, two walls of 1.5, 8 waves', revolve([(X+r, y, ZT) for y, r in o+i_[::-1]], (X, 0, ZT), DY_), SS); ye = y1-B['cuff']
    add('Bellows ring, plate on the wall', ann(YS-.030, YS, r0, 2.82), SS); add('Bellows ring, plate on the tunnel', ann(ye-.030, ye, RT, r0+.03), SS); return ye-.030
def tunnel(add):
    add('Tunnel piece, tube 25', cut(C_(Y0, Y1, RT), C_(Y0-1, Y1+1, RT-TT)), S6, None, (.90, .90, .85)); ri = RT-TT
    fl = common(box((X-3, -1e3, G-.02), (X+3, 1e3, G)), C_(Y0, Y1, ri)); add('Tunnel piece, floor plate', cut(fl, *[box((X-3, a, G-1), (X+3, b, G+1)) for a, b, _ in DOOR.values()]), S6)
    for k, (a, b, s) in DOOR.items():
        hole = box((X-W/2, a-1, G), (X+W/2, b+1, G+HD)); big = box((X-W/2-DB, a, G-DB), (X+W/2+DB, b, G+HD+DB)); disc = C_(a, b, ri); inner = cut(C_(a+DB, b-DB, ri), big, *[box((x-DB/2, a, ZT-3), (x+DB/2, b, ZT+3)) for x in (X-1.35, X+1.35)], *[box((X-3, a, z-DB/2), (X+3, b, z+DB/2)) for z in (G-.55, G+.35, G+1.05, G+1.75, G+HD+.55)])
        add(f'Bulkhead of the {k} door, two plates 16 with ribs', cut(disc, inner, hole), S6, None, (.72, .74, .76))
        y = a if s < 0 else b; lw, lh, lt = W+.16, HD+.13, .12; hx = X+W/2+.13; z0 = G+.012; wy, wz = lw/2, 1.50; leaf = cut(fuse(boxed((0, 0, 0), (lt, lw, lh), .010, (4, 5), 0), cyl((0, wy, wz), (lt, wy, wz), .17)), cyl((-1, wy, wz), (1, wy, wz), .125), cyl((.03, wy, wz), (.09, wy, wz), .14))                                   # open: along the side of the tunnel, hinge at the bulkhead
        o = (hx, y-lw-.05 if s < 0 else y+.05, z0); add(f'Leaf of the {k} door, open', leaf, S6, [move(o)], (.85, .25, .15)); add(f'Seal of the {k} door, two rings', cut(box((o[0]-.008, o[1]+.02, z0+.02), (o[0], o[1]+lw-.02, z0+lh-.02)), box((o[0]-1, o[1]+.034, z0+.034), (o[0]+1, o[1]+lw-.034, z0+lh-.034))), 'rubber')
        add(f'Window of the {k} door, glass 60, 250 clear', cyl((o[0]+.0305, o[1]+wy, z0+wz), (o[0]+.0895, o[1]+wy, z0+wz), .1395), 'glass', None, (.70, .88, .92))
        add(f'Hinges of the {k} door', compound([cyl((hx+lt/2, y+s*.026, z0+z), (hx+lt/2, y+s*.026, z0+z+.16), .024) for z in (.25, 1.0, 1.8)]), S6)
        bz = [G+.25+.4*i for i in range(5)]; add(f'Bolts of the {k} door, 10 x 60, drawn back', compound([cyl((X+e*(W/2+.20), y+s*.001, z), (X+e*(W/2+.20), y+s*.15, z), .030) for e in (-1,) for z in bz]+[cyl((X+W/2+.27+.05, y+s*.001, z), (X+W/2+.27+.05, y+s*.030, z), .030) for z in bz]), S6)
    add('Lamp of the lock, 1.2 m', box((X-.11, -.6, ZT+2.24), (X+.11, .6, ZT+2.29)), 'lamp', [move((0, y, 0)) for y in (-357.3, -355.4)], (1., .98, .90)); add('Sign PRESSURE LOCK, 1.2 x 0.3', cut(box((X-ri, -356.95, G+1.55), (X-ri+.50, -355.75, G+1.85)), box((X-ri-1, -400, G), (X-ri+.44, -300, G+3))), 'lamp', None, (.08, .16, .34)); add('Holder of the sign', cut(box((X-ri, -356.40, G+1.65), (X-ri+.44, -356.30, G+1.75)), cut(C_(-357, -355, ri+1), C_(-358, -354, ri))), S6)
    wd = 2.0; out = C_(Y0-1, Y1+1, RT)
    add('Foot, stern', cut(boxed((X-wd, Y0, F), (X+wd, -357.60, ZT), .030, (4, 1), 2), out, box((X-3, Y0-1, ZT-1.2), (X+3, Y1, ZT+1))), S6); add('Foot, bow', cut(boxed((X-wd, -355.20, F), (X+wd, -354.70, ZT), .030, (4, 1), 2), out, box((X-3, Y0-1, ZT-1.2), (X+3, Y1, ZT+1))), S6)
# ---- strength
def sect(tw, bf, tf, sp): bp = min(sp, .96)*1e3; a = [(bp*20, 10), (1e3*tw*1e3, 520), (bf*1e3*tf*1e3, 1020+tf*500)]; A = sum(p for p, _ in a); c = sum(p*y for p, y in a)/A; I = bp*20**3/12+tw*1e12/12+bf*1e3*(tf*1e3)**3/12+sum(p*(y-c)**2 for p, y in a); return I, max(c, 1020+tf*1e3-c)
def beam(q, I, n=2000):
    """load q(z) kN/m on an upright from floor to roof: moment kNm, bow mm, push at the floor kN"""
    L = C-F; d = L/n; z = [d*(i+.5) for i in range(n)]; Q = [q(F+v)*d for v in z]; R = sum(p*(L-v) for p, v in zip(Q, z))/L; V, M, m = R, 0., []
    for p in Q: M += V*d-p*d/2; V -= p; m.append(M)
    s = y = 0; Y = []
    for v in m: s += v*d; y += s*d; Y.append(y)
    return max(m), max(abs(v-Y[-1]*(i+1)/n) for i, v in enumerate(Y))*1e12/(E*I)*1e0, R
def strength():
    a = STEAM[1]-STEAM[0]; check('steam openings between the uprights, over the water', f'{(1-TW-.84)/2*1e3:.0f} mm from rim to web, {STEAM[0]-55.21:.2f} m over the highest water 55.21, {len(STEAM[2])*.8*a:.2f} m2', (1-TW-.84)/2 > .05 and STEAM[0] > 55.21 and all(abs(x % 1-.5) < 1e-9 for x in STEAM[2]))
    p = lambda z: max(0, G1*1e3*(WL-z)); I, c = sect(TW, BF, TF, 1.); M, dv, R = beam(lambda z: p(z), I); check('upright UW1, one half empty', f'{M:,.0f} kNm, {M*1e6*c/I:.0f} MPa of {FH:.0f}, bows {dv:.0f} mm, {R:,.0f} kN at the floor', M*1e6*c/I < FH and dv < 120)
    top = ZT+A_; h = C-top; Rt = sum(p(top+h*(i+.5)/500)*h/500*(1-(i+.5)/500) for i in range(500)); hu = ZT-A_-F; Ru = p(F+hu/2)*hu/2; Ip, cp = sect(TW2, BF2, TF2, .96); own = (.65+.70)/2; Mb = (Rt+p(ZT)*A_/2)*(2*A_)**2/8; check('beam over the hole', f'{Mb:,.0f} kNm, {Mb*1e6*cp/Ip:.0f} MPa', Mb*1e6*cp/Ip < FH)
    P1, P2 = (Rt+p(ZT+2)*A_/2)*A_, (Ru+p(ZT-2)*A_/2)*A_; w = .2; q = lambda z: p(z)*own+(P1/w if abs(z-top) < w/2 else 0)+(P2/w if abs(z-(F+hu)) < w/2 else 0); M, d2, R2 = beam(q, Ip); check('upright UW2 beside the hole', f'{M:,.0f} kNm, {M*1e6*cp/Ip:.0f} MPa of {FH:.0f}, bows {d2:.0f} mm, {R2:,.0f} kN at the floor', M*1e6*cp/Ip < .8*FH)
    s = 1e-3*p(F)*1000**2/12/(400/6); check('plate between uprights 1.0 m', f'{s:.0f} MPa', s < FH); return dv, d2
def ring():
    q, w, n, N, t = B['q']*1e3, B['w']*1e3, B['plies'], B['n'], B['t']*1e3; Dm = 2*(B['r']*1e3+w/2); Cp, Cf, Cd = .65, 1.6, 1.75; Eb = 1.95e5; e = 2*BOW/N; p = P0
    s2, s3, s4, s5, s6 = p*Dm*q/(2*(.571*q+2*w)*t*n), p*w/(2*n*t), p/(2*n)*(w/t)**2*Cp, Eb*t*t*e/(2*w**3*Cf), 5*Eb*t*e/(3*w*w*Cd); St = .7*(s3+s4)+s5+s6; cyc = (12820/(max(St, 380)-372))**3.4 if St > 380 else 1e6
    check('bellows, pressure', f'hoop {s2:.0f} of 138 MPa, bending {s3+s4:.0f} of 414', s2 < 138 and s3+s4 < 414); check('bellows, wall bows 114 mm to both sides', f'{St:.0f} MPa, about {min(cyc, 1e6):,.0f} times, wanted 100', cyc > 1000); check('bellows stays apart when pressed', f'pitch {q:.0f} to {q-BOW/N:.0f} mm, two walls take {2*n*t:.0f}', q-BOW/N > 3*n*t+10)
    fi = 1.7*Dm*Eb*t**3*n/(w**3*Cf); sq = .34*pi*fi/(N*N*q); Ix = N*n*t*((2*w-q)**3/48+.4*q*(w-.2*q)**2); ex = 3*Eb*Ix/((Dm/2)**3*N*q); check('bellows does not buckle', f'from inside {sq/p:.1f} times, from outside {ex/p:.1f} times', min(sq, ex)/p > 2)
    push = p*pi*((Dm/2)**2-(RT*1e3)**2)/1e3; k = fi/N*BOW/1e3; print(f'      pushes the tunnel along the ship with {push:.0f} kN by pressure and {k:.0f} kN by its spring'); return push+k
def rest(push):
    r, t = (RT-TT/2)*1e3, TT*1e3; p = G1*(WL-ZT+RT); L = (DOOR['bow'][0]-DOOR['stern'][1])*1e3; pc = .92*E*(t/r)**2.5/(L/r); check('tunnel piece, tube under water', f'{p*r/t:.0f} MPa, buckles at {pc/p:.1f} times', pc/p > 3)
    P = .210; Z = DB*1e3*(250-DB*1e3); s = .206*P*(r)**2/Z*(1.2/.5); check('bulkhead, 210 kPa', f'{s:.0f} MPa with the opening', s < .6*FH); s = P*(W*1e3)**2/8/(10*110); b = P*(W+.16)*(HD+.13)*1e3/10; check('leaf and bolts, 210 kPa from either side', f'leaf {s:.0f} MPa, bolt {b:.0f} kN, {b*1e3/(pi*900):.0f} MPa', s < .6*FH and b*1e3/(pi*900) < 200)
    s = .39*P*(125/60)**2*3; check('window, glass 60, clamped only by its rim', f'{s:.1f} MPa of about 10 for long load', s < 10); check('wheelchair and stretcher', f'opening {W:.2f} m, no step at the floor (12 mm under the leaf), {DOOR["bow"][0]-DOOR["stern"][1]:.2f} m between the doors; stretcher 2.1 m', W >= .9 and DOOR['bow'][0]-DOOR['stern'][1] > 2.6)
    N = P*pi*RT**2*1e3+push; Mo = N*(ZT-F); arm = 3.3; up = pi*RT**2*(Y1-Y0)*G1*1e3; Q = Mo/arm; A = (2*4.0+5*.44)*.03; Av = 5*1.29*.03; check('feet, bow side flooded and stern side empty', f'{N/1e3:.1f} MN along the ship, {Q/1e3:.1f} MN up and down at the feet and {up/1e3:.1f} MN lift by the water: {(Q+up)/A/1e3:.0f} MPa, shear {N/Av/1e3:.0f} MPa', (Q+up)/A/1e3 < 200 and N/Av/1e3 < 150)
def main():
    L, by = wall(); add = lambda *a, **k: L.append(Part(*a, **k)); ye = bellows(add); tunnel(add); m, c = schedule('tank_wall', L); steel = sum(p.m*len(p.at) for p in L if not p.name.startswith(('Bell', 'Tunnel', 'Bulk', 'Leaf', 'Seal', 'Hing', 'Bolt', 'Foot'))); check('wall alone against 960 t of the drawings', f'{steel:,.0f} t', abs(steel/960-1) < .12)
    d1, d2 = strength(); rest(ring()); sh = lambda z: math.sin(pi*(z-F)/(C-F)); check('ring can follow the wall', f'{d2*sh(ZT+RO):.0f} mm at the top of the hole, {d2*sh(ZT-RO):.0f} at its foot; made for {BOW:.0f}', d2*sh(ZT+RO) < BOW)
    WALL = compound([p.all() for p in L if p.name.startswith(('Upright', 'Beam', 'Plate'))])
    for n, y, h in (('TT1', -357., .45), ('TT2', -354., .60)):                                    # chords, posts and the diagonal that passes over the tunnel, as in source/build_shield_tank.py; the wall bows like half a wave
        lo, hi = F+h, C-h; w = h-.05; a_, b_ = (11.83, hi), (23.67, lo); l = math.dist(a_, b_); u = ((b_[0]-a_[0])/l, (b_[1]-a_[1])/l); m = (-u[1]*w, u[0]*w); dia = prism([(p[0]+k*m[0], y-w, p[1]+k*m[1]) for p, k in ((a_, 1), (b_, 1), (b_, -1), (a_, -1))], (0, 2*w, 0)); left = []
        for what, q, xs in (('chords', compound([box((-HX, y-h, F), (HX, y+h, F+2*h)), box((-HX, y-h, C-2*h), (HX, y+h, C))]), None), ('posts', compound([box((x-h, y-h, F+2*h), (x+h, y+h, C-2*h)) for x in (11.83, 23.67)]), None), ('diagonal', dia, 1)):
            g = gap(q, WALL); mm = {'chords': d2*sh(F+2*h), 'posts': d1, 'diagonal': d2}[what]; left.append((1e3*g-mm, what, 1e3*g))
        tn = [(gap(compound([box((-HX, y-h, F), (HX, y+h, F+2*h)), dia]), p.all()), p.name) for p in L if p.name.startswith(('Tunnel', 'Foot', 'Bulk', 'Bellows'))]; q = min(left); g = min(tn); check(f'free to truss {n}', f'nearest {q[1]} {q[2]:.0f} mm, {q[0]:.0f} when the wall bows; {g[1]} {1e3*g[0]:.0f} mm', q[0] > 30 and g[0] > .02)
    mv = min(gap(p.all(), q.all()) for p in L if p.name.startswith(('Upright', 'Beam', 'Plate', 'Bellows ring, plate on the wall')) for q in L if q.name.startswith(('Tunnel', 'Foot', 'Bellows ring, plate on the tunnel'))); check('wall can move past the tunnel', f'{1e3*mv:.0f} mm', mv > .05)
    o = overlaps([p for p in L if not p.name.startswith(('Upright UW1', 'Holder'))]); [print('     ', *q[:2], f'{q[2]*1e6:,.0f} cm3') for q in o]; near_ = [Part(p.name, p.shape, p.mat, [t for t in p.at if 11 < t.TranslationPart().X()/K < 22]) for p in L if p.name.startswith(('Upright', 'Holder', 'Beam', 'Strip', 'Plate'))]; near_ = [p for p in near_ if p.at]; o2 = overlaps(near_); [print('     ', *q[:2], f'{q[2]*1e6:,.0f} cm3') for q in o2]; check('no two parts in the same place', len(o)+len(o2), not o and not o2)
    if not os.environ.get('NOSTEP'): write('tank_wall', L)
    print('failed:', BAD or 'none')
if __name__ == '__main__': main()
