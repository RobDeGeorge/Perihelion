"""What carries the turbine generators beside the reactor (S-144) and their radiator on the housing (S-145). Same rules as struct_big.py.   run: python struct_gen.py"""
import math, struct_big as B, struct_calc as Q
from struct_big import head, say, check, box, CHECKS
from struct_calc import E, FH, FD, _H
N0 = len(CHECKS); G = 9.81; YC = -344.
# ---- cells, solids of cad/equipment (generator_cell_place.csv, commit 79129f9 of the 3D CAD set). A1 as (x0, y0, x1, y1); the others are turned about the core
CELL = dict(A1=(18.15, -351.30, 24.30, -336.70), A2=(-7.30, -325.85, 7.30, -319.70), B1=(-24.30, -351.30, -18.15, -336.70), B2=(-7.30, -368.30, 7.30, -362.15)); ZF, ZROOF, ZHOOD = -32., -27.90, -25.26
RAIL = dict(A1=((17.88, -336.70, 17.88, -351.30), (30.15, -337.00, 30.15, -349.80)), B1=((-17.88, -351.30, -17.88, -336.70), (-30.15, -351.00, -30.15, -338.20)), B2=((7.30, -361.88, -7.30, -361.88), (7.00, -374.15, -5.80, -374.15)))
SET_T, CELL_T, PK, DLF, UP, WHEEL, LIFT = 70., 60., 46., 1.8, 5370., 135., 30.         # t, t, kPa in the cell with both ends open, factor for the sudden load, kN up at the walls with that factor, kN a wheel, t
LX, LY = 5.85, 14.30; PER = 2*(6.15+14.6); AR = 6.15*14.6
head('19  Turbine generators beside the reactor (S-144)')
say(f'Each set weighs {SET_T:.0f} t, its cell with roof and hood {CELL_T:.0f} t: {(SET_T+CELL_T)*G/AR:.1f} kPa over the area of the cell, 20 kPa under the set. The floor of the hall and the columns CC4 are taken for 25 kPa of machines (S-133), so they carry it.')
class I:
    def __init__(s, h, _, tw, bf, tf): s.h, s.tw, s.bf, s.tf = h, tw, bf, tf; s.I = (bf*h**3-(bf-tw)*(h-2*tf)**3)/12; s.Z = s.I/(h/2); s.Av = (h-2*tf)*tw; s.A = 2*bf*tf+s.Av; s.kg = s.A*Q.RHO/1e6
FB, FG = I(800, 0, 14, 300, 30), I(1200, 0, 20, 500, 40); SPB, SPAN = 2.5, 10.
def beam(L, loads, pts, n=2000):
    """simply supported: loads (q kN/m, a, b), points (P, a); greatest moment and shear"""
    RA = sum(q*(b-a)*(L-(a+b)/2) for q, a, b in loads)/L+sum(P*(L-a) for P, a in pts)/L; M = V = 0
    for i in range(n+1):
        x = L*i/n; m = RA*x-sum(q*max(0, min(x, b)-a)*(x-(a+min(x, b))/2) for q, a, b in loads if x > a)-sum(P*(x-a) for P, a in pts if x > a); v = RA-sum(q*max(0, min(x, b)-a) for q, a, b in loads if x > a)-sum(P for P, a in pts if x > a); M = max(M, abs(m)); V = max(V, abs(v))
    RB = sum(q*(b-a) for q, a, b in loads)+sum(P for P, a in pts)-RA; return M, V, RA, RB
