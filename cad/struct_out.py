"""Bow wall of the oxygen rooms and the new shaft of stairs P (S-143). Same rules as struct_big.py.   run: python struct_out.py"""
import math, struct_jump, struct_big as B, struct_calc as Q
from struct_big import head, say, check, LINES, CHECKS
from struct_calc import E, FH, PD, RHO, Deep, Sec, STEEL_HULL, _H
N0 = len(CHECKS); O = _H.OXY; P = PD*1e3; SP, GX = 1.6, (6.85, 9.75); LOW, UP = (O['low'][1]-O['low'][0], O['up'][1]-O['up'][0]); CL = GX[1]-GX[0]; TR = (CL+SP)/2
YW = -277.6; SHX, SHY = (9.65, 12.25), (-274.15, -269.60); DOORS = [(24., 26.5), (9.8, 12.3), (-34.6, -32.1)]; DX = (7.55, 9.05)
head('18  Bow wall of the oxygen rooms, stairs P (S-143)')
OW1, OW2 = Deep('OW1', 2400, 20, 600, 45), Deep('OW2', 2390, 25, 650, 50)
for g, tr, w in ((OW1, SP, f'every {SP} m'), (OW2, TR, 'both sides of the doors')):
    check(f'Wall frame {g.name}', f'{LOW:.0f} m high, {w}', P*tr*LOW**2/8*1e6/g.Z, g.fy, 'MPa'); check(f'Wall frame {g.name}', 'shear at floor and roof', P*tr*LOW/2*1e3/g.Av, g.fy/math.sqrt(3), 'MPa')
SAG = 5*P/1.5*SP*(LOW*1e3)**4/(384*E*OW1.I); check('Wall frame OW1', 'bends out at working pressure, span/300', SAG, LOW*1e3/300, 'mm')
FLT = P*LOW/2/10.; check('Floor and roof at the wall', 'pull in a 10 mm deck plate', FLT, 355., 'MPa')
OS1 = Sec('OS1', 600, 15, 250, 12, 160, 20, STEEL_HULL); check('Stiffener OS1 of the wall', f'{CL:.1f} m between the frames of the doors', P*.6*CL**2/8*1e6/OS1.Zf, OS1.fy, 'MPa'); check('Wall plate OP15', '15 mm, bending between stiffeners', PD*600**2/(2*15**2), FH, 'MPa')
qh = P*(2.5/2+.3); OH1 = Sec('OH1', 300, 15, 300, 16, 220, 30, STEEL_HULL); check('Bar OH1 over and under a door', f'{CL:.1f} m, takes half of the door', qh*CL**2/8*1e6/OH1.Zf, OH1.fy, 'MPa')
def frames():
    """[(x, mark)] of the frames, the same in both rooms"""
    o = [(x, 'OW2') for x in GX]
    x = GX[0]-SP
    while x > -O['hx']+.4: o.append((round(x, 2), 'OW1')); x -= SP
    x = GX[1]+SP
    while x < O['hx']-.4: o.append((round(x, 2), 'OW1')); x += SP
    return sorted(o)
