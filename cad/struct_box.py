"""Step 33, sheet S-158: decks 23 to 25 under garden, cargo hold and fabrication hall work as one deep box between the halls above and the halls below.   run: python struct_box.py"""
import math, numpy as np, struct_big as B, struct_calc as Q, struct_roof as RF
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from struct_big import head, say, check, CHECKS, LINES
from struct_calc import E, FH, PD
N0 = len(CHECKS); H = B._H; g, h, f = H.GARDEN, H.HOLD, H.FAB; ZB = -8.; SPW = 8.
wells = [(s*h['wx0'], s*h['wx1'], y0, y1) for s in (1, -1) for y0, y1 in ((h['wy'][0], h['wy'][1]), (h['wy'][2], h['wy'][3]))]; pits = [(s*f['px0'], s*f['px1'], *f['py']) for s in (1, -1)]
L_ = H.VEH['lift']; LIFT = (L_[0], L_[1], L_[2], L_[3])
def grid(name, hx, y0, y1, zt, low, zl, t, tl, hole=None, dx=2., dep=None):
    """plate of beams both ways, hinged at the four edges; low: places where the upper plate lies at zl; t, tl: plates in mm outside and inside of them"""
    nx, ny = round(2*hx/dx)+1, round((y1-y0)/dx)+1; X, Y = np.linspace(-hx, hx, nx), np.linspace(y0, y1, ny); ax, ay = X[1]-X[0], Y[1]-Y[0]; I = lambda i, j: i*ny+j; n = nx*ny
    inn = lambda x, y, r: min(r[0], r[1]) < x < max(r[0], r[1]) and r[2] < y < r[3]
    def sec(x, y):
        if hole and inn(x, y, hole): return 1e-3, 8.
        if dep: return t, dep(x, y)
        q = any(inn(x, y, r) for r in low); return (tl if q else t), (zl if q else zt)-ZB
    r, c, v = [], [], []; K = []; El = []
    def beam(a, b, L, w, x, y, k):
        T, d = sec(x, y); EI = E*1e0*T/1e3*d*d/2*w; e = EI/L**3; m = e*np.array([[12, 6*L, -12, 6*L], [6*L, 4*L*L, -6*L, 2*L*L], [-12, -6*L, 12, -6*L], [6*L, 2*L*L, -6*L, 4*L*L]]); ix = [3*a, 3*a+k, 3*b, 3*b+k]
        for p in range(4):
            for q in range(4): r.append(ix[p]); c.append(ix[q]); v.append(m[p, q])
        El.append((m, ix, w, T, d, x, y, k))
    for i in range(nx):
        for j in range(ny):
            if i < nx-1: beam(I(i, j), I(i+1, j), ax, ay*(.5 if j in (0, ny-1) else 1), X[i]+ax/2, Y[j], 1)
            if j < ny-1: beam(I(i, j), I(i, j+1), ay, ax*(.5 if i in (0, nx-1) else 1), X[i], Y[j]+ay/2, 2)
    for a in range(n): r += [3*a+1, 3*a+2]; c += [3*a+1, 3*a+2]; v += [1e-2, 1e-2]
    Km = coo_matrix((v, (r, c)), (3*n, 3*n)).tocsr(); F = np.zeros(3*n)
    for i in range(nx):
        for j in range(ny): F[3*I(i, j)] = 0 if hole and inn(X[i], Y[j], hole) else PD*ax*ay*(.5 if i in (0, nx-1) else 1)*(.5 if j in (0, ny-1) else 1)
    free = np.array([3*I(i, j)+k for i in range(nx) for j in range(ny) for k in range(3) if k or (0 < i < nx-1 and 0 < j < ny-1)]); u = np.zeros(3*n); u[free] = spsolve(Km[free][:, free].tocsc(), F[free])
    P = []
    for m, ix, w, T, d, x, y, k in El:
        q = m@u[ix]
        if T > 1: P.append((max(abs(q[1]), abs(q[3]))/w/d/T*1e3, abs(q[0])/w/d, T, d, x, y, k))        # MPa in the plate, MN per m of width and m of depth
    sm = {T: max(p for p in P if p[2] == T) for T in {p[2] for p in P}}; V = max(P, key=lambda p: p[1]); return dict(n=name, hx=hx, y0=y0, y1=y1, zt=zt, zl=zl, low=low, hole=hole, t=t, tl=tl, s=sm, V=V, w=float(np.abs(u[::3]).max())*1e3, grid=P)
VH, CO = H.VEH, H.COLD
def panel(name, x0, x1, *a, **k):
    m = (x0+x1)/2; k['low'] = [(p-m, q-m, y0, y1) for p, q, y0, y1 in k.get('low', [])]; r = grid(name, (x1-x0)/2, *a, k['low'], k['zl'], k['t'], k['tl']); r['m'] = m; return r
