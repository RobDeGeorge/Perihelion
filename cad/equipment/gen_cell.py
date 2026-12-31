"""Closed cell round one turbine generator in the reactor hall: steel walls with posts, roof of panels that can be lifted, two doors with sills, sleeves for the hot ducts, openings for sodium, relief panels. Asked by the drawings session: sodium may not stand in the open hall, argon has to stay in.
Same axes as the set (gas_loop.py). Own first design, first order figures. generators.py uses it."""
from kit import *
import gas_loop as GL
MAT.update({'cell panel': (500., (.80, .82, .84)), 'steel S355': (7850., (.16, .30, .33))})  # two steel sheets with mineral wool, 75 kg/m2 at 0.15 m
A, B, T, H, SILL = (-3.75, -2.70), (10.55, 3.15), .15, 3.80, .10                            # inside corners, wall, inside height, sill
DOORS, DW, DH = ((-2.55, 'door 1'), (9.60, 'door 2')), 1.10, 2.10                            # in the wall away from the reactor
POST, PITCH, PBLOW = .15, 1.60, 10.                                                        # posts and beams 150 x 150 x 8, spacing, kPa that the walls stand
def posts():
    X0, Y0, X1, Y1 = A[0]-T, A[1]-T, B[0]+T, B[1]+T; n = round((X1-X0-POST)/PITCH); d = (X1-X0-POST)/n; m = round((Y1-Y0-POST)/PITCH); e = (Y1-Y0-POST)/m; no = [(x-DW/2-.02, x+DW/2+.02) for x, _ in DOORS]; hot = [(GL.XT-.40, GL.XT+.40), (GL.XR-.37, GL.XR+.37)]
    f = lambda x, L: not any(x < b and x+POST > a for a, b in L); return [(X0+i*d, Y0) for i in range(n+1) if f(X0+i*d, hot)]+[(X0+i*d, Y1-POST) for i in range(n+1) if f(X0+i*d, no)]+[(x, Y0+j*e) for x in (X0, X1-POST) for j in range(1, m)]
def build():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); X0, Y0, X1, Y1 = A[0]-T, A[1]-T, B[0]+T, B[1]+T; P = posts(); w = cut(box((X0, Y0, 0), (X1, Y1, H)), box((*A, -1), (*B, H+1)))
    w = cut(w, *[box((x-DW/2, B[1]-.1, SILL), (x+DW/2, Y1+.1, SILL+DH)) for x, _ in DOORS], *[box((x-r, Y0-.1, GL.ZT-r), (x+r, A[1]+.1, GL.ZT+r)) for x, r in ((GL.XT, .40), (GL.XR, .37))], *[box((x-.24, B[1]-.1, GL.NAE[1]-.24), (x+.24, Y1+.1, GL.NAE[1]+.24)) for x, _ in GL.NAF.values()], *[box((x, y, -1), (x+POST, y+POST, H+1)) for x, y in P]); add('Cell, walls', w, 'cell panel')
    s = cut(box((0, 0, 0), (POST, POST, H)), box((.008, .008, -1), (POST-.008, POST-.008, H+1))); add('Cell, post 150 x 150 x 8', s, 'steel S355', [move((x, y, 0)) for x, y in P])
    for x, n in DOORS: add(f'Cell, {n}', box((x-DW/2+.005, Y1, SILL-.03), (x+DW/2+.03, Y1+.08, SILL+DH+.03)), 'cell panel')
    for x, r, ro, n in ((GL.XT, .40, .331, 'turbine'), (GL.XR, .37, .301, 'heat source')): add(f'Cell, sleeve with bellows, {n}', cut(box((x-r+.001, Y0, GL.ZT-r+.001), (x+r-.001, Y0+.03, GL.ZT+r-.001)), cyl((x, Y0-1, GL.ZT), (x, Y0+1, GL.ZT), ro)), 'steel S355')
    for k, x, ro in (('turbine', GL.XT, .33), ('source', GL.XR, .30)): e = GL.HOT[k][-1]; add(f'Second wall of the hot duct, {k}', GL.pipe([(x, Y0-.001, GL.ZT), *GL.HOT[k][:-1], (e[0], e[1]+.10, GL.ZT)], ro+.03, ro+.04, GL.RJ), 'steel S355')      # a leak runs back into the cell
    n = 9; d = (X1-X0)/n; b = cut(box((-.10, Y0, H), (.10, Y1, H+.20)), box((-.0045, -9, H+.015), (-.11, 9, H+.185)), box((.0045, -9, H+.015), (.11, 9, H+.185))); add('Cell, roof beam HEB 200', b, 'steel S355', [move((X0+.10+i*(X1-X0-.20)/n, 0, 0)) for i in range(n+1)])
    q = (X1-X0-.0)/n; add('Cell, roof panel, to lift off', box((.005, Y0, H+.20), (q-.005, Y1, H+.30)), 'cell panel', [move((X0+i*q, 0, 0)) for i in range(n) if i not in RELIEF]); add('Cell, relief panel, held by springs and chains', box((.005, Y0, H+.20), (q-.005, Y1, H+.30)), 'cell panel', [move((X0+i*q, 0, 0)) for i in RELIEF]); return L
