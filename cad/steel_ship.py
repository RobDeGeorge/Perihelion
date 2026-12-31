"""S-147 pylons and S-148 the ship as one beam. The numbers come from struct_ship.py; steel.py draws the sheets."""
import struct_ship as W, steel_big as SB, halls as H
from sheet import *
from shapely.geometry import box, Point
BLUE, RED, SOFT, BR = SB.BLUE, SB.RED, SB.SOFT, SB.BR; STL = '#a9c6dd'; PL = '#d5e4ef'; GN = '#2b7a45'; T = lambda x, y: (y, -x)
def edge(n):
    a, b = W.PYL[n]; return [(W.XR, a), (W.XT, a+8-14), (W.XT, b-6-14), (W.XR, b)]
def force(ax, p, d, m, c=RED, s=2.2, off=(0, 0)):
    ax.annotate('', (p[0]+d[0], p[1]+d[1]), p, arrowprops=dict(arrowstyle='-|>', lw=1.6, color=c, shrinkA=0, shrinkB=0), zorder=11); label(ax, p[0]+d[0]*.5+off[0], p[1]+d[1]*.5+off[1], m, s, c, 12)
def pylon(pdf):
    s = Sheet('S-147', 'Pylons of the nacelles', '280, 500, 540', 'How 200 MN from each drive get into the hull', where=(0, box(84, -418, 146, -246).union(box(-146, -418, -84, -246))))
    a = s.view(24, 268, 420, 280, -436., -196., 500); a.set(xlim=(-436, -226), ylim=(-197, -57)); s.t(26, 555, 'A  Starboard side from above, cut at the pylons, bow to the right, 1:500', 10, w='bold'); q = lambda x0, y0, x1, y1: Polygon([T(x0, y0), T(x1, y0), T(x1, y1), T(x0, y1)])
    draw(a, Polygon([T(60, -440), T(84, -440), T(84, -226), T(60, -226)]), '#f4f5f6', 'none', 0, 1); line(a, [T(84, -436), T(84, -226)], INK, .9, 6); draw(a, q(141, -440, 191, -226), '#f4f5f6', INK, .6, 1); line(a, [T(166, -436), T(166, -226)], SOFT, .3, 2, ls='-.')
    for n in W.PYL:
        e = edge(n); draw(a, Polygon([T(*p) for p in e]), PL, BLUE, .7, 3); f0, f1 = np.array(e[0]), np.array(e[1]); g0, g1 = np.array(e[3]), np.array(e[2])
        for i in range(1, 20): f = i/19.4; line(a, [T(*(f0+(f1-f0)*f)), T(*(g0+(g1-g0)*f))], BLUE, .18, 4)
        for u in (.3, .8): line(a, [T(*(f0+(g0-f0)*u)), T(*(f1+(g1-f1)*u))], BLUE, .5, 5)
        for u in np.arange(.02, 1., .8/54*2): line(a, [T(*(f0+(g0-f0)*u)), T(*(f1+(g1-f1)*u))], '#7fa6c6', .1, 3.5)
        m = (f0+f1+g0+g1)/4; label(a, *T(m[0], m[1]), 'Aft pylon PY1' if n == 'aft' else 'Fore pylon PY2', 2.8, BLUE, 9)
    for y, m in ((W.YW['W1'], 'wall, y -386'), (W.YW['W2'], 'spar, y -350'), (W.YW['W3'], 'wall, y -302'), (W.YW['W4'], 'tie TB1')): draw(a, q(60, y-(4.4 if m[0] == 's' else 2. if m[0] == 'w' else .6), 84, y+(4.4 if m[0] == 's' else 2. if m[0] == 'w' else .6)), '#e6b3a8' if m[0] == 't' else STL, RED if m[0] == 't' else BLUE, .4, 5); label(a, *T(63.5, y), m, 2.1, RED if m[0] == 't' else BLUE, 9)
    for y in (-400, -345, -290, -235): line(a, [T(141, y), T(191, y)], SOFT, .5, 2)
    label(a, *T(179, -330), 'Nacelle, drive axis at x 166', 2.8, SOFT, 9); label(a, *T(72, -326), 'Hull', 2.8, SOFT, 9)
    for n in W.PYL: y = (W.PYL[n][0]+W.PYL[n][1])/2-14; force(a, T(166, y-15), (30, 0), f'{W.F0/2e6:.0f} MN', off=(0, 3.))
    for n in W.PYL: r = W.C2[n][0]; y = (W.PYL[n][0]+W.PYL[n][1])/2; force(a, T(88., y-14), (28, 0), f'{abs(r["V"])/1e6:.0f} MN, {abs(r["M"])/1e9:.1f} GNm', GN, off=(0, -3.6))
    dim(a, T(193.5, -418), T(193.5, -376), 0, 9); dim(a, T(193.5, -306), T(193.5, -266), 0, 9); dim(a, T(58.5, -412), T(58.5, -356), 0, 9); dim(a, T(58.5, -300), T(58.5, -246), 0, 9); s.bar(360, 256, 500); s.bow(200, 256)
    b = s.view(462, 420, 222, 128, -1.8, -11.5, 280); s.t(462, 555, 'B  Section of the aft pylon at the hull, 1:280', 10, w='bold'); h = W.hexa(56., 9.); P_ = Polygon(h); draw(b, P_, 'w', BLUE, 1.2, 3); w = P_.buffer(-.29); draw(b, w, 'none', '#7fa6c6', .25, 3)
    for x in np.arange(17.2, 44.6, .8): [line(b, [(x, k*9), (x, k*8.68)], BLUE, .35, 4) for k in (1, -1)]
    for x in (22.4, 33.6): line(b, [(x, -9), (x, 9)], BLUE, .4, 3, ls='--')
    label(b, 28, 0, 'rib every 3.2 m\nwith openings', 2.2, SOFT, 9); label(b, 28, 6.6, 'plate 40, T 290 every 0.8', 2., BLUE, 9); dim(b, (0, -10.6), (56, -10.6), 0, 9); dim(b, (57.8, -9), (57.8, 9), 0, 9); label(b, 6.5, 0, 'aft edge', 2., SOFT, 9); label(b, 49.5, 0, 'forward edge', 2., SOFT, 9)
    c = s.view(462, 262, 222, 140, 38., -40., 540); s.t(462, 408, 'C  Propellant hall, starboard, looking to the bow, 1:540', 10, w='bold'); P = H.PROP; draw(c, box(P['x0'], -36, 78.5, 36), '#f8f8f6', INK, .6, 1); x, y, r, l = P['tanks'][1]
    draw(c, Point(x, l).buffer(r).union(Point(x, -l).buffer(r)).union(box(x-r, -l, x+r, l)).intersection(box(0, -35.5, 99, 35.5)), '#e9eef5', SOFT, .3, 2); label(c, x, -26, 'Tank behind the tie', 2.2, SOFT, 9); draw(c, box(42, -6, 78.5, 18), '#f0c9c0', RED, .5, 5); [line(c, [(42, z), (78.5, z)], RED, .15, 6) for z in np.arange(-5.2, 18, .8)]; label(c, 60, 6, 'TB1, 24 m high', 2.8, RED, 9)
    for z in (-36, -12, 12+0): z != 12 and line(c, [(42, z), (78.5, z)], INK, .5, 6); 
    label(c, 47.5, -10.2, 'walkway -12', 2., SOFT, 9); dim(c, (80.5, -6), (80.5, 18), 0, 9); dim(c, (80.5, -12), (80.5, -6), 0, 9); draw(c, Polygon([(78.5, -3), (99, -3), (99, 15), (78.5, 15)]), PL, BLUE, .5, 4); label(c, 89, 6, 'pylon PY2', 2.4, BLUE, 9); draw(c, box(38, -36, 42, 36), '#ead7c3', BR, .3, 2)
    s.table(24, 236, [('Mark', 14, 'l'), ('Part', 60, 'l'), ('Size, mm', 88, 'l'), ('Steel', 18, 'l')], [('PY1, PY2', 'Six sides of a pylon', '40, T 290 x 14 + 220 x 30 every 800', 'S690QL'), ('-', 'Ribs across', '20, every 3,200, openings with collars', 'S690QL'), ('TB1', 'Tie in each propellant hall', '2 x 30, 1,200 apart, 24,000 high, ribs every 800', 'S690QL'), ('-', 'Pylon spar in the hull, y -350', '2 x 30 at least, 18,000 high', 'S690QL')], 6.8, head='Parts')
    SB.CH_(24, 180, s, W.MYP); y = SB.working(s, 236, 240, ['22'], 190)
    s.notes(['#What this is', 'Each nacelle hangs on two hollow arms. They carry the push of its drive into the hull. The outline of the ship stays as it is.', '#The hard case', 'Both drives together are easy. If one fails, the other must stop at once. Until then it pushes alone and pulls the ship round.', '#Red', 'New part: a steel box between the first and second hydrogen tank of each hall. Not in the 3D model.', '#Not covered', 'Holes in the arms: the way for people in the aft arm, pipes, jump leads. Joints of the arm to nacelle and hull. Fatigue. The main corridor cuts the walls behind the hull side; its frame is not drawn.', '#See', 'S-142 stores in the nacelle, S-148 whole ship.'], 535, size=7.8, width=62); s.save(pdf)
