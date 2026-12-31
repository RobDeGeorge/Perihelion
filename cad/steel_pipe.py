"""S-164 feet of the pipe holders and holes for pipes. The numbers come from struct_pipe.py."""
import struct_pipe as C, steel_big as SB
from sheet import *
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
RED, BLUE, SOFT, ORA = SB.RED, SB.BLUE, SB.SOFT, '#c7761a'; NEW, STL = '#e6b3a8', '#a9c6dd'
COL = dict(PF1='#9aa7b3', PF2='#5b8db8', PF3='#2f9e6b', PF4='#e09b2d', PF5='#d2562a', PF6='#a3122a'); SZ = dict(PF1=.5, PF2=.7, PF3=.9, PF4=1.5, PF5=2., PF6=2.6)
def pipe(pdf):
    s = Sheet('S-164', 'Feet and holes for the cooling pipes', '450, 12, 25, 10', f'{len(C.ROW)} holders and {len(C.OPEN_)} holes, condenser water and ammonia', where=(0, unary_union([box(-90, -420, 90, -180), box(-70, 140, 70, 200)])))
    out = [r for r in C.ROW if r['where'] == 'outside']; P = lambda r: (float(r['y']), float(r['x']))
    for i, (y0, y1, x0, y, w, nm) in enumerate(((-312, -168, 24, 340, 320, 'A  Holders outside and holes, from above, aft part, bow to the right, 1:450'), (138, 178, 364, 340, 89, 'B  Holes in the fore part, 1:450'))):
        a = s.view(x0, y, w, 212, y0, -47.5, 450); s.t(x0+2, y+216, nm, 10, w='bold')
        import geom as G; hull = G.hull(0).intersection(box(-200, y0, 200, y1))
        for g in getattr(hull, 'geoms', [hull]):
            if g.geom_type == 'Polygon': draw(a, Polygon([(q[1], q[0]) for q in g.exterior.coords]).intersection(box(y0, -47.5, y1, 47.5)), '#f4f5f6', SOFT, .35, 1)
        for r in sorted(out, key=lambda r: r['M']):
            q = P(r)
            if y0 < q[0] < y1 and abs(q[1]) < 47: draw(a, Point_(q, SZ[r['tube']]), COL[r['tube']], INK if r['stay'] else 'none', .3, 5)
        for q in C.OPEN_:
            u, v = float(q['y']), float(q['x'])
            if y0 < u < y1 and abs(v) < 47: draw(a, box(u-.8, v-.8, u+.8, v+.8), 'none', RED, .5, 6)
    far = sum(abs(float(r['x'])) >= 47 for r in out); s.t(24, 334, f'{far} holders at the outer coolers, more than 47 m from the middle, are not drawn: see the list.', 7.5, c=SOFT)
    b = s.view(24, 196, 150, 118, -.95, -.55, 12); s.t(24, 320, 'C  PF1, PF2 over a frame, 1:12', 10, w='bold')
    draw(b, box(-.85, 0, .85, .025), STL, INK, .5, 4); draw(b, box(-.007, -.29, .007, 0), STL, INK, .4, 3); draw(b, box(-.11, -.32, .11, -.29), STL, INK, .4, 3); draw(b, box(-.375, .025, .375, .045), NEW, RED, .5, 5); [draw(b, Polygon([(k*.084, .045), (k*.365, .045), (k*.084, .3)]), NEW, RED, .4, 5) for k in (1, -1)]; draw(b, box(-.084, .045, .084, .78), NEW, RED, .5, 5); draw(b, box(-.85, .045, -.375, .12), '#f7e7c0', SOFT, .2, 2); draw(b, box(.375, .045, .85, .12), '#f7e7c0', SOFT, .2, 2)
    label(b, .47, .4, 'post, 304L\noutside', 2.1, RED, 9); label(b, .45, -.17, 'frame F1', 2.1, INK, 9); label(b, -.52, .3, 'pad 750 x 750\nx 20, 4 gussets', 2.1, RED, 9); dim(b, (-.375, -.42), (.375, -.42), 0, 9)
    c = s.view(196, 196, 176, 118, -2.2, -.95, 25); s.t(196, 320, 'D  PF3 to PF6 on two rails, 1:25', 10, w='bold')
    draw(c, box(-2.1, 0, 2.1, .025), STL, INK, .5, 4); [(draw(c, box(k*.8-.007, -.29, k*.8+.007, 0), STL, INK, .4, 3), draw(c, box(k*.8-.11, -.32, k*.8+.11, -.29), STL, INK, .4, 3)) for k in (-1, 1)]; draw(c, box(-1., .025, 1., .225), NEW, RED, .5, 5); draw(c, box(-.254, .225, .254, 1.75), NEW, RED, .5, 5); label(c, 1.2, 1.1, 'PF6: 508 x 16\nPF5: 406 x 12.5\nPF4: 324 x 12.5\nPF3: 219 x 10', 2., RED, 9); label(c, -1.45, .55, 'rails RL1,\n200 x 200 x 16', 2., RED, 9); dim(c, (-.8, -.5), (.8, -.5), 0, 9)
    d = s.view(394, 196, 190, 118, -.95, -.6, 10); s.t(394, 320, 'E  Hole in the hull, collar CO2, 1:10', 10, w='bold')
    R = C.DM/2e3; [draw(d, box(*sorted((k*.93, k*(R+.04)))[:1], 0, sorted((k*.93, k*(R+.04)))[1], .025), STL, INK, .5, 4) for k in (1, -1)]; [draw(d, box(min(k*R, k*(R+.04)), -.1375, max(k*R, k*(R+.04)), .1625), NEW, RED, .5, 5) for k in (1, -1)]; [draw(d, box(min(k*(R-.05), k*R), .1505, max(k*(R-.05), k*R), .1625), ORA, INK, .3, 5) for k in (1, -1)]; draw(d, box(-(R-.05), -.45, R-.05, .5), '#f7e7c0', SOFT, .3, 2); draw(d, box(-.13, -.45, .13, .5), '#dfe8ee', BLUE, .5, 3)
    label(d, 0, .3, 'pipe', 2.2, BLUE, 9); label(d, .62, .32, 'lid 12, 304L,\nbellows to the pipe', 2., ORA, 9); label(d, .62, -.25, 'CO2, 40 x 300', 2.1, RED, 9); dim(d, (-R, -.52), (R, -.52), 0, 9); label(d, -.62, .32, 'outside', 2., SOFT, 9); label(d, -.62, -.25, 'inside', 2., SOFT, 9)
    top = sorted(C.ROW, key=lambda r: -r['M'])[:16]; s.table(474, 440, [('Holder', 48, 'l'), ('x', 15, 'r'), ('y', 17, 'r'), ('z', 15, 'r'), ('Arm m', 15, 'r'), ('kN', 13, 'r'), ('kNm', 15, 'r'), ('Post', 13, 'l')], [(r['holder'], *[f'{float(r[k]):.1f}' for k in 'xyz'], f"{r['arm']:.2f}", f"{r['F']:.0f}", f"{r['M']:.0f}", r['tube']) for r in top], 7., head='The largest, with 1.35 on the moment')
    s.table(474, 548, [('Post', 14, 'l'), ('Tube, mm', 30, 'l'), ('Outside', 18, 'r'), ('Inside', 18, 'r'), ('Foot', 46, 'l')], [(n, f'{q:g} x {t:g}', str(C.CNT.get((n, 'outside'), 0)), str(C.CNT.get((n, 'inside'), 0)), 'pad over a frame' if n in ('PF1', 'PF2') else 'rails RL1 over two frames') for n, q, t in C.TUBES], 7., head='Posts')
    s.table(24, 176, [('Member', 84, 'l'), ('Check', 98, 'l'), ('Found', 18, 'r'), ('Limit', 18, 'r'), ('Unit', 12, 'l'), ('Use', 14, 'r')], [(m, k, f'{f:,.0f}', f'{l:,.0f}', u, f'{f/l*100:.0f}%') for m, k, f, l, u in C.MYP], 7., head='Checks')
    SB.working(s, 292, 180, ['40'], 230)
    s.key([(COL[n], None, None, f'Post {n}') for n in COL]+[('w', INK, None, 'Dark edge: a stop, stays where it is'), ('w', RED, None, 'Hole for a pipe')], 566)
    s.notes(['#What this is', 'How the pipes of the cooling loops are held on the hull and go through it. Places, forces and movement come from the 3D CAD set.', '#Rule', 'No post on bare plate, no hole through a frame.', '#Lists', 'cad/schedules/S_pipe_feet.csv: every holder with its post. cad/equipment/loops_openings.csv: every hole.', '#How far to trust it', 'Hand calculation. Shaking and fatigue are not counted.', '#See', 'S-165 steel for the pipes inside, M-261 pipes, S-155 roof XR2, S-150 wall FW1.'], 470, size=7.8, width=62); s.save(pdf); C.out()