BX = [panel('Over the vehicle hold', VH['x0'], VH['x1'], VH['y0'], VH['y1'], 0., zl=0., t=20., tl=20.), panel('Over the cold store', -CO['x'], CO['x'], CO['y0'], CO['y1'], 4., low=wells, zl=h['well'], t=30., tl=40.)]
def pf(L):
    """beam PF in the upper and lower plate between web walls L apart; the plate force is already in the plate"""
    for h_, bf, tf in ((400., 220., 22.), (400., 300., 30.), (450., 300., 35.), (450., 350., 40.)):
        tw, tp, bp = 12., 12., 800.; a = [(bp*tp, tp/2), (h_*tw, tp+h_/2), (bf*tf, tp+h_+tf/2)]; A = sum(q for q, _ in a); c = sum(q*y for q, y in a)/A; I = bp*tp**3/12+tw*h_**3/12+bf*tf**3/12+sum(q*(y-c)**2 for q, y in a); s = PD*.8*L*L/10*1e9/(I/max(c, tp+h_+tf-c))
        if s <= .8*FH/1.1: break
    return dict(L=L, h=h_, bf=bf, tf=tf, s=s, W=(h_*tw+bf*tf)*7.85e-3)
PFS = [('PF1', pf(6.)), ('PF2', pf(9.)), ('PF3', pf(12.))]
for m, q in PFS: check(f'Beam {m}, rooms up to {q["L"]:.0f} m wide', f'{q["h"]:.0f} x 12 + {q["bf"]:.0f} x {q["tf"]:.0f}, every 0.8 m', q['s'], FH/1.1, 'MPa')
WS = 11.7; KEEP = .6; WEB = [('WB1', 20., .2), ('WB2', 35., .6)]
for q in BX:
    for T, p in sorted(q['s'].items()):
        main = p[6]; cap = min(FH, 4*math.pi**2*E/12/.91*(T/400.)**2/1.1); check(f'{q["n"]}, plates {T:.0f}', f'{p[3]:.0f} m deep, at x {p[4]+q["m"]:.0f}, y {p[5]:.0f}', p[0], cap, 'MPa')
        # beams lie across the greater stress; their flange adds to the smaller one
        o = max((r for r in q['grid'] if r[2] == T and r[6] != main and abs(r[4]-p[4]) < 9 and abs(r[5]-p[5]) < 9), key=lambda r: r[0]); check(f'{q["n"]}, beam PF3 with it', f'box {o[0]:.0f} along the beam, bending of the beam', o[0]+PFS[2][1]['s'], FH, 'MPa')
    z = sorted((p[1] for p in q['grid']), reverse=True); deep = [p for p in q['grid'] if p[3] > 4.5 or len(q['low']) == 0]
    if not q['low']: check(f'{q["n"]}, web walls WB2, 35', f'shear, up to {WS:.1f} m apart, {KEEP:.0%} left beside doors', z[0]*WS/35*1e3/KEEP, FH/math.sqrt(3), 'MPa')
    else:
        near = lambda p: abs(p[4]) < 5 or any(min(abs(p[4]-w[0]), abs(p[4]-w[1])) < 8 and min(abs(p[5]-w[2]), abs(p[5]-w[3])) < 8 for w in q['low']); a = [p for p in q['grid'] if near(p)]; b = max(p[1]*(8*KEEP/WS if p[3] < 5 else 1) for p in q['grid'] if not near(p)); c = np.mean(sorted((p[1] for p in a), reverse=True)[:8]); check(f'{q["n"]}, web walls WB2, 35', f'shear, up to {WS:.1f} m apart, {KEEP:.0%} left beside doors', b*WS/35*1e3/KEEP, FH/math.sqrt(3), 'MPa'); check(f'{q["n"]}, web walls WB3, 50', 'street and corners of the wells, 8 m apart', c*8/50*1e3, FH/math.sqrt(3), 'MPa')
    e = [p[1]*p[3] for p in q['grid'] if (p[6] == 1 and abs(abs(p[4])-q['hx']) < 1.6) or (p[6] == 2 and min(abs(p[5]-q['y0']), abs(p[5]-q['y1'])) < 1.6)]; q['R'] = max(e); check(f'{q["n"]}, wall PB2 under its edges', f'plate 20, S690QL, {q["R"]:.1f} MN/m up or down', q['R']/20*1e3, min(FH, 4*math.pi**2*E/12/.91*(20/400.)**2/1.1), 'MPa')
    q['A'] = 2*q['hx']*(q['y1']-q['y0']); lo = sum((w[1]-w[0] if w[1] > w[0] else w[0]-w[1])*(w[3]-w[2]) for w in q['low']); dm = (q['zt']-ZB); k = 2 if q['m'] else 1
    q['W'] = k*7.85e-3*((q['A']-lo)*(2*q['t']+2*.028*dm*1e3/9.6)+lo*(2*q['tl']+2*.035*(q['zl']-ZB)*1e3/9.6))*1.12+k*q['A']*2*PFS[1][1]['W']/1e3/.8*1.05; q['k'] = k
