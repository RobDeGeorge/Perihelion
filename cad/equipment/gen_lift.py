"""Lifting frame for the cells that the crane of the hall does not reach (SSTG-A1, B1, B2), one frame for all, bolted together where it is needed. Asked by the drawings session. Runs along the cell: inner rail on brackets on the wall towards the reactor, outer rail on the floor.
Same axes as the set (gas_loop.py). Own first design, first order figures. Run it alone for the checks, the STEP file and the tables."""
from kit import *
import json, gen_cell as CE, gas_loop as GL, generators as G
SWL = 30.; YI, YO = CE.A[1]-CE.T-.27, 9.15; ZI, ZU, HG, HK = 3.90, 8.60, .50, 8.40           # t; rails; top of the inner rail, underside and height of the girders, highest hook
WB, GX, LEG = 3.10, .75, .25                                                              # distance of the wheels, of a girder from the middle, legs 250 x 250 x 12.5
def ibeam(l, h, b, tw, tf):                                                               # along y from 0
    return cut(box((-b/2, 0, 0), (b/2, l, h)), box((tw/2, -1, tf), (b, l+1, h-tf)), box((-b, -1, tf), (-tw/2, l+1, h-tf)))
def tubez(h, a=LEG, t=.0125): return cut(box((-a/2, -a/2, 0), (a/2, a/2, h)), box((-a/2+t, -a/2+t, -1), (a/2-t, a/2-t, h+1)))
def build(xc, yl):
    """xc: middle of the frame along the cell, yl: place of the hook"""
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); y0, y1 = YI-.15, YO+.15
    add('Frame, girder HEB 500', ibeam(y1-y0, HG, .30, .0145, .028), 'steel S355', [move((xc+s*GX, y0, ZU)) for s in (-1, 1)])
    for y, z, n in ((YI, ZI, 'inner'), (YO, .28, 'outer')):
        add(f'Frame, {n} leg', tubez(ZU-.25-z-.55), 'steel S355', [move((xc+s*(WB/2), y, z+.55)) for s in (-1, 1)])
        add(f'Frame, {n} head beam 250 x 250 x 12.5', cut(box((xc-WB/2-.125, y-.125, ZU-.25), (xc+WB/2+.125, y+.125, ZU)), box((xc-9, y-.1125, ZU-.2375), (xc+9, y+.1125, ZU-.0125))), 'steel S355'); add(f'Frame, {n} end carriage', cut(box((xc-WB/2-.125, y-.125, z+.30), (xc+WB/2+.125, y+.125, z+.55)), box((xc-9, y-.1125, z+.3125), (xc+9, y+.1125, z+.5375))), 'steel S355')
        add(f'Frame, {n} wheel 320', cyl((0, -.05, 0), (0, .05, 0), .15), 'steel, forged', [move((xc+s*(WB/2-.35), y, z+.15)) for s in (-1, 1)])
    add('Hoist 30 t on a trolley, take from a maker', fuse(box((xc-.95, yl-.80, ZU+HG+.12), (xc+.95, yl+.80, ZU+HG+.80)), *[cyl((xc+a*GX-.06, yl+b*.6, ZU+HG+.12), (xc+a*GX+.06, yl+b*.6, ZU+HG+.12), .12) for a in (-1, 1) for b in (-1, 1)]), 'hoist'); add('Hook with four ropes', fuse(box((xc-.20, yl-.12, HK-.25), (xc+.20, yl+.12, HK+.15)), *[cyl((xc+a*.12, yl+b*.08, HK), (xc+a*.12, yl+b*.08, ZU+HG+.12), .013) for a in (-1, 1) for b in (-1, 1)]), 'steel, forged')
    return L