A0 = 18.15-15.; A1 = A0+6.15; wn = 1.35*6*SPB
M1, V1, *_ = beam(SPAN, [(wn+1.5*5*SPB, 0, SPAN), (1.35*25*SPB, 0, SPAN)], []); check('Floor beam FB1', 'day by day, 25 kPa, 10 m, every 2.50 m', M1*1e6/FB.Z, FD, 'MPa')
QP = PK*DLF; up = UP/PER*SPB; M2, V2, R2, R2b = beam(SPAN, [(6*SPB, 0, SPAN), ((20+QP)*SPB, A0+.15, A1-.15)], [(CELL_T*G/PER*SPB-up, A0), (CELL_T*G/PER*SPB-up, A1)])
check('Floor beam FB1', f'gas duct burst, {PK:.0f} kPa x {DLF} down inside the cell', M2*1e6/FB.Z, FD, 'MPa'); check('Floor beam FB1', 'shear, same case', V2*1e3/FB.Av, FD/math.sqrt(3), 'MPa')
P3 = max(R2, R2b); M3 = P3*5+(1.35*31+7.5)*SPAN/2*SPAN**2/8; check('Floor girder FG1', 'from column to column, burst, and the bay beside it', M3*1e6/FG.Z, FD, 'MPa')      # three beams at 2.50 m on one side, the full floor on the other
NCB = 4935+P3*4; A_, T_, PC = box(500, 25, 12.); check('CC4 column beside a cell', 'full floor and a burst together', NCB, PC, 'kN')
NB = int(PER/.6); check('Anchors of the cell walls', f'{NB} bolts M24, 8.8, every 0.60 m, {UP/1e3:.1f} MN in all', UP/NB, 203., 'kN')
RB_ = I(400, 0, 14, 300, 24); check('Rail beam FR1', f'two wheels of {WHEEL:.0f} kN, x 1.5, over 2.50 m', 1.5*WHEEL*2.5/4*1e6/RB_.Z*1.15, FD, 'MPa')
say(f'A broken gas duct fills the cell to {PK:.0f} kPa for a moment (3D CAD set, worst case). It comes so fast that the steel moves {DLF} times as far as at rest. The roof pulls up on the walls while the floor is pushed down: {UP/1e3:.1f} MN on {PER:.1f} m of wall, taken by {NB} bolts into the floor beams. The columns feel no pull. The beams FB1, 0.80 m deep, stand every 2.50 m under a cell and carry both at once: {M2:,.0f} kNm.')
say(f'The girders FG1 run from column to column, 10 m. Between floor (-32) and roof of the cistern (-36) are 4 m, so 1.20 m of depth has room. The oxygen lines LO-31 no longer run there. All other beams of the hall floor are still open.')
say(f'The lifting frame of {LIFT:.0f} t for A1, B1 and B2 runs on the cell wall and on a rail 6 m in front of the cell. Two wheels of {WHEEL:.0f} kN are too much for the plate, so a beam FR1 lies under the rail, on the floor beams. A2 is served by the hall crane.')
say('To set a part down, the strip in front of the cell must be free. Today the pipes of the cell cross it. They have to run along the outer wall of the cell to one end, at most 6.5 m over the floor, and leave there: aft end for A1, bow end for B1, port end for B2. No rail or crane higher up helps, a steam main of the big turbines lies over A1 and B1 at -14 to -12.')
# ---- radiator
Y0, Y1, NP, Z0, Z1 = -428., -284., 15, 94., 148.; W_ = (Y1-Y0)/NP; YM = [Y0+3*W_*i for i in range(6)]; ZS, XS, ZX = 122., 16., 84.; KGM = 62.; FRM = 519.
head('20  Radiator of the generators (S-145)')
MB = KGM*3*W_*(Z1-Z0)/1e3; D, C, T = 1000., 700., 20.; Ix = (C*D**3-(C-2*T)*(D-2*T)**3)/12; Iy = (D*C**3-(D-2*T)*(C-2*T)**3)/12; Zx, Zy = Ix/(D/2), Iy/(C/2)
q = KGM*3*W_*1.0/1e3; Lt = Z1-ZS; ML = 1.5*q*Lt**2/2; say(f'Fifteen panels, {W_-.35:.2f} x {Z1-Z0:.0f} m, stand between six masts, box 1,000 x 700 x 20, and slide in grooves of the masts. The 3D CAD set gives {KGM:.0f} kg/m² with tubes, tiles and sodium: {MB:.0f} t for each bay between two masts. Masts, stays, headers and 25 girts 280 x 300 inside the panels weigh {FRM:.0f} t more.')
check('Mast RM1, across the ship', f'{Lt:.0f} m free above the stays, 1.0 m/s² x 1.5', ML*1e6/Zx, FD, 'MPa'); dl = q*(Lt*1e3)**4/(8*E*Ix); say(f'At 1.0 m/s² across the ship the top moves {dl:.0f} mm.')
H = 1.5*q*(Z1-Z0)*((Z1+Z0)/2-92)/(ZS-92); LS = math.hypot(XS-.4, ZS-ZX); NS = H/((XS-.4)/LS)/1.; ts = 14.; da = 640.; A = math.pi*(da**2-(da-2*ts)**2)/4; r = math.sqrt(da**2+(da-2*ts)**2)/4; lam = LS*1e3/r/math.pi*math.sqrt(FD/E); ph = .5*(1+.21*(lam-.2)+lam**2); NR = A*FD/1e3/(ph+math.sqrt(ph**2-lam**2))
check('Stay RS1, tube 640 x 14', f'pressed, {LS:.0f} m long, one stay takes all', NS, NR, 'kN')
ME = 1.5*MB*.5*((Z1+Z0)/2-92); check('Mast RM1, along the ship', 'thrust 0.5 m/s² x 1.5, every mast on its own', ME*1e6/Zy, FD, 'MPa')
NM = 1.35*(MB+FRM/6)*G; Lw = .7+2*3.7; check('Wall under the masts, x 0', f'mast foot spread over {Lw:.1f} m, with the floors of 5 decks', NM/Lw+451, 1114., 'kN/m')
say(f'A mast brings {NM:,.0f} kN down on the centre line. A wall between rooms stands there on every deck from +80 to +64 (x 0, plans of decks 3 to 7), a bulkhead LB1. The foot spreads over {Lw:.1f} m of it in the first storey. Below +64 nothing is designed yet. The feet of the stays, x 16 at +84, do not stand over a wall everywhere: the corridors lean in towards the bow. Each needs a stiff cross beam in the roof, from the corridor wall to the hull, not designed: {NS*(ZS-ZX)/LS:,.0f} kN down or up.')
say('Not checked: swinging of the wall of panels, a hit by grit, and the joints. A panel grows 245 mm when hot. It stands on its foot and grows upwards: top at 147.63 cold, 147.88 hot. Each panel has a bellows of 62 mm to the headers.')
MYG = CHECKS[N0:]; bad = [c for c in MYG if c[2] > c[3]]
if __name__ == '__main__':
    for l in B.LINES[next(i for i, l in enumerate(B.LINES) if l.startswith('#19')):]: print(l)
    for a, b, d, c, u in MYG: print(f'{a:32s} {b:62s} {d:9.0f} {c:9.0f} {u:5s} {d/c:5.2f}', '<<<' if d > c else '')
