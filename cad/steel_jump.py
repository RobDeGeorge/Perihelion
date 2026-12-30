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
    g = W.FR_; y = s.table(24, 238, [('Mark', 14, 'l'), ('Part', 58, 'l'), ('Size, mm', 92, 'l'), ('Steel', 22, 'l')], [('SD1', 'Two saddles under the ring', 'three boxes 9,100 x 1,600 x 40 each, foot 12.4 x 8.8 m', 'S690QL'), ('AR1', 'Four arms to the side walls', 'box 1,000 x 700 x 40', 'S690QL'), ('TU1', 'Box of the main corridor', f'{2*tx:.1f} x {tb-ta:.1f} m, plate 25', 'S690QL'), ('TU2', 'Frames of that box, every 1.6 m', f'{g.h:.0f} deep, web {g.tw}, flanges {g.bf} x {g.tf}', 'S690QL'), ('TU3', 'Four legs under it', 'box 900 x 20', 'S690QL'), ('SW3', 'Side walls, x 38 to 42', 'two plates 25, ribs every 0.80 m, webs 16 every 3.2 m', 'S690QL'), ('Refuges', 'Four holes in the inner plate of SW3', '6.20 x 2.50 m, bars 2 x 80 x 650 a side, webs beside 25', 'S690QL'), ('CR1', 'Two crane girders, proposed', '4,000 deep, 900 wide, plate 40', 'S690QL'), ('Holes', 'Frames y -190 and -196, side B cables', '300 x 300, x -1.5, edge ring 80 x 15; round 100, x -1.9; z -1.0, tight', 'S690QL')], 6.6, head='Parts')
    SB.CH_(24, 150, s, mine(('Saddle', 'Arm', 'Bands', 'Tube', 'Side', 'Refuge', 'Crane'))); SB.working(s, 330, 296, ['16'], 150)
    s.notes(['#What this is', 'The ring stands round the only corridor between bow and stern. The corridor goes through it in a box of its own and touches nothing.', '#For the owner', f'The ring at {W.MR:,.0f} t holds the field only with bands of carbon fibre. Steel would need {W.MVS:,.0f} t.', 'The field reaches people far outside the hall during the jump. A second winding against it is proposed.', 'Two gates shut the corridor for the 40 minutes of charging. Then there is no way between bow and stern.', '#Compared with the 3D model', 'The saddles, arms, legs and the box are where the model has them; its arms are thicker, 2.0 x 1.4 m. The clamps on the saddles have to sit inside the boxes, x 9.5 to 18.5. The model has a crane that is too light, and two leads in one duct.', '#Assumed', 'All weights, 0.5 m/s² in any direction, 1,500 MPa in the fibre.', '#Not covered', 'What carries the saddles below -36, floor and roof of the hall, forces between ring and hoops, a coil that loses its cold, shaking.']); s.save(pdf)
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
def bow_wall(pdf):
    import struct_out as T; O = H.OXY; hx = O['hx']; yw, d1 = T.YW, T.OW1.h/1e3; MG = '#b0219a'; (sx0, sx1), (sy0, sy1) = T.SHX, T.SHY; FR = T.frames()
    s = Sheet('S-143', 'Bow wall of the oxygen rooms, stairs P', '250, 75', 'Lower room -36 to -4, upper room +8 to +36', where=(-36, box(-hx, -300, hx, -269)))
    a = s.view(24, 262, 316, 290, -39.5, -36.25, 250); s.t(26, 555, 'A  Bow wall seen from the bow side, port to the right, 1:250', 10, w='bold'); X = lambda x: -x
    for z0, z1 in (O['low'], O['up']):
        draw(a, box(-hx, z0, hx, z1), '#f1f2f4', INK, .5, 1); [line(a, [(-hx, z), (hx, z)], SOFT, .05, 2) for z in np.arange(z0+.6, z1, .6)]
        for x, k in FR: w = (T.OW1 if k == 'OW1' else T.OW2).bf/2e3; draw(a, box(X(x)-w, z0, X(x)+w, z1), STL if k == 'OW1' else '#5f93bd', BLUE, .1, 4)
    for z0, z1 in T.DOORS:
        draw(a, box(X(T.DX[1]), z0, X(T.DX[0]), z1), 'w', MG, .5, 6); [draw(a, box(X(T.GX[1])+.33, z-.15, X(T.GX[0])-.33, z+.15), '#e39a4d', INK, .1, 5) for z in (z0-.2, z1+.2)]
        label(a, X(4.2), (z0+z1)/2, 'door', 2.2, MG, 9)
    [label(a, *q) for q in ((X(-20), 20, 'Upper room, frames OW1 every 1.6 m', 2.6, BLUE, 9), (X(-20), -18, 'Lower room, frames OW1 every 1.6 m', 2.6, BLUE, 9), (X(12.4), 18, 'OW2', 2.4, INK, 9), (X(12.4), -20, 'OW2', 2.4, INK, 9), (X(4.2), 14, 'OH1', 2.2, '#a55a12', 9), (0, 2, 'between the rooms: jump leads and pipes, not on this sheet', 2.4, SOFT, 9))]
    dim(a, (X(hx)+1.5, O['low'][0]), (X(hx)+1.5, O['low'][1]), 0, 7); dim(a, (X(hx)+1.5, O['up'][0]), (X(hx)+1.5, O['up'][1]), 0, 7)
    c = s.view(352, 262, 142, 290, -301., -36.25, 250); s.t(354, 555, 'B  Section at x 8.3, bow to the right, 1:250', 10, w='bold')
    for z0, z1 in (O['low'], O['up']):
        draw(c, box(-300, z0, -278, z1), '#eef4fa', INK, .4, 1); draw(c, box(-278, z0, yw, z1), '#59656f', INK, .1, 4); draw(c, box(yw, z0, yw+d1, z1), STL, BLUE, .2, 3); label(c, -289, (z0+z1)/2, 'Upper oxygen\nroom' if z0 > 0 else 'Lower oxygen\nroom', 2.4, SOFT, 9)
    draw(c, box(sy0-.3, -36, sy1+.3, 0), '#f7e4f4', MG, .3, 3); [line(c, [(sy0, z), (sy1, z)], MG, .2, 4) for z in range(-32, 0, 4)]; line(c, [(sy0-.3, 0), (sy0-.3, 36)], SOFT, .2, 3); line(c, [(sy1+.3, 0), (sy1+.3, 36)], SOFT, .2, 3)
    for z0, z1 in T.DOORS: draw(c, box(-278.1, z0, yw+d1+.1, z1), 'w', MG, .3, 6)
    label(c, (sy0+sy1)/2, -10, 'new\nshaft', 2.2, MG, 9); label(c, (sy0+sy1)/2, 14, 'stairs P,\nas now', 2., SOFT, 9); label(c, -268.4, 1.6, 'deck 23', 2., INK, 9)
    b = s.view(505, 392, 150, 160, 5.2, -278.9, 75); s.t(505, 555, 'C  Plan at a door, bow up, 1:75', 10, w='bold'); draw(b, box(5.3, -278, 12.8, yw+.015), '#59656f', INK, .1, 3)
    for x, k in FR:
        if 5.4 < x < 12.8: g = T.OW1 if k == 'OW1' else T.OW2; f, t, w = g.bf/2e3, g.tf/1e3, g.tw/2e3; [draw(b, q, BLUE, 'none', .1, 5) for q in (box(x-f, yw, x+f, yw+t), box(x-w, yw, x+w, yw+g.h/1e3), box(x-f, yw+g.h/1e3-t, x+f, yw+g.h/1e3))]; label(b, x, yw+g.h/1e3+.3, k, 2.2, BLUE, 9)
    draw(b, box(T.DX[0], -278.05, T.DX[1], yw+.05), 'w', MG, .3, 4)
    pw = unary_union([box(T.DX[0], yw, T.DX[1], sy1+1.9), box(T.DX[0], sy1+.3, sx1, sy1+1.9)]); sh = box(sx0, sy0, sx1, sy1); draw(b, unary_union([pw.buffer(.3, join_style=2), sh.buffer(.3, join_style=2)]).intersection(box(0, yw, 20, 0)).difference(unary_union([pw, sh])), '#e8b9e0', MG, .2, 4)
    for x in (sx0-.02, sx1-.21):
        for y in (sy0-.02, sy1-.21): draw(b, box(x, y, x+.23, y+.23).difference(box(x+.02 if x < sx0 else x, y+.02 if y < sy0 else y, x+.23 if x < sx0 else x+.21, y+.23 if y < sy0 else y+.21)), INK, 'none', .1, 6)
    label(b, 8.3, -272.6, 'way with\nlock', 2.4, MG, 9); label(b, 10.95, -271.9, 'shaft', 2.6, MG, 9); label(b, 10., -268.5, 'lobby', 2.4, MG, 9)
    dim(b, (T.GX[0], -277), (T.GX[1], -277), 0, 8); dim(b, (T.DX[0], -270.6), (T.DX[1], -270.6), 0, 7); dim(b, (sx0, -273.2), (sx1, -273.2), 0, 7); s.bar(40, 252, 250)
    G = lambda g: f'{g.h*1:,.0f} deep, web {g.tw}, flanges {g.bf} x {g.tf}'; L = lambda g: f'plate {g.tp}, web {g.hw} x {g.tw}, flange {g.bf} x {g.tf}'
    s.table(24, 238, [('Mark', 14, 'l'), ('Part', 62, 'l'), ('Size, mm', 88, 'l'), ('Steel', 22, 'l')], [('OW1', 'Frame of the wall, every 1.6 m', G(T.OW1), 'S690QL'), ('OW2', 'Frame beside the doors', G(T.OW2), 'S690QL'), ('SW4', 'Aft wall, y -304 to -300', 'two plates 25, ribs every 0.80 m, webs 16 every 3.2 m', 'S690QL'), ('SW5', 'Side walls, x 39 to 42', 'the same', 'S690QL'), ('OS1', 'Stiffener of the wall, every 0.60 m', L(T.OS1), 'S690QL'), ('OH1', 'Bar over and under a door', L(T.OH1), 'S690QL'), ('SS1', 'Stiffener of the shaft, every 0.60 m', L(T.SS1), 'S690QL'), ('Post', 'Corner posts of the shaft', 'angle 230 x 230 x 20', 'S690QL')], 6.6, head='Parts')
    SB.CH_(24, 160, s, T.MYC); SB.working(s, 330, 238, ['18'], 150)
    s.notes(['#What this is', 'The wall that holds the air between the oxygen rooms and the rooms in front of them, and the steel of the new way out to stairs P. Magenta is proposed.', '#For the owner', 'The frames are needed with or without the doors. The doors add little steel; the new shaft weighs about 110 t.', '#Compared with the 3D model', f'The model has a wall of 0.4 m and nothing behind it. The frames take {d1:.1f} m on the bow side, y {yw} to {yw+d1:.1f}. No pipe, duct or cable of the other sets runs there.', '#Assumed', f'{T.P:.0f} kPa on one side, nothing on the other. Frames stand free from floor to roof.', '#Not covered', 'Curved outer hull of the propellant halls, floors and roofs under this pull, joints, brackets that keep the frames upright, cold liquid that splashes on the steel above the basin.']); s.save(pdf)