MAT.update({'hoist': (1200., (.93, .70, .12)), 'steel, forged': (7850., (.50, .52, .54))})
def rails():
    L = []; add = lambda *a, **k: L.append(Part(*a, **k)); X0, X1, Y = CE.A[0]-CE.T, CE.B[0]+CE.T, CE.A[1]-CE.T
    b = cut(box((X0, YI-.10, ZI-.24), (X1, YI+.10, ZI-.04)), box((-99, YI-1, ZI-.225), (99, YI-.0045, ZI-.055)), box((-99, YI+.0045, ZI-.225), (99, YI+1, ZI-.055))); add('Inner rail, HEB 200 with bar 50 x 40', fuse(b, box((X0, YI-.025, ZI-.04), (X1, YI+.025, ZI))), 'steel S355')
    c = prism([(0, YI-.12, ZI-.24), (0, Y, ZI-.24), (0, Y, ZI-.62), (0, YI-.12, ZI-.34)], (.02, 0, 0)); xs = [x for x, y in CE.posts() if abs(y-Y) < 1e-6]; add('Bracket of the inner rail, on every post', c, 'steel S355', [move((x+.065, 0, 0)) for x in xs])
    add('Outer rail on the floor, HEB 200 with bar and plate 600 x 40', fuse(box((X0+.3, YO-.30, 0), (X1-1.5, YO+.30, .04)), cut(box((X0+.3, YO-.10, .04), (X1-1.5, YO+.10, .24)), box((-99, YO-1, .055), (99, YO-.0045, .225)), box((-99, YO+.0045, .055), (99, YO+1, .225))), box((X0+.3, YO-.025, .24), (X1-1.5, YO+.025, .28))), 'steel S355'); return L
def lifts():
    """what has to come out: name, t, middle x, y, z of its box, sizes"""
    n = G.build(True)[1]; L = G.build(); P = lambda f: [p for i, p in enumerate(L) if f(i, p)]; o = []
    for nm, ps in (('generator with exciter, without its cooler', P(lambda i, p: p.name.startswith(('Generator', 'Exciter')))), ('vessel with recuperator and cooler', P(lambda i, p: p.name.startswith(('Vessel', 'Recuperator', 'Cooler, core', 'Cooler, seal', 'Hot chamber', 'Inlet cone')) and p.c[0] < 3))):
        m, c = total(ps); e = G.extent(ps); o.append((nm, m, c, e))
    m = sum(p.m for p in CE.build() if p.name.startswith('Hood') and 'end plate' not in p.name); o.append(('section of the hood', m, None, None)); return o
def near(T, box_, h=.12):
    """names nothing, only tells whether a triangle of the hall comes into a box; points on the triangles at most h apart"""
    import numpy as np; lo, hi = T.min(1), T.max(1); k = np.all((lo < box_[3:]) & (hi > box_[:3]), 1); n = 0
    for t in T[k]:
        m = int(min(400, max(1, math.ceil(max(np.linalg.norm(t[i]-t[i-1]) for i in range(3))/h)))); i, j = np.meshgrid(range(m+1), range(m+1)); q = i+j <= m; w = np.stack([i[q], j[q], m-i[q]-j[q]], 1)/m; p = w@t; n += bool(np.all((p > box_[:3]) & (p < box_[3:]), 1).any())
    return n
