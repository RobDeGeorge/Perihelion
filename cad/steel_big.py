"""S-132 and S-133: what carries the shield tank, the cistern and the propellant tanks. The numbers come from struct_big.py; steel.py draws the sheets."""
import itertools, textwrap, math, struct_big as W, struct_calc as Q, halls as H
from sheet import *
from shapely.geometry import Point, Polygon, box
BLUE, RED, SOFT, BR, WET = '#1f5f99', '#b3261e', '#5b6b78', '#7a4a1e', '#dcecf6'
P2 = lambda *q: Polygon(q)
def bar(ax, a, b, w, fc='#a9c6dd', ec=BLUE, z=5, lw=.2):
    d = np.array(b, float)-np.array(a, float); n = np.array((-d[1], d[0]))/np.hypot(*d)*w/2; a, b = np.array(a), np.array(b); draw(ax, Polygon([a-n, b-n, b+n, a+n]), fc, ec, lw, z)
def working(s, x, y, heads, wd, low=18, gap=1.8):
    s.t(x, y, 'Working', 10, w='bold'); y -= 7
    for h in heads:
        i = next(i for i, l in enumerate(W.LINES) if l.startswith('#'+h))
        if len(heads) > 1: s.t(x, y, W.LINES[i].lstrip('#0123456789 '), 8, w='bold', va='top'); y -= 5
        for m in itertools.takewhile(lambda l: not l.startswith('#'), W.LINES[i+1:]):
            for l in textwrap.wrap(m, wd): s.t(x, y, l, 8, va='top'); y -= 4.5
            y -= gap
    if y < low: print('WORKING OFF THE SHEET', heads, y)
    return y