RELIEF = (4, 5, 6)
def figures():
    """relief opening for a hot duct that breaks, post, argon"""
    X0, Y0, X1, Y1 = A[0]-T, A[1]-T, B[0]+T, B[1]+T; n = 9; area = len(RELIEF)*((X1-X0)/n-.20)*(B[1]-A[1]); R = 8.314/.040; S = math.pi*GL.BORE['from_source']**2; md = .727*GL.STATE['from_source'][0]*1e6*S/math.sqrt(R*GL.T3); need = md/(.62*math.sqrt(2*PBLOW*1e3*101325/R/GL.T3))      # choked flow out of one end, gas as hot as at the start
    c = 1e6/R; mass = c*(2.0/1100*2.1*.56*1.2+2.06/950*3.02*.3+4/900*3.02*.3+2.04/700*6.5+2/480*4.5+4/660*.6+3.9/1500*1.3+3.95/1157*1.6); b, h = POST*1e3, POST*1e3-16; W = (b**4-h**4)/6/b; M = PBLOW*PITCH*H*H/8; return dict(area=area, need=need, mdot=md, mass=mass, post=M*1e6/W, vol=(B[0]-A[0])*(B[1]-A[1])*H)
def walk(h=.10):
    """longest walk from any place in the cell to the nearer door, over a net of 0.1 m with 8 directions, at least 0.25 m from the machine"""
    import heapq; ob = [(-2.96, 1.90, -1.34, 1.34), (.98, 4.0, 1.3, 2.02), (1.8, 4.75, -.8, .8), (2.4, 9.78, -1.1, 1.1), (-2.55, 4.72, -1.90, -1.34), (GL.XT-.33, GL.XT+.33, -3, -.5), (GL.XR-.30, GL.XR+.30, -3, -1.)]
    ok = lambda x, y: A[0]+.25 <= x <= B[0]-.25 and A[1]+.25 <= y <= B[1]-.2 and not any(a-.25 < x < b+.25 and c-.25 < y < d+.25 for a, b, c, d in ob); D = {}; Q = []
    for x, _ in DOORS: k = (round(x/h), round((B[1]-.25)/h)); Q.append((.25, k)); D[k] = .25
    heapq.heapify(Q)
    while Q:
        d, (i, j) = heapq.heappop(Q)
        if d > D[i, j]: continue
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                k = (i+a, j+b); e = d+h*math.hypot(a, b)
                if (a or b) and ok(k[0]*h, k[1]*h) and e < D.get(k, 1e9)-1e-9: D[k] = e; heapq.heappush(Q, (e, k))
    al = [(i, j) for i in range(-40, 110) for j in range(-30, 35) if ok(i*h, j*h)]; no = [(round(i*h, 1), round(j*h, 1)) for i, j in al if (i, j) not in D]; return max(D.values()), no
if __name__ == '__main__': print(figures(), walk()[0], len(walk()[1]), walk()[1][:3]); L = build(); schedule('generator_cell', L)