def beam(pdf):
    s = Sheet('S-148', 'The ship as one beam', '2000', 'What pushes, bends and turns the whole ship', where=(0, box(-25, -185, 25, 130)))
    kx = 2000; a = s.view(60, 420, 520, 122, -520., -122., kx); s.t(26, 555, 'A  Ship from above, one drive fails, 1:2000', 10, w='bold'); draw(a, T2(G.hull(0)), '#eef1f4', SOFT, .5, 1); draw(a, box(-185, -25, 130, 25), STL, BLUE, .7, 3); label(a, -28, 0, 'Spine, 50 m across, the part that carries', 5., BLUE, 9)
    for k in (1, -1): draw(a, Polygon([(-470, k*141), (-60, k*147), (-60, k*185), (-470, k*191)]).intersection(box(-999, -121, 999, 121)), '#f4f5f6', SOFT, .4, 1); [draw(a, Polygon([T(k*x, y) for x, y in edge(n)]).intersection(box(-999, -121, 999, 121)), PL, BLUE, .4, 2) for n in W.PYL]
    def chart(y, h, vals, m, u, c, top, fmt):
        b = s.f.add_axes([60/s.W, y/s.H, 520/s.W, h/s.H]); b.set(xlim=(-520, 520), ylim=(0, top)); [b.spines[e].set_visible(False) for e in ('top', 'right')]; b.tick_params(labelsize=7, width=.5, length=2); b.fill_between(YY, vals, color=c, alpha=.25, lw=0); b.plot(YY, vals, c=c, lw=1.1); b.axvspan(-185, 130, color=STL, alpha=.25, lw=0); s.t(26, y+h+3, m, 10, w='bold'); b.set_ylabel(u, fontsize=7)
        for y_ in (-185, 130): v = vals[np.argmin(abs(YY-y_))]; b.annotate(fmt.format(v), (y_, v), (6, 4), textcoords='offset points', fontsize=7.5, color=c)
    YY = np.arange(-500, 501, 5.)
    m = W.W[1]/2/1e6; mm = np.interp(YY, W.Y, m); chart(340, 56, mm*1e3, 'B  Weight along the ship without nacelles, heavy estimate', 'kt / 100 m' if False else 't per m', SOFT, mm.max()*1.15e3, '{:,.0f}')
    fN = np.array([max(W.cut(i, 'both', y)[0] for i in (0, 1)) for y in YY])/1e6; chart(258, 58, np.where(YY > -246, fN, np.nan), 'C  Push along the ship ahead of the pylons, both drives', 'MN', GN, 220, '{:.0f} MN')
    fM = np.array([max(abs(W.cut(i, 'one', y)[1]) for i in (0, 1)) for y in YY])*W.DAF/1e9; chart(176, 58, np.where(YY > -246, fM, np.nan), 'D  Bending from one drive alone, factor 2.0 included', 'GNm', RED, 55, '{:.0f} GNm')
    s.table(596, 538, [('y', 15, 'r'), ('Plate', 15, 'r'), ('Push', 16, 'r'), ('Bending', 19, 'r'), ('MPa', 14, 'r')], [[f'{t[0]:.0f}', f'{W.tsp(t[0]):.0f}', f'{t[1]/1e6:.0f}', f'{t[3]/1e9:.1f}', f'{t[6]:.0f}'] for t in W.TAB], 6.8, head='Spine: mm, MN, GNm')
    c = s.view(596, 372, 88, 88, -39., -40., 1000 if False else 900); s.t(596, 464, 'E  Spine, 1:900', 10, w='bold'); O_ = Polygon(W.OCT); draw(c, O_.difference(O_.buffer(-1.)), STL, BLUE, .5, 3); label(c, 0, 0, 'plate 50, from\ny -60 on 35', 2.6, BLUE, 9); dim(c, (-25, -29), (25, -29), 0, 9)
    d = s.view(596, 262, 88, 90, -.05, -.05, 20); s.t(596, 354, 'F  LS1 on the plate, 1:20', 10, w='bold'); draw(d, box(0, 0, 1.65, .05), STL, INK, .3, 3); [draw(d, box(x-.006, .05, x+.006, .23), STL, INK, .3, 3) or draw(d, box(x-.07, .23, x+.07, .25), STL, INK, .3, 3) for x in (.4, 1.2)]; dim(d, (.4, .36), (1.2, .36), 0, 9); s.t(640, 262-6, 'T 180 x 12 + 140 x 20 on plate 50', 7, ha='center'); draw(d, box(0, .6, 1.6, .65), STL, INK, .3, 3); [draw(d, box(x-.007, .65, x+.007, .94), '#ead7c3', BR, .3, 3) for x in (.02, 1.58)]; [draw(d, box(.03, .65, 1.57, .85), '#c9dbe9', BLUE, .3, 2)]; s.t(640, 321.5, 'LS1 between two ring frames, from the side', 7, ha='center'); dim(d, (.02, 1.04), (1.58, 1.04), 0, 9)
    SB.CH_(24, 146, s, W.MYS); y = SB.working(s, 236, 150, ['23'], 215)
    s.notes(['#What this is', 'The first check of the whole ship as one long beam. Weights are estimates, light and heavy; the worse one counts.', '#Result', 'The narrow spine between the reactor and the tower is the weak place. With the usual plate of 25 mm it would fail when one drive stops. It needs 50 and 35 mm and stiffeners along the ship.', '#A limit that comes out', f'The side thrusters must not push the ship sideways with more than {W.ALIM:.2f} m/s².', '#Weight', 'It does not bend the ship: the field plates close the pull in every deck.', '#Not covered', 'Ends of the spine, twist, the hatches to the containers, docking, swinging of the whole ship.'], 535, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); pylon(p); beam(p); p.close(); print([c for c in W.bad])