CH_ = lambda x, y, s, q: s.table(x, y, [('Member', 58, 'l'), ('Check', 66, 'l'), ('Found', 20, 'r'), ('Limit', 20, 'r'), ('Unit', 13, 'l'), ('Use', 13, 'r')], [(a, b, f'{d:,.0f}', f'{c:,.0f}', u, f'{d/c:.0%}') for a, b, d, c, u in q], 6.6, head='Checks')
def shield(pdf):
    S = H.SHIELD; HX, Y0, Y1, F, C, X, G = (S[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1', 'x', 'deck')); DY, DR = S['dome']; XN = W.XN; R = H.HALL; T_ = H.HEAT; K = H.CIST
    s = Sheet('S-132', 'Shield tank', 400, 'Floor at +36, roof at +56, over the reactor hall', where=(36, box(-HX, Y0, HX, Y1)))
    a = s.view(24, 232, 345, 318, -69., -53., 400); s.t(30, 552, 'A  Section between the dome and the stern, looking to the bow, 1:400', 10, w='bold')
    draw(a, box(-HX, F, HX, W.WL), WET, 'none', .1, 1); [draw(a, box(-HX-.3, z, HX+.3, z+.5), '#39454f', INK, .1, 7) for z in (F-.5, C)]; [draw(a, box(k*HX-.15, F, k*HX+.15, C), '#39454f', INK, .1, 7) for k in (1, -1)]
    q = W.SIZES['TT1']; zb, zt = F+.5, F+.5+W.HT; c_, d_, p_ = (q[k][0]/1e3 for k in ('ch', 'dg', 'po'))
    for k in (1, -1):
        for i in range(5):
            u, v = k*XN[i], k*XN[i+1]; lo, hi = (u, v) if i < 3 else (v, u)            # pulled diagonals: up towards the wall
            if i == 1 and k > 0: lo, hi = v, u
            bar(a, (lo, zb), (hi, zt), d_, '#e6b3a8' if i == 1 and k > 0 else '#a9c6dd', RED if i == 1 and k > 0 else BLUE, 4)
        for x in XN[1:5]: bar(a, (k*x, zb), (k*x, zt), p_, z=4.5)
    bar(a, (0, zb), (0, zt), p_, z=4.5); bar(a, (-HX, zb), (HX, zb), c_, z=5); bar(a, (-HX, zt), (HX, zt), c_, z=5)
    draw(a, Point(X, G+1.).buffer(2.4), 'w', INK, .3, 8); label(a, X, G+1., 'Tunnel', 1.6, INK, 9, box_=False)
    for k in (1, -1):
        x0, x1 = sorted((k*34., k*37.)); draw(a, box(x0, K['z1'], x1, F-.5), '#ead7c3', BR, .15, 3); [draw(a, box(x-.2, K['z1'], x+.2, F-.5), '#7a4a1e', BR, .1, 5) for x in (x0, x1)]; [line(a, [(x0, z), (x1, z)], BR, .3, 5) for z in range(-32, 36, 4)]
        x0, x1 = sorted((k*T_['x0'], k*T_['x1'])); draw(a, box(x0, T_['z0'], x1, T_['z1']), '#f4f5f6', INK, .3, 2); label(a, k*52, 0, 'Heat exchanger\nhall', 2.4, SOFT, 9)
        draw(a, box(*sorted((k*34.8, k*36.2))[:1], K['z0'], sorted((k*34.8, k*36.2))[1], K['z1']), '#7a4a1e', BR, .1, 6)
        [draw(a, box(k*x-.25, K['z0'], k*x+.25, K['z1']), SOFT, SOFT, .1, 5) for x in (5, 15, 25, 45, 55)]
    draw(a, box(-34, R['z0'], 34, R['z1']), '#f4f5f6', INK, .3, 2); label(a, 0, 0, 'Reactor hall', 3.2, SOFT, 9); draw(a, box(-K['hx'], K['z0'], K['hx'], K['z1']), '#f4f5f6', INK, .4, 2); label(a, 10, -42, 'Cistern, empty', 2.4, SOFT, 9)
    label(a, 0, 61, f'{W.NDK} decks with rooms above', 2.4, SOFT, 9); label(a, 45, -29.5, 'Double wall SW2', 2.4, BR, 9); label(a, 41.5, -42, 'CC5', 2.4, BR, 9); label(a, -29.5, 46, 'pulled', 2., BLUE, 9); label(a, 24.8, 49, 'pushed', 2., RED, 9); label(a, -46, W.WL-2.8, f'Water level +{W.WL:.1f}', 2., BLUE, 9)
    dim(a, (-HX, 57.5), (-W.XS, 57.5), 3, 7); dim(a, (-W.XS, 57.5), (W.XS, 57.5), 3, 7); dim(a, (W.XS, 57.5), (HX, 57.5), 3, 7); dim(a, (-60, F), (-60, C), 3, 7); dim(a, (-63.5, K['z1']), (-63.5, F), 3, 7)
    b = s.view(385, 312, 176, 238, Y0-5., -59.5, 500); T = lambda x, y: (y, -x); s.t(387, 552, 'B  Trusses in plan, 1:500', 10, w='bold'); draw(b, Polygon([T(-HX, Y0), T(HX, Y0), T(HX, Y1), T(-HX, Y1)]), WET, INK, .6, 1)
    for k in (1, -1): draw(b, Polygon([T(k*34, Y0), T(k*37, Y0), T(k*37, Y1), T(k*34, Y1)]), '#ead7c3', BR, .2, 2)
    for y in W.TY: bar(b, T(-HX, y), T(HX, y), .9)
    for y in W.TT2Y: bar(b, T(-HX, y), T(HX, y), 1.2, '#e6b3a8', RED)
    for i in range(int(2*HX//4)+1): line(b, [T(-HX+1+4*i, W.GAP[0]), T(-HX+1+4*i, W.GAP[1])], '#2e7d4f', .3, 4)
    draw(b, Polygon([T(X-2.3, Y0), T(X+2.3, Y0), T(X+2.3, Y1-8), T(X-2.3, Y1-8)]), 'w', INK, .2, 5.5); draw(b, Point(*T(X, DY)).buffer(DR), 'w', INK, .3, 6); label(b, *T(X, DY), 'Dome', 2.2, INK, 9, box_=False); label(b, *T(-47, -369), 'TT1', 2.4, BLUE, 9); label(b, *T(-47, W.GAP[0]), 'TT2', 2.4, RED, 9); label(b, *T(-47, W.YR), 'TT2', 2.4, RED, 9); draw(b, Polygon([T(X-4.6, Y1-8), T(X+4.6, Y1-8), T(X+4.6, Y1), T(X-4.6, Y1)]), 'w', INK, .2, 5.6); label(b, *T(-20, DY), 'TG3 below\nthe floor', 2.2, '#2e7d4f', 9); label(b, *T(-35.5, -345), 'SW2', 2.2, BR, 9)
    dim(b, T(-59.5, W.GAP[0]), T(-59.5, W.GAP[1]), -1, 7); s.bow(520, 300); s.bar(40, 222, 400)
    f = lambda k, n: f'box {W.SIZES[k][n][0]} x {W.SIZES[k][n][1]}'; g = lambda d: f'{d.h:.0f} deep, web {d.tw}, flanges {d.bf} x {d.tf}'
    s.table(24, 206, [('Mark', 14, 'l'), ('Part', 62, 'l'), ('Size, mm', 96, 'l'), ('Steel', 18, 'l')], [(k, p, z, 'S690QL') for k, p, z in [('TT1', f'{len(W.TY)} trusses, every 6.0 m', f"chords {f('TT1','ch')}, diagonals {f('TT1','dg')}"), ('', 'posts', f('TT1', 'po')), ('TT2', 'beside the dome and the end room', f"chords {f('TT2','ch')}, diagonals {f('TT2','dg')}"), ('', 'posts', f('TT2', 'po')), ('TG3', 'Girder under the gap, every 4.0 m', g(W.TG3)), ('TF3', 'Frame on sides and ends, every 6.0 m', g(W.TF3)), ('TS2', 'Stiffener of floor and sides, 0.60 m', 'T 380 x 18 + 280 x 32 on 25 plate'), ('SW2', 'Double wall, x 34 and 37', 'two 25 plates, ribs F1 every 0.80 m'), ('CC5', '16 columns in the cistern', 'box 1500 x 85')]], 6.6, head='Parts')
    CH_(24, 147, s, [c for c in W.OWN if c[0].split()[0] in ('TT1', 'TT2', 'TG3', 'TS2', 'TP25', 'TF3', 'TF3,', 'SW2', 'Post', 'End') or c[0].endswith(('in SW2', 'for shell gas')) or c[0].startswith('Ring in a hole for shell') or 'for a lead loop' in c[0]]); working(s, 385, 296, ['13'], 128)
    s.notes(['#What this is', f'{W.TONS:,.0f} t of water between the reactor and the rooms above it, over a hall that is 68 m wide. It is the heaviest thing in the ship.', '#Why trusses', 'Girders under the tank have only 4 m of height; they would need flanges 140 mm thick and 2 m wide. Inside the tank there are 19 m.', '#Compared with the 3D model', 'The model shows the trusses, the double wall and the posts beside its doors as drawn here.', '#Not covered', 'Joints of the trusses, waves when the ship pushes, rust, and the field plates: they pull on the water, and the pull back on them has to be held somewhere. If they lie in the tank floor, most of this load closes there and the steel below gets lighter.']); s.save(pdf)
def basin(s):
    """section through the edge of the basin in the upper oxygen room"""
    v = s.view(470, 236, 170, 112, -.45, -.62, 25); d_, h, t = W.DO['up'], W.HB['up'], W.TI; s.t(470, 353, 'C  Cold floor of the oxygen rooms, upper room, 1:25', 10, w='bold'); FG = '#efe2b8'; SS = '#3a5f86'
    draw(v, box(-.3, -.45, 0, 2.05), '#59656f', INK, .3, 2); draw(v, box(0, -.025, 3.75, 0), '#59656f', INK, .3, 2); [draw(v, box(x-.007, -.4, x+.007, -.025), '#59656f', 'none', .1, 2) for x in (.4, 1.2, 2., 2.8, 3.6)]
    draw(v, box(0, 0, 3.75, t), FG, INK, .15, 3); draw(v, box(0, t, t, t+h), FG, INK, .15, 3); draw(v, box(t, t, 3.75, t+d_), '#d3e7f8', 'none', .1, 1)
    P_ = [(0, t+h), (t, t+h)]
    for i in range(4): z = t+h-.17-.34*i; P_ += [(t, z+.03), (t+.045, z), (t, z-.03)]
    P_ += [(t, t)]
    for i in range(10): x = t+.17+.34*i; P_ += [(x-.03, t), (x, t+.045), (x+.03, t)]
    P_ += [(3.75, t)]; line(v, P_, SS, .7, 6); line(v, [(t, t+d_), (3.75, t+d_)], BLUE, .3, 5)
    draw(v, box(2.25, 0, 2.55, t), '#c98f3a', INK, .3, 7); draw(v, box(1.98, t, 2.82, 2.05), '#c3cad1', INK, .3, 7); draw(v, box(1.94, t, 1.98, t+.12), SS, 'none', .1, 8); draw(v, box(2.82, t, 2.86, t+.12), SS, 'none', .1, 8)
    dim(v, (3.2, t), (3.2, t+d_), 0, 7); dim(v, (1.3, 0), (1.3, t), 0, 7); dim(v, (.75, t), (.75, t+h), 0, 7)
    label(v, 1.55, 1.05, 'Liquid if one\nball empties', 2.1, BLUE, 9, box_=False); label(v, 2.4, 1.2, 'Leg of\na ball', 2.1, INK, 9, box_=False)
    s.table(470, 226, [('Part of the cold floor', 48, 'l'), ('Size', 122, 'l')], [('Sheet', '304L, 2 mm, folds 60 wide and 45 high every 340 mm both ways'), ('Insulation', f'foam glass {t*1000:.0f} mm, in two layers with staggered joints'), ('Under legs and cradles', 'blocks of glass fibre G10, 300 x 300 x 200'), ('Collar', '304L, 120 mm high, welded to sheet and leg'), ('Height at the walls', f"upper room {h:.1f} m, lower room {W.HB['low']:.1f} m"), ('Steel floor below', f'stays at {W.tf:.0f} °C')], 6.6)
    s.table(470, 168, [('Openings for the oxygen pipes, set P', 62, 'l'), ('Round, m', 24, 'l'), ('x, y', 84, 'l')], [('Belly and floor -36, room relief', '4 x 1.15', '±38.3, -282.5 and ±38.3, -288.5'), ('Belly, dump lines', '2 x 0.75', '-38.3, -285.2 and -38.3, -292.0'), ('Floor -36, dump line of the upper room', '0.75', '-38.3, -285.2'), ('Floor +8 and roof -4, relief of the upper room', '2 x 1.15', '±38.3, -282.5'), ('Roof -4, dump line of the upper room', '0.75', '-38.3, -285.2'), ('Pit in floor +8 and floor -36', '1.5 x 1.5, 1.0 deep', '-37.4, -285.2 and -37.4, -292.0')], 6.6); s.t(470, 133, 'Each opening gets a ring of plate with the area that was cut out. The pits are part of the cold floor.', 7.5)
def under(s):
    v = s.view(293, 350, 156, 56, -62.4, -74.5, 800); s.t(293, 409, 'E  Across the ship at y -344, 1:800', 10, w='bold'); HL = '#c9ced2'; BR = '#e2b98a'
    draw(v, box(-60, -36, 60, -34), HL, INK, .4, 3); draw(v, box(-60, -48.2, 60, -47.8), BR, INK, .2, 3); draw(v, box(-60, -49.4, 60, -48.2), HL, INK, .4, 3); draw(v, box(-60, -57.3, 60, -56.9), INK, INK, .3, 5)
    for x in range(-55, 60, 10): h = 1.15 if abs(x) == 35 else .65; b = h-.4; draw(v, box(x-h, -47.8, x+h, -36), BR, INK, .2, 4); draw(v, box(x-b, -47.8, x+b, -36), BLUE, BLUE, .2, 5); draw(v, box(x-b, -57, x+b, -49.4), BLUE, BLUE, .2, 5)
    for x in (-26, 0, 26): draw(v, Point(x, -61).buffer(11.5, 48).intersection(box(-60, -80, 60, -57.3)), '#eef0f2', INK, .6, 4); label(v, x, -66, 'reserve tank', 1.8, INK, 9)
    label(v, 0, -42, 'cistern', 2.2, INK, 9); label(v, 0, -53.2, 'nitrogen, posts CP4 and CP5', 2., INK, 9); label(v, 48.5, -60, 'hull -57', 2., INK, 9); label(v, 49, -52, 'FL8', 2., INK, 9)
def screen(s):
    v = s.view(470, 20, 112, 98, -314., -58.5, 270); s.t(470, 121, 'D  Screen SC1 between cistern and oxygen, x 0, bow to the right, 1:270', 10, w='bold'); HL = '#c9ced2'; BR = '#e2b98a'
    for g, c in ((box(-314, -57, -286, -56), HL), (box(-314, -36, -304, -32), HL), (box(-314, -48.8, -304, -48.2), HL), (box(-304.3, -48.8, -304, -36), HL), (box(-300, -36.6, -286, -36), HL)): draw(v, g, c, INK, .5, 3)
    draw(v, box(-314, -48.2, -304.3, -47.8), BR, INK, .3, 4); draw(v, box(-314, -36.4, -304.3, -36), BR, INK, .3, 4); draw(v, box(-304.7, -47.8, -304.3, -36.4), BR, INK, .3, 4); draw(v, box(-300.81, -56, -300.5, -36), BLUE, BLUE, .4, 5); draw(v, box(-300.5, -56, -300.35, -36), '#f0dfae', INK, .2, 5); draw(v, box(-304, -36.3, -300.5, -36), BLUE, BLUE, .4, 5)
    [draw(v, Point(y, z).buffer(r), '#dceaf7', BLUE, .8, 6) for y, z, r in ((-299.4+.35, -44, .575), (-295.2, -46, .45))]
    label(v, -309.5, -42, 'cistern', 2.4, INK, 9); label(v, -302.4, -50.5, 'nitrogen', 2., INK, 9); label(v, -293.5, -52.5, 'under the oxygen room', 2.2, INK, 9); label(v, -293, -34, 'lower oxygen room', 2.2, INK, 9); label(v, -309, -34, 'floor FL7', 2.2, INK, 9); label(v, -292, -43, 'oxygen vent\nand feed', 2., BLUE, 9); label(v, -305, -54.2, 'cold hull', 2., INK, 9); dim(v, (-304, -38.2), (-300.5, -38.2), 0, 9)
def propellant(pdf):
    K, PR, O = H.CIST, H.PROP, H.OXY; s = Sheet('S-133', 'Cistern and propellant tanks', '440, 600, 25', 'Floors at -48, -36 and +8', where=(-48, unary_union([box(-K['hx'], K['y0'], K['hx'], K['y1']), Polygon(PR['outer']), Polygon([(-x, y) for x, y in PR['outer']]), box(-O['hx'], O['y0'], O['hx'], O['y1'])])))
    T = lambda x, y: (y, -x); a = s.view(24, 268, 208, 282, K['y0']-2., -62., 440); s.t(30, 552, 'A  Cistern, floor at -48, 1:440', 10, w='bold'); draw(a, Polygon([T(-K['hx'], K['y0']), T(K['hx'], K['y0']), T(K['hx'], K['y1']), T(-K['hx'], K['y1'])]), '#f1f2f4', INK, .6, 1)
    for i in range(12):
        for j in range(8):
            x, y = -55.+10*i, K['y0']+5+10*j; big = abs(x) == 35; w = .75 if big else .25; q = T(x, y); draw(a, box(q[0]-w, q[1]-w, q[0]+w, q[1]+w), BR if big else BLUE, 'none', .1, 5)
    for k in (1, -1): label(a, *T(k*38.6, -344), 'Under the double wall: CC5', 2.4, BR, 9)
    label(a, *T(0, -344), 'CC4 everywhere else', 2.4, BLUE, 9); dim(a, T(-60, -369), T(-60, -359), -4, 7)
    s.t(24, 246, 'NO BLANKET on the hull outside, x -60 to 60, y -384 to -304, and no insulation inside: with it the floor steel gets 195 °C after a dump.', 8, '#b3261e', 'bold')
    b = s.view(245, 268, 170, 282, PR['y0']-5, -84.6, 600); s.t(250, 552, 'B  Hydrogen and oxygen, 1:600', 10, w='bold')
    for k in (1, -1):
        draw(b, Polygon([T(k*x, y) for x, y in PR['outer']]), '#f1f2f4', INK, .6, 1)
        for i, q in enumerate(W.PT):
            c = T(k*q['x'], q['y']); draw(b, Point(*c).buffer(q['r']), '#eaf3ea', '#2e7d4f', .4, 3); label(b, *c, 'empty' if i == 2 and k < 0 else f"H2\n{q['m']:,.0f} t", 2.6 if i < 2 else 2., INK, 9, box_=False)
            for n in range(q['legs']): an = 2*math.pi*(n+.5)/q['legs']; draw(b, Point(c[0]+(q['r']-.2)*math.cos(an), c[1]+(q['r']-.2)*math.sin(an)).buffer(.5), INK, 'none', .1, 6)
    draw(b, Polygon([T(-O['hx'], O['y0']), T(O['hx'], O['y0']), T(O['hx'], O['y1']), T(-O['hx'], O['y1'])]), '#f1f2f4', INK, .5, 1)
    for x in (-26., 0., 26.): c = T(x, -288.6); draw(b, Point(*c).buffer(W.RB), '#e3eefa', BLUE, .4, 3); label(b, *c, f'O2\n{W.mb:,.0f} t', 2.4, INK, 9, box_=False)
    label(b, -244, 24, 'Upper oxygen room drawn, floor at +8.\nThe lower one, floor at -36, has nine drums.', 2.2, SOFT, 9); s.bar(40, 256, 440); s.bow(200, 256); s.bar(262, 256, 600)
    y = s.table(470, 548, [('Hydrogen tank', 26, 'l'), ('Radius', 16, 'r'), ('Height', 16, 'r'), ('m³', 18, 'r'), ('t', 14, 'r'), ('Legs', 12, 'r'), ('kN a leg', 18, 'r'), ('Shell, MPa', 20, 'r')], [(f"{i+1}, x ±{q['x']}, y {q['y']}", f"{q['r']:.1f}", f"{2*q['t']+q['r']:.0f}", f"{q['vol']:,.0f}", f"{q['m']:,.0f}", q['legs'], f"{q['N']:,.0f}", f"{q['sh']:.0f}") for i, q in enumerate(W.PT)], 6.6, head='Hydrogen tanks, one of each on either side')
    CH_(470, y-18, s, [c for c in W.OWN if c[0].split()[0] in ('CC4', 'CC5', 'CC5,', 'Screen', 'Plug', 'FL8', 'FL8,', 'CP4', 'CP4,', 'CP5', 'Hydrogen', 'Leg', 'Oxygen', 'Basin,', 'Rack', 'Ball,', 'Header')]); basin(s); screen(s); under(s); working(s, 24, 236, ['14'], 176, gap=.8); working(s, 292, 236, ['15'], 112)
    s.notes(['#What this is', 'The three heavy things round the reactor that are not water for people: the empty cistern, the hydrogen and the oxygen.', '#How it stands', 'The double wall of the reactor hall ends on the cistern. Two rows of its columns become much stronger.', '#For the owner', f'The tanks hold {W.MR:.1f} times as much oxygen as hydrogen. If the engines burn the two, about six is right. See the working.', '#Not covered', 'Boil-off (set M), tanks that shake when the engines start, the empty tank with the way in, and the feet of the rack OP1. The floors at -36 and +8: S-154.']); s.save(pdf)
