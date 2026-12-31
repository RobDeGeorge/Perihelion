"""Joints of the outer board on the steel of the lead loops (microporous board between the steel shell and the jacket): how the panels are cut, what fills the joints, what holds them, and what the joints cost in heat.
Draws one piece of it flat, 2.4 x 2.0 m, as a detail: step/lead_board_joint_detail.step. First order, values of the materials from memory: for the maker of the board.
usage: python lead_board_joints.py"""
import csv, math, os
from kit import *
import lead_exchangers as X
HERE = os.path.dirname(os.path.abspath(__file__)); pi = math.pi; BAD = []
KB, KF = .034, .09                                                              # W/mK: board; fibre strip pressed into a joint, at about 600 K
AS, AB = 12.5e-6, 2.0e-6; TS, TJ = 700., 330.                                   # growth of the steel and of the board per K; steel under the board, jacket
FIB = 'ceramic fibre, strip pressed into the joint'; MAT[FIB] = (128., (.95, .55, .15))
PW, PH = 1.2, 1.0; G0, F0 = .012, .025                                          # panel; joint when cold, strip before it is pressed in
def check(n, v, ok): print(f"   {'ok  ' if ok else 'FAIL'} {n} {v}"); ok or BAD.append(n)
def main():
    rows = []; ds = AS*(TS-293.); db = AB*((TS+TJ)/2-293.); gw, gh = G0+PW*(ds-db), G0+PH*(ds-db)
    print(f'   steel grows {ds*100:.2f} %, board {db*100:.2f} %: a joint of {G0*1e3:.0f} mm cold is {gw*1e3:.1f} mm wide hot between two panels of a ring, {gh*1e3:.1f} mm between two rings')
    check('strip stays pressed in the hot joint', f'{F0*1e3:.0f} mm of fibre in {gw*1e3:.1f} mm: pressed to {gw/F0*100:.0f} % of its thickness (must stay under 80 %)', gw/F0 < .8)
    f = gw/PW+gh/PH
    for nm, r0, r1, L in (('exchanger', X.RV[3], X.RV[4], 24.6), ('lead pipe', X.RP[3], X.RP[4], 40.), ('column', X.RC[3], X.RC[4], 41.4), ('column, wide top', X.RT[3], X.RT[4], 4.)):
        t = r1-r0; one = (1-f)*KB/t+f*KF/t; two = (1-f)**2/(t/KB)+2*f*(1-f)/(t/2/KB+t/2/KF)+f*f/(t/KF); no = KB/t; n = math.ceil(2*pi*(r0+t/2)/PW); m = X.MAT[X.MP][0]*t/2*PW*PH; grow = 2*pi*r0*ds
        rows.append([nm, f'{t*1e3:.0f}', 2, f'{t/2*1e3:.0f}', n, f'{m:.0f}', f'{(one/no-1)*100:.1f}', f'{(two/no-1)*100:.1f}', f'{grow*1e3:.0f}', math.ceil(grow/.020)])
        print(f'   {nm}: board {t*1e3:.0f} mm in two layers; {n} panels in a ring, {m:.0f} kg each; joints cost {(one/no-1)*100:.1f} % more heat if they went straight through, {(two/no-1)*100:.1f} % with the two layers set half a panel apart; the ring grows {grow*1e3:.0f} mm round')
    t = X.RV[4]-X.RV[3]; hot = (1/(t/2/KB+t/2/KF))/(KB/t); check('no straight way for the heat', f'over a joint of the outer layer {hot:.2f} times the heat of the plain board; straight through both layers it would be {KF/KB:.1f} times', hot < 1.6)
    check('a panel can be carried by two', f'{X.MAT[X.MP][0]*(X.RC[4]-X.RC[3])/2*PW*PH:.0f} kg the heaviest', X.MAT[X.MP][0]*(X.RC[4]-X.RC[3])/2*PW*PH <= 75)
    Fb = 2000.; check('bands', f'steel 304, 50 x 1.5, two round each ring of each layer, {Fb/1e3:.0f} kN each: {Fb/75:.0f} MPa; buckles with disc springs take 20 mm each, so 4 in a band of an exchanger; no studs through the board (four of 10 mm in a panel would carry 15 % more heat)', Fb/75 < 150)
    print('   OPEN: the jacket outside is drawn as one welded wall of 30 mm; how it opens to reach the panels is not drawn. The heat of the hall with these joints: about 3 % over the 180 kW a side of lead_insulation.py')
    with open(f'{HERE}/lead_board_joints.csv', 'w', newline='') as fcsv: c = csv.writer(fcsv); c.writerow(['part', 'board mm', 'layers', 'mm each', 'panels in a ring', 'kg a panel', '% more heat, joints straight through', '% more heat, layers half a panel apart', 'ring grows mm round', 'spring buckles in a band']); c.writerows(rows)
    # the detail, flat: x along the ring, y up, z outwards from the steel
    W, H = 2.4, 2.0; t = (X.RV[4]-X.RV[3])/2; A = [Part('steel of the shell, 80 mm', box((0, 0, -.08), (W, H, 0)), 'steel S355', None, (.55, .58, .62))]; g = G0
    def layer(z0, ox, oy):
        P, Fv, Fh = [], [], []; xs = [v for v in [ox+i*PW for i in range(-1, 4)] if -PW < v < W]; ys = [v for v in [oy+j*PH for j in range(-1, 4)] if -PH < v < H]
        for x in xs:
            for y in ys:
                a, b = (max(x+g/2, 0), max(y+g/2, 0)), (min(x+PW-g/2, W), min(y+PH-g/2, H))
                if b[0]-a[0] > .02 and b[1]-a[1] > .02: P.append(box((a[0], a[1], z0), (b[0], b[1], z0+t)))
            0 < x < W and Fv.append(box((x-g/2, 0, z0), (x+g/2, H, z0+t)))
        for y in ys: 0 < y < H and Fh.extend(box((a, y-g/2, z0), (b, y+g/2, z0+t)) for a, b in zip([0]+[x+g/2 for x in xs if 0 < x < W], [x-g/2 for x in xs if 0 < x < W]+[W]) if b-a > .01)
        return P, Fv+Fh
    for i, (z0, ox, oy) in enumerate(((0.0005, 0., 0.), (t+.004, PW/2, PH/2))):
        P, Fl = layer(z0, ox, oy); nm = ('inner', 'outer')[i]; A.append(Part(f'{nm} layer of board, panels 1.2 x 1.0 m', compound(P), X.MP, None, ((.93, .90, .80), (.86, .82, .70))[i])); A.append(Part(f'{nm} layer, strips of fibre in the joints', compound(Fl), FIB, None, (.95, .55, .15)))
        zb = z0+t; B = [box((0, y, zb), (W, y+.05, zb+.0015)) for y in (.25, .75, 1.25, 1.75)]; K = [box((x, y-.01, zb+.0015), (x+.12, y+.06, zb+.0035)) for y in (.25, .75, 1.25, 1.75) for x in (.9,)]; A.append(Part(f'{nm} layer, bands 50 x 1.5 with a spring buckle', compound(B+K), 'steel 304L', None, (.30, .45, .75)))
    schedule('lead_board_joint_detail', A)
    if not os.environ.get('NOSTEP'): print(write('lead_board_joint_detail', A))
    print('failed:', BAD or 'none')
if __name__ == '__main__': main()