def inside(pdf):
    s = Sheet('S-165', 'Steel for the cooling pipes inside', '120, 300, 60', f'{len(C.STAND)} stands, {len(C.pair)} brackets, two masts', where=(-24, unary_union([box(38, -384, 84, -354), box(-84, -384, -38, -354), box(-38, -262, -28, -190)])))
    a = s.view(24, 330, 400, 236, 36.5, -383, 120); s.t(24, 570, 'A  Aft cooler hall, starboard, stands on floor XF2 seen from above, 1:120', 10, w='bold')
    draw(a, box(36.5, -382.6, 83, -355), '#f7f7f5', 'none', 0, 1); draw(a, box(83, -382.6, 84.4, -355), STL, INK, .5, 2); draw(a, box(36.5, -384, 84.4, -382.1), STL, INK, .5, 2)
    for r in C.RK:
        if r['tube'] != 'bracket' and float(r['x']) > 0: draw(a, Point_((float(r['x']), float(r['y'])), .13), BLUE, 'none', 0, 6)
    n = 0
    for q in C.STAND:
        if q['x'] > 0: n += 1; draw(a, box(q['x']-.35, q['y']-.35, q['x']+.35, q['y']+.35), ORA if q['stop'] else NEW, RED, .5, 5); q['stop'] and draw(a, box(min(q['x'], q['two'][0])-.12, min(q['y'], q['two'][1])-.12, max(q['x'], q['two'][0])+.12, max(q['y'], q['two'][1])+.12), ORA, RED, .4, 4); label(a, q['x']+.2, q['y']-.75, f"{'SD6' if q['stop'] else 'SD5'} {q['x']:.1f} / {q['y']:.1f}", 1.7, INK, 8)
    draw(a, box(76.22, -362.88, 76.58, -362.52), RED, INK, .5, 7); draw(a, box(76.58, -362.78, 83, -362.62), NEW, RED, .4, 5); label(a, 79.6, -362.1, 'mast MA1', 2., RED, 9); label(a, 83.7, -371, 'XW3', 2.1, INK, 9, rotation=90); label(a, 60, -383.1, 'EW1', 2.1, INK, 9)
    b = s.view(440, 262, 130, 300, 72.5, -26, 300); s.t(440, 570, 'B  Mast MA1 behind the riser, looking to the bow, 1:300', 10, w='bold')
    draw(b, box(72.5, -26, 85.4, -24), STL, INK, .5, 3); draw(b, box(72.5, 24, 83, 26), STL, INK, .5, 3); draw(b, box(83, -24, 85.4, 24), STL, INK, .5, 3); draw(b, box(76.3, -16, 76.5, 47), '#dfe8ee', BLUE, .5, 6); draw(b, box(76.05, -24, 76.75, 23.7), NEW, RED, .5, 5); draw(b, box(76.05, 26, 76.75, 46), NEW, RED, .5, 5); draw(b, box(75.75, 23.7, 77.05, 24), ORA, RED, .4, 7)
    for z in (-16, -8, 0, 8, 16): draw(b, box(76.75, z-.08, 83, z+.08), NEW, RED, .4, 5)
    for z in (-12.5, -5, 2.4, 9.9, 16.9, 32.2, 39.6): draw(b, box(76.05, z-.15, 76.75, z+.15), RED, RED, .3, 7)
    label(b, 81, 36, 'slides at the hull\nand under XR2', 2.1, RED, 9); label(b, 80.5, 44, '350 x 350 x 12.5', 2.1, RED, 9); label(b, 80.6, 11.6, 'struts 150 x 150 x 8', 2., RED, 9); label(b, 74.2, 5, 'riser,\ntwo pipes', 2.1, BLUE, 9); label(b, 80.5, -12, 'stops', 2.1, RED, 9); label(b, 75, 27.5, 'XR2', 2.1, INK, 9); label(b, 75, -22.7, 'XF2', 2.1, INK, 9)
    c = s.view(24, 44, 262, 262, -263, -37, 300); s.t(24, 312, 'C  Port side wall SW3 of the jump hall from inside, bow to the right, 1:300', 10, w='bold')
    draw(c, box(-262, -36, -193.5, 40), '#f7f7f5', INK, .5, 1)
    for v in C.pair.values(): r = v[0]; y, z = float(r['y']), float(r['z']); w = .6 if r['stay'] else .4; draw(c, box(y-w, z-w, y+w, z+w), ORA if r['stay'] else NEW, RED, .5, 6)
    draw(c, box(-260.9, -32, -260.6, 38.3), BLUE, 'none', 0, 4); draw(c, box(-260.9, 38.05, -193.5, 38.35), BLUE, 'none', 0, 4)
    label(c, -250, 3, 'BK2 at the stop,\nBK1 elsewhere', 2.2, RED, 9); label(c, -228, 34.5, 'BK2 at the stops', 2.2, RED, 9); label(c, -228, -30, 'no bracket on bare plate: foot over two ribs, 0.80 m', 2.1, SOFT, 9)
    d = s.view(300, 190, 125, 110, 33.3, -1, 60); s.t(300, 312, 'D  Bracket BK2, 1:60', 10, w='bold')
    draw(d, box(38, -1, 38.12, 4), STL, INK, .5, 4); draw(d, box(38, 1.1, 39, 1.12), STL, INK, .4, 3); draw(d, box(33.9, 1., 38, 1.3), NEW, RED, .5, 5); draw(d, box(37.9, .6, 38, 1.7), RED, RED, .4, 6)
    for x in (34.25, 34.7): draw(d, Point_((x, 1.5), .16), '#dfe8ee', BLUE, .5, 6)
    label(d, 36.3, .5, '300 x 300 x 12.5', 2.1, RED, 9); label(d, 36.3, 2.4, 'BK1: 150 x 150 x 8', 2.1, RED, 9); label(d, 38.8, 3, 'SW3', 2.1, INK, 9); dim(d, (34.25, -.5), (38, -.5), 0, 9)
    e = s.view(440, 100, 130, 150, 0, -.5, 60); s.t(440, 256, 'E  Stands SD5 and SD6, 1:60', 10, w='bold')
    draw(e, box(0, -.4, 7.8, 0), STL, INK, .5, 3); draw(e, box(1.2, 0, 1.45, 7.4), NEW, RED, .5, 5); draw(e, box(.5, 7.4, 2.15, 7.6), NEW, RED, .5, 5); draw(e, box(.9, 0, 1.75, .04), RED, RED, .3, 6)
    draw(e, box(3.6, 0, 3.85, 7.4), ORA, RED, .5, 5); draw(e, box(5.6, 0, 5.85, 7.4), ORA, RED, .5, 5); draw(e, Polygon([(3.85, 3.6), (3.85, 3.8), (5.6, 7.1), (5.6, 6.9)]), ORA, RED, .4, 5); draw(e, Polygon([(3.85, 7.0), (3.85, 7.1), (3.86, 7.1), (3.86, 7.0)]), ORA, RED, .4, 5); draw(e, box(3.3, 7.4, 6.15, 7.6), ORA, RED, .5, 5)
    for x in (.8, 1.8, 3.9, 5.5): draw(e, Point_((x, 7.78), .17), '#dfe8ee', BLUE, .5, 6)
    label(e, 2.3, 4, 'SD5\n250 x 250 x 10', 2.1, RED, 9); label(e, 4.7, 2.7, 'SD6,\nposts 2 m apart', 2.1, RED, 9); label(e, 6, -.2, 'XF2', 2.1, INK, 9)
    s.table(300, 178, [('Member', 84, 'l'), ('Found', 15, 'r'), ('Limit', 15, 'r'), ('Unit', 11, 'l'), ('Use', 12, 'r')], [(m, f'{f:,.0f}', f'{l:,.0f}', u, f'{f/l*100:.0f}%') for m, k, f, l, u in C.MYR_], 7., head='Checks')
    SB.working(s, 300, 98, ['41'], 260)
    s.key([(NEW, RED, None, 'Stand SD5, bracket BK1'), (ORA, RED, None, 'Stand SD6, bracket BK2: takes a stop'), (BLUE, None, None, 'Pipe or holder'), (STL, INK, None, 'Steel as today')], 566)
    s.notes(['#What this is', 'Steel for the cooling pipes that run far from every wall. Port stands: mirrored but for the last metres, see the list.', '#Lists', 'cad/schedules/S_pipe_steel.csv: every piece with both ends.', '#How far to trust it', 'Hand calculation. Second posts of SD6 are not yet checked against machines.', '#See', 'S-164 posts and holes, S-155 floor XF2, S-146 jump hall.'], 500, size=7.8, width=62); s.save(pdf)
def Point_(q, r):
    from shapely.geometry import Point; return Point(q).buffer(r)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); pipe(p); inside(p); p.close(); print(C.bad)
