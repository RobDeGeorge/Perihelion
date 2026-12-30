"""S-141 jump drive hall and S-142 energy stores in the nacelle noses. The numbers come from struct_jump.py; steel.py draws the sheets."""
import math, itertools, struct_jump as W, struct_big as B, halls as H, steel_big as SB
from sheet import *
from shapely.geometry import Point, Polygon, box
BLUE, RED, SOFT, BR = SB.BLUE, SB.RED, SB.SOFT, SB.BR; bar = SB.bar; PLUM = '#7d5a86'; CF = '#3f4650'; STL = '#a9c6dd'
def mine(a): return [c for c in W.MYC if c[0].split()[0].rstrip(',') in a]
def jump(pdf):
    J = H.JUMP; hx, y0, y1, z0, z1 = (J[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1')); tx, ta, tb = J['tube']; yr, zr, R, rc = J['y'], J['z'], J['R'], J['r']
    s = Sheet('S-141', 'Jump drive hall', '300, 350', 'Floor at -36, roof at +40, round the main corridor', where=(-36, box(-hx, y0, hx, y1)))
    a = s.view(24, 262, 290, 290, -43.5, -41., 300); s.t(26, 555, 'A  Section through the ring at y -226, looking to the bow, 1:300', 10, w='bold')
    draw(a, box(-hx, z0, hx, z1), '#f4f5f6', INK, .5, 1)
    for k in (1, -1):
        x_, X_ = sorted((k*38., k*42.)); draw(a, box(x_, z0, X_, z1), '#ead7c3', BR, .15, 2); [draw(a, box(x-.15, z0, x+.15, z1), BR, 'none', .1, 3) for x in (x_, X_)]; [line(a, [(x_, z), (X_, z)], BR, .3, 3) for z in range(-32, 40, 4)]
        for z in (zr-10, zr+10): bar(a, (k*(hx-W.LA), z), (k*hx, z), .7, STL, BLUE, 6)
        zt = lambda x: zr-math.sqrt((R+rc+.4)**2-x*x); X = [14+1.3*i for i in np.arange(-3.5, 3.6, .5)]; draw(a, Polygon([(k*X[0], z0+1), *[(k*x, zt(x)) for x in X], (k*X[-1], z0+1)]), STL, BLUE, .3, 5); draw(a, box(k*14-6.2, z0, k*14+6.2, z0+1), '#7a8b99', INK, .2, 5)
        draw(a, box(k*2.25-.45, z0, k*2.25+.45, ta), STL, BLUE, .2, 4)
    draw(a, Point(0, zr).buffer(R+rc, 96).difference(Point(0, zr).buffer(R-rc, 96)), '#d9cbe0', PLUM, .4, 5.5)
    for i in range(24): t = math.pi*(i+.5)/12; line(a, [((R+q)*math.cos(t), zr+(R+q)*math.sin(t)) for q in (-rc, rc)], PLUM, .3, 6)
    for _, r in J['hoops']: draw(a, Point(0, zr).buffer(r+.8, 96).difference(Point(0, zr).buffer(r-.1, 96)), '#ececf2', SOFT, .2, 4)
    draw(a, box(-tx, ta, tx, tb).difference(box(-tx+.6, ta+1.2, tx-.6, tb-.6)), '#39454f', INK, .1, 7); draw(a, box(-tx+.6, ta+1.2, tx-.6, tb-.6), 'w', INK, .1, 7)
    for x, z, m, c in ((0, zr+R+4.4, f'Fixed ring, {W.MR:,.0f} t, bands of carbon fibre', PLUM), (-14, -31, 'SD1', BLUE), (14, -31, 'SD1', BLUE), (33, zr+12.6, 'AR1', BLUE), (33, zr-12., 'AR1', BLUE), (0, 7.2, 'TU1, main corridor', INK), (6.2, -30, 'TU3', BLUE), (-40, 42, 'SW3', BR), (0, -13, 'three pairs of turning hoops', SOFT)): label(a, x, z, m, 2.4, c, 9)
    dim(a, (-hx, z0), (hx, z0), -3, 7); dim(a, (-36, z0), (-36, z1), 0, 7); dim(a, (0, zr), (R, zr), 0, 7)
    b = s.view(330, 318, 300, 232, y0-9., -39.5, 350); s.t(332, 555, 'B  Section along the ship at x 0, bow to the right, 1:350', 10, w='bold'); draw(b, box(y0, z0, y1, z1), '#f4f5f6', INK, .5, 1)
    draw(b, box(y0-4, ta, y1+4, tb), '#c8d0d8', INK, .3, 5); [line(b, [(y, ta), (y, tb)], BLUE, .15, 6) for y in np.arange(y0+.8, y1, 1.6)]; [draw(b, box(y-.45, z0, y+.45, ta), STL, BLUE, .2, 4) for y in J['legs']]; [draw(b, box(y-.3, ta, y+.3, tb), RED, RED, .1, 7) for y in J['gates']]
    for e in (1, -1):
        draw(b, box(yr-rc, zr+e*R-rc, yr+rc, zr+e*R+rc), '#d9cbe0', PLUM, .4, 5); [draw(b, box(yr+d*y-1, zr+e*r-(.1 if e > 0 else .8), yr+d*y+1, zr+e*r+(.8 if e > 0 else .1)), '#ececf2', SOFT, .2, 5) for y, r in J['hoops'] for d in (1, -1)]
    draw(b, box(yr-3, z0+1, yr+3, zr-R-rc-.1), STL, BLUE, .3, 4); draw(b, box(yr-4.4, z0, yr+4.4, z0+1), '#7a8b99', INK, .2, 4); [line(b, [(yr+e*4, z0+1), (yr+e*2.9, z0+6.5)], BLUE, .8, 5) for e in (1, -1)]
    [label(b, *q) for q in ((yr, 33.5, 'Ring', 2.4, PLUM, 9), (yr+7.6, -32, 'SD1', 2.4, BLUE, 9), (-239, 6.6, 'TU1', 2.4, INK, 9), (-246, -20, 'TU3', 2.4, BLUE, 9), (-206, -20, 'TU3', 2.4, BLUE, 9), (-255.5, 7., 'gate', 2., RED, 9), (-195.5, 7., 'gate', 2., RED, 9))]
    dim(b, (J['legs'][0], -27), (J['legs'][1], -27), 0, 7); dim(b, (y0, z0), (y1, z0), -3, 7); s.bar(40, 252, 300); s.bow(560, 308)
    g = W.FR_; y = s.table(24, 238, [('Mark', 14, 'l'), ('Part', 58, 'l'), ('Size, mm', 92, 'l'), ('Steel', 22, 'l')], [('SD1', 'Two saddles under the ring', 'three boxes 9,100 x 1,600 x 40 each, foot 12.4 x 8.8 m', 'S690QL'), ('AR1', 'Four arms to the side walls', 'box 1,000 x 700 x 40', 'S690QL'), ('TU1', 'Box of the main corridor', f'{2*tx:.1f} x {tb-ta:.1f} m, plate 25', 'S690QL'), ('TU2', 'Frames of that box, every 1.6 m', f'{g.h:.0f} deep, web {g.tw}, flanges {g.bf} x {g.tf}', 'S690QL'), ('TU3', 'Four legs under it', 'box 900 x 20', 'S690QL'), ('SW3', 'Side walls, x 38 to 42', 'two plates 25, ribs every 0.80 m, ties every 4.0 m', 'S690QL'), ('CR1', 'Two crane girders, proposed', '4,000 deep, 900 wide, plate 40', 'S690QL')], 6.6, head='Parts')
    SB.CH_(24, 162, s, mine(('Saddle', 'Arm', 'Bands', 'Tube', 'Leg', 'Side', 'Crane'))); SB.working(s, 330, 296, ['16'], 150)
    s.notes(['#What this is', 'The ring stands round the only corridor between bow and stern. The corridor goes through it in a box of its own and touches nothing.', '#For the owner', f'The ring at {W.MR:,.0f} t holds the field only with bands of carbon fibre. Steel would need {W.MVS:,.0f} t.', 'Two gates shut the corridor for the 40 minutes of charging. Then there is no way between bow and stern.', '#Compared with the 3D model', 'The saddles, arms, legs and the box are where the model has them. The model has a crane that is too light, and two leads in one duct.', '#Assumed', 'All weights, 0.5 m/s² in any direction, 1,500 MPa in the fibre.', '#Not covered', 'What carries the saddles below -36, floor and roof of the hall, forces between ring and hoops, a coil that loses its cold, shaking.']); s.save(pdf)
def energy(pdf):
    N = H.ENERGY; X, hf, y0, y1, z0, z1, fr = (N[k] for k in ('x', 'half', 'y0', 'y1', 'z0', 'z1', 'front')); zg, zt = N['levels']
    s = Sheet('S-142', 'Energy stores in the nacelle noses', '200, 250', 'Starboard drawn, port is its mirror image. Floor at -36', where=(-36, unary_union([box(X-hf, y0, X+hf, y1), box(-X-hf, y0, -X+hf, y1)])))
    r_ = lambda y: 25+(y+150)*(20-25)/66; pr = lambda r: [(0, r*.95), (.5*r, r*.95), (r, .5*r), (r, .16*r), (r-3, .13*r), (r-3, -.13*r), (r, -.16*r), (r, -.5*r), (.5*r, -r*.95), (0, -r*.95)]
    a = s.view(24, 290, 290, 262, X-28., -46., 200); s.t(26, 555, 'A  Section across the nacelle at y -125, looking to the bow. Outboard to the right, 1:200', 10, w='bold'); r = r_(-125.); P = pr(r); P = [(X+x, -20+z) for x, z in P]+[(X-x, -20+z) for x, z in P[::-1]]
    draw(a, Polygon(P).buffer(.15).difference(Polygon(P)), '#39454f', INK, .1, 3); draw(a, Polygon(P), '#eef0f2', 'none', .1, 1); draw(a, box(X-hf, z0, X+fr, z1), 'w', INK, .3, 2); AR = '#8a96a1'
    for z in (z0, zg):
        draw(a, box(X+fr, z, X+hf, z+12), AR, INK, .3, 3); draw(a, box(X+fr+1.2, z+.6, X+hf-.1, z+11.4), 'w', INK, .2, 4); draw(a, box(X+hf-.1, z+.6, X+hf+.1, z+11.4), RED, RED, .1, 5); zc = z+6.; xc = X+8.6
        for e in (1, -1): draw(a, box(xc-2.25, zc+min(e*2.6, e*4.4), xc+2.25, zc+max(e*2.6, e*4.4)), CF, INK, .2, 6); draw(a, box(xc-.35, zc+min(e*.8, e*2.6), xc+.35, zc+max(e*.8, e*2.6)), '#cfd6dc', INK, .1, 6)
        draw(a, box(xc-3.9, zc-.6, xc+4.6, zc+.6), '#9aa7b2', INK, .2, 7); [draw(a, box(X+q, zc-5.4, X+q+.6, zc+5.4), '#e39a4d', INK, .15, 5.5) for q in (5., 12.6)]
        label(a, X+hf+2.6, zc-4, 'FW1', 2.2, '#a55a12', 9); line(a, [(X+hf+1.2, zc-4), (X+13., zc-4)], '#a55a12', .2, 9); label(a, xc, zc+3.5, '300 t', 2., 'w', 9, box_=False); label(a, X+hf+2.6, zc, 'opens\nto space', 2.2, RED, 9)
    for z in (zg, zt): draw(a, box(X-hf, z-.3, X-9, z), '#7a8b99', INK, .1, 3); draw(a, box(X-.0, z-.3, X+fr, z), '#7a8b99', INK, .1, 3)
    [label(a, *q) for q in ((X-4.5, -30, 'Hall, nobody inside\nwhile it is charged', 2.6, SOFT, 9), (X+fr+.6, -11, 'AP1', 2.4, INK, 9), (X, 1.4, 'shell of the nacelle', 2.4, SOFT, 9))]
    dim(a, (X-hf, z0), (X+hf, z0), -4.5, 7); dim(a, (X-hf-1.2, z0), (X-hf-1.2, z1), 0, 7); dim(a, (X+fr, zg+6), (X+fr+1.2, zg+6), 3.4, 7)
    b = s.view(375, 392, 260, 160, y0-6, -(X+hf+7), 250); T = lambda x, y: (y, -x); BX = lambda xa, ya, xb, yb: box(min(ya, yb), -max(xa, xb), max(ya, yb), -min(xa, xb)); s.t(377, 555, 'B  Plan at -30, bow to the right, outboard below, 1:250', 10, w='bold'); draw(b, BX(X-hf, y0, X+hf, y1), 'w', INK, .4, 1); draw(b, BX(X+fr, y0, X+hf, y1), AR, INK, .3, 2)
    for i, yc in enumerate(N['bays']):
        draw(b, BX(X+fr+1.2, yc-N['bay'], X+hf-.1, yc+N['bay']), 'w', INK, .2, 3); draw(b, BX(X+hf-.1, yc-N['bay'], X+hf+.2, yc+N['bay']), RED, RED, .1, 4); draw(b, BX(X+6.35, yc-4.4, X+10.85, yc+4.4), CF, INK, .2, 5); label(b, *T(X+8.6, yc), str(i+1), 2.6, 'w', 9, box_=False)
    for i in (0, 2): draw(b, BX(X+4.4, N['bays'][i]-1, X+5.0, N['bays'][i+1]+1), '#e39a4d', INK, .15, 4.5)
    label(b, *T(X-5, -125), 'Hall', 2.8, SOFT, 9); label(b, *T(X+hf+3.6, -125), 'Wheels 1 and 2, 3 and 4 turn against each other, each pair on one frame FW1', 2.2, '#a55a12', 9); dim(b, T(X-hf, y0), T(X-hf, y1), 3, 7); dim(b, T(X+hf, N['bays'][0]), T(X+hf, N['bays'][1]), -7.5, 7); s.bar(40, 256, 200); s.bow(560, 384)
    y = s.table(24, 238, [('Mark', 14, 'l'), ('Part', 52, 'l'), ('Size', 104, 'l')], [('Wheel', f'8 a side', f'ring of carbon fibre, radius {W.ri} to {W.ro} m, {W.hw} m wide, {W.OM*30/math.pi:,.0f} turns a minute'), ('FW1', 'Frame of two wheels', 'both bearings of both wheels, tied across the two bays; not sized yet'), ('AP1', 'Armour round each bay', 'S690QL, 1.2 m in all, in layers'), ('Panel', 'Outboard end of each bay', 'opens to space by itself; holds the cabin pressure before')], 6.6, head='Parts')
    SB.CH_(24, 188, s, mine(('Flywheel', 'Bearing', 'Armour', 'Nacelle'))); SB.working(s, 330, 372, ['17'], 150)
    s.notes(['#What this is', 'Sixteen flywheels hold the energy for one jump, 2.3 TJ. They stand in the noses of the nacelles, far from the hydrogen.', '#For the owner', f'The armour weighs {round(W.MA_, -2):,.0f} t a side, {W.MA_/2400:.0f} times the wheels. {W.tm:.1f} m of steel is the least, with nothing to spare. More, smaller wheels do not help: thinner armour, but more bays. A decision for the owner.', '#Compared with the 3D model', 'Same places and sizes. The model shows a wheel as one ring; it has to be several rims.', '#Assumed', '300 t and 145 GJ a wheel, 60 s to empty, fibre that breaks at 3,500 MPa.', '#Not covered', 'The hot gas and the push of a burst wheel, what the next bay feels, frame FW1, vacuum in the bays, the pylons of the nacelles.']); s.save(pdf)