WT = sum(q['W'] for q in BX); v, c = BX
_g = [p for p in v['grid'] if p[6] == 1 and 198 < p[5] < 244]; check('Over the vehicle hold, web walls WB4, 60, y 200 to 242', 'rows of walls across the ship up to 19 m apart', max(p[1] for p in _g)*18.5/60*1e3/KEEP, FH/math.sqrt(3), 'MPa'); _u = [p for p in c['grid'] if p[6] == 1 and p[3] < 5 and abs(p[4]) > 6]; check('Under the wells, web walls WB3, 50', 'deck 25, across the ship, 8 m apart', max(p[1] for p in _u)*8/50*1e3/KEEP, FH/math.sqrt(3), 'MPa')
head('33  Decks 23 to 25 as one box between the halls (S-158)')
say('Every number here is for the accident: one hall without air, the others full, with a factor of 1.5 on the pressure. In daily service the box carries only its own weight. The Captain accepted 93 % for this case on 31 December.')
say('Garden, cargo hold and fabrication hall lie over decks 23 to 25, and under these decks lie the vehicle hold and the cold store. If one of these halls loses its air, the decks between are pushed up or down with 152 kPa over an area of up to 84 by 60 m. The beams of a floor hand this to the walls of the deck below, but these walls end at the roof of the next hall. So far nothing took it from there.')
say(f'So the decks work together. The floor over them and the roof of the lower hall at -8 are the two plates of a box, 8 to 12 m deep. The walls between rooms, up to {WS:.1f} m apart, are its webs. The box reaches from wall to wall of the lower hall: {2*v["hx"]:.0f} by {v["y1"]-v["y0"]:.0f} m over each half of the vehicle hold, {2*c["hx"]:.0f} by {c["y1"]-c["y0"]:.0f} m over the cold store. Everywhere else the decks go on down to the hull.')
say(f'Calculated as beams both ways every 2 m, edges as hinges, twist not counted, columns CC1 not counted. In the container wells of the hold the upper plate lies 8 m lower and the box is only 4 m deep; the street between the wells carries for them. It gives way by {v["w"]:.0f} mm over the vehicle hold and {c["w"]:.0f} mm over the cold store with the factor, about {v["w"]/1.35:.0f} and {c["w"]/1.35:.0f} without. That is 1 in 190 at worst: walls hold, but doors on these decks can jam while a hall is empty. They need 15 mm of play or must open by force.')
say('Beams PF, every 0.8 m under the upper plate and on top of the lower one, lead the air to the webs. They lie across the greater stress: fore and aft over the vehicle hold, port to starboard over the cold store. PF1 up to 6 m, PF2 up to 9 m, PF3 up to 12 m of room width.')
say('Doors in web walls: together at most 40 % of a wall, none within 8 m of a corner of a well. In the street between the wells, x -4 to 4, both walls are WB3, 50 mm; from y 266 to 281 the corridor walls at x -1.5 and 1.5 take their place, and the wall across at y 280.55, without a door between x 1.5 and 4, leads the load over. On deck 23 a corridor crosses them from y 266 to 268.7: an opening with a frame of the web steel, while on decks 24 and 25 below it the webs stay whole. Their doors and gates get a frame of the same steel section all round. Under the wells, where nobody lives, webs stand every 8 m. Set A shows which walls are webs. The chords of the trusses HT1 become part of the lower plate.')
say(f'The edges push up or down with {v["R"]:.1f} and {c["R"]:.1f} MN on every metre. Below them stand the walls PB2, 20 mm: at x 7 and 70, y 176 and 262, and round the cold store. They run on down to the hull, S-160. Together about {round(WT, -2):,.0f} t.')
MYB = CHECKS[N0:]; bad = [q for q in MYB if q[2] > q[3]]
if __name__ == '__main__':
    print('\n'.join(LINES[next(i for i, q in enumerate(LINES) if q.startswith('#33')):]))
    for a, b, d, c, u in MYB: print(f'{a:46s} {b:62s} {d:7.0f} {c:7.0f} {d/c*100:4.0f}%', '<<<' if d > c else '')