NFR = 2*round(2*O['hx']/SP); TW = (OW1.kg*(LOW+UP)*NFR/2+2*O['hx']*(LOW+UP)*(15*RHO/1e3+OS1.kg/.6))/1e3
say(f'The bow wall of the two oxygen rooms had no calculation. It stands {LOW:.0f} m high in the lower room and {UP:.0f} m in the upper one, and behind it no deck is drawn that could hold it. If one side loses its air it has to hold {P:.0f} kPa alone. The 0.4 m of the 3D model are only the plate and its stiffeners. It needs frames OW1 behind it, on the bow side, every {SP} m, {OW1.h/1e3:.1f} m deep, from floor to roof: {P*SP*LOW**2/8:,.0f} kNm each. They bend out {SAG:.0f} mm at working pressure.')
say(f'Each frame hands {P*SP*LOW/2:,.0f} kN to the floor and as much to the roof. These pull like a belt between the bow wall and the aft wall. Plate and frames of both rooms weigh about {round(TW, -1):,.0f} t.')
def dw(m, d): return m/d*1e3/25/1e3          # MPa in the 25 mm plates of a double wall, m in kNm per metre, d between the plates in m
MA2, BP, HP = P*LOW**2/8, _H.PROP['outer'][1][0]-_H.PROP['x0'], _H.PROP['top']-_H.PROP['floor']; MP2 = .0946*P*BP**2
check('Double wall aft, SW4', f'oxygen rooms, {LOW:.0f} m high, plates 3.9 m apart', dw(MA2, 3.9), FH, 'MPa'); check('Double wall at the side, SW5', f'{LOW:.0f} m between floors, plates 2.9 m apart', dw(MA2, 2.9), FH, 'MPa'); check('Double wall aft, SW4', f'propellant hall, {BP:.1f} x {HP:.0f} m', dw(MP2, 3.9), FH, 'MPa')
check('Webs WB1 in SW5', 'shear at a floor, plate 16 every 3.2 m', P*LOW/2*3.2*1e3/(2900*16), FH/math.sqrt(3), 'MPa'); check('Webs WB1 in SW4 at the lead', 'hole of 1.0 m, z -4 to +8', P*6*3.2*1e3/((3900-1000)*16), FH/math.sqrt(3), 'MPa')
say(f'The other walls have room for a double wall like SW2, two plates of 25 mm with ribs, joined by webs WB1, plate 16, every 3.2 m upright and every 4.0 m level, and need no frames. Aft, SW4 between y -304 and -300; to the propellant halls, SW5 between x 39 and 42, held by floors and roofs of the oxygen rooms at -36, -4, +8 and +36. The jump lead runs along inside SW4 at z -2 to +3.6 through a hole of 1.0 m in each web, with a ring round it; nothing else may run along inside. Near the hull the webs stand at x ±77.0 and ±80.2; the hydrogen line LH-31 (hole 1.1 m, x ±79.0) and the gas GH-32 (0.2 m, x ±77.6), z -30, pass between them, 25 mm plate doubled round the holes. Both walls have to stay free of rooms, and every pipe through them needs a sleeve that ties the two plates.')
say(f'Doors to stairs P: three holes 1.50 x 2.50 m between x {DX[0]} and {DX[1]}. Two frames OW2 stand beside them at x {GX[0]} and {GX[1]}, {CL:.1f} m apart, so that the passage of 1.50 m with its walls of 0.30 m fits between them. No frame is cut. Bars OH1 over and under each door take half of the push on it. The door leaf itself has to hold {P:.0f} kPa from either side, {P*1.5*2.5:.0f} kN in all.')
SS1 = Sec('SS1', 600, 10, 220, 10, 140, 20, STEEL_HULL); sl = SHY[1]-SHY[0]; check('Shaft wall, stiffener SS1', f'{sl:.2f} m, shaft full, rooms round it empty', P*.6*sl**2/8*1e6/SS1.Zf, SS1.fy, 'MPa'); check('Shaft wall, plate 10', 'bending between stiffeners', PD*600**2/(2*10**2), FH, 'MPa')
PER = 2*(SHX[1]-SHX[0]+sl); AR = (SHX[1]-SHX[0])*sl; HS = 36.; GS = (PER*HS*(10*RHO/1e3+SS1.kg/.6)/1e3+HS*1.)*9.81; NS = 1.35*GS+1.5*5*AR*HS/4; CP = SS1.A*0+4*230*20*2; check('Corner posts of the shaft', 'four angles 230 x 230 x 20, all the weight', NS*1e3/CP, FH*.6, 'MPa'); AF = (.5*Q.RHO*0+1.35*GS/9.81*.5)
say(f'New shaft from the floor at -36 up to deck 23, {SHX[1]-SHX[0]:.2f} x {sl:.2f} m clear, walls 0.30 m: plate 10 mm, lying stiffeners SS1 every 0.60 m, {SS1.h:.0f} mm in all, and lining. It is the safe place, so it must hold its air when everything round it is empty. It weighs {GS/9.81:.0f} t; with people on all {HS/4:.0f} landings {NS:,.0f} kN stand on four corner posts at -36. It leans on deck 23 for {AF:.0f} kN sideways.')
say('Deck 23: five beams DB1 end 0.10 to 0.15 m inside the new shaft wall. They are cut back to the wall and stand on a bracket at a stiffener; none crosses the shaft.')
MYC = CHECKS[N0:]
if __name__ == '__main__':
    print('\n'.join(LINES[next(i for i, l in enumerate(LINES) if l.startswith('#18')):])); [print(f'{a:36s} {b:46s} {d:10.0f} {c:10.0f} {u:6s} {d/c:5.2f}', '<<<' if d > c else '') for a, b, d, c, u in MYC]