if __name__ == '__main__':
    import numpy as np; ch = G.check; LI = lifts(); ZW = CE.H+.10; g = 9.81
    for nm, m, c, e in LI: print(f'   {nm}: {m:.1f} t', '' if not e else 'x %.2f..%.2f y %.2f..%.2f, %.2f m high, middle of gravity %.2f %.2f' % (e[0], e[3], e[1], e[4], e[5]-e[2], c[0], c[1]))
    big = max(m for _, m, _, _ in LI); ch('heaviest part within the hoist', f'{big:.1f} of {SWL:.0f} t', big+.6 <= SWL)
    ha = max([ZW+e[5]-e[2] for _, _, _, e in LI if e]+[CE.H+CE.HB+.2+CE.HOOD+.292]); ch('hook over the part when it passes the wall', f'{HK-ha:.2f} m for the slings', HK-ha > .6)
    span = YO-YI; W = 4.287e-3; I = 1.072e-3; P = SWL*1.15*g/2; q = .187*g; M = P*span/4+q*span**2/8; ch('girders HEB 500, two', f'{M/W/1e3:.0f} MPa, {P*1e3*span**3/48/2.1e11/I*1e3:.0f} mm down in the middle, 1/{span/(P*1e3*span**3/48/2.1e11/I):.0f}', M/W/1e3 < 235/1.1)
    xg, xv = LI[0][2][0], LI[1][2][0]; L = build(xg, 0.); RL = rails(); own, _ = schedule('generator_lift', L+RL); fr = total(L)[0]; hv = 2.
    Ri = (SWL*1.15+hv)*g*(YO-0)/span+fr/2*g*.6; yo = CE.B[1]+CE.T+1.50+.25; Ro = (SWL*1.15+hv)*g*(yo-YI)/span+fr/2*g*.6
    A = .25**2-.225**2; WL = (.25**4-.225**4)/6/.25; H = .10*(SWL+hv+fr)*g/4; ch('legs 250 x 250 x 12.5', f'{Ro/2/A/1e3+H*(ZU-.28)/2/WL/1e3:.0f} MPa with a tenth of the weight sideways', Ro/2/A/1e3+H*(ZU-.28)/2/WL/1e3 < 180)
    b, h = CE.POST, CE.POST-2*CE.PW; WP = (b**4-h**4)/6/b; e_ = CE.A[1]-CE.T+.075-YI; sp = CE.strength(1.)['spacing']; MP = Ri/2*min(1, sp/1.)*e_; ch('post of the cell under a wheel of the inner rail', f'{Ri/2:.0f} kN on the wheel, {(MP/WP+Ri/2/(b*b-h*h))/1e3:.0f} MPa in one post alone', (MP/WP+Ri/2/(b*b-h*h))/1e3 < 235/1.1)
    print(f'   outer rail: {Ro/2:.0f} kN on each of two wheels {WB-.7:.1f} m apart; under the plate of 0.6 m and 4.4 m of rail {Ro/.6/4.4:.0f} kPa')
    ob = [(p.name, z.name, round(vol(common(p.all(), z.all()))*1e6)) for p in L+RL for z in CE.build() if gap(p.all(), z.all()) < 1e-6]; ob = [z for z in ob if z[2] > 1]+list(G.overlaps(L+RL)); [print('     ', *z) for z in ob]; ch('frame, rails and cell, no two parts in the same place', len(ob), not ob)
    HM = G.hall_model(); PL = []
    for tag in ('SSTG-A1', 'SSTG-B1', 'SSTG-B2'):
        t, u, n, p0 = G.place(G.SITES[tag]); PL.append((tag, t)); d = HM-np.array(p0); W3 = np.stack([d[..., 0]*u[0]+d[..., 1]*u[1], d[..., 0]*n[0]+d[..., 1]*n[1], d[..., 2]], -1); hit = []
        for nm, x in (('generator', xg), ('vessel', xv), ('hood, second section', CE.BX_[1]+.8), ('hood, last but one section', CE.BX_[7]+.8)):
            bx = [(x-.95, YI-.15, ZU, x+.95, YO+.15, 10.0), (x-1.72, YO-.17, .30, x+1.72, YO+.17, ZU), (x-1.72, YI-.17, ZI, x+1.72, YI+.17, ZU)]; e = [z[3] for z in LI if z[0].startswith(nm)]
            if e: e = e[0]; w = e[4]-e[1]; yc = CE.B[1]+CE.T+.25; bx.append((e[0], 0, ZW, e[3], yc+w, ZW+e[5]-e[2])); bx.append((e[0], yc, .10, e[3], yc+w, ZW+e[5]-e[2]))
            else: c_ = min(max(x, .8), 6.0); bx += [(min(x, c_)-.8, 3.55, 4.2, max(x, c_)+.8, 9.0, 6.4), (c_-3.1, 3.55, .10, c_+3.1, 5.15, 6.4)]      # the first and the last one are slid into the place of their neighbour before; out, along, turned by 90 degrees, down
            for i, z in enumerate(bx): k = near(W3, np.array(z)); k and hit.append(f'{nm}: box {i+1} ({k} surfaces)')
        rb = near(W3, np.array((CE.A[0]+.15, YO-.30, .07, CE.B[0]-1.35, YO+.30, .28))); rb and hit.append(f'outer rail ({rb})'); ch(f'{tag}: frame with each part over the cell, on its way and on the floor, against the hall', '; '.join(hit) or 'free', not hit)
    if not os.environ.get('NOSTEP') and not G.BAD: print(write('generator_lift', build(xg, 0.)+rails(), PL))
    print('failed:', G.BAD or 'none'); sys.exit(bool(G.BAD))
