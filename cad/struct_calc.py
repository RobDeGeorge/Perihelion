"""Structural sizes and the sums behind them. Everything is a first-order hand calculation, written out so that it can be checked line by line on sheet S-002.
Units: N, mm, MPa inside; kN, m, kPa in the texts. Design pressure 152 kPa = 1.5 x working; material factor 1.10 for the hull, 1.00 for decks.   run: python struct_calc.py"""
import math
from basis import *
P, PD = P_IN/1000, P_DESIGN/1000                       # MPa: working, design
FH, FD = STEEL_HULL['fy']/STEEL_HULL['gamma'], STEEL_DECK['fy']/STEEL_DECK['gamma']; E, NU, RHO = 210e3, .3, 7850.
S, L = FRAME*1000, PITCH*1000                          # frame spacing, deck height
G_FLOOR = [('Deck plate 10 mm', .77), ('Beams and stiffeners', .45), ('Finish and field plates', .60), ('Services and ceiling', .60), ('Light partitions', .60)]; G_K = round(sum(q for _, q in G_FLOOR), 2)
LINES, CHECKS = [], []                                 # the written calculation; (member, what, demand, capacity, unit)
def head(m): LINES.append('#'+m)
def say(m): LINES.append(m)
def check(who, what, dem, cap, unit): CHECKS.append((who, what, dem, cap, unit)); return dem/cap
class Sec:
    """stiffener or beam on a plate: plate width bp x tp, web hw x tw, flange bf x tf"""
    def __init__(s, name, bp, tp, hw, tw, bf, tf, steel):
        s.name, s.bp, s.tp, s.hw, s.tw, s.bf, s.tf, s.steel = name, bp, tp, hw, tw, bf, tf, steel; q = [(bp*tp, tp/2, bp*tp**3/12), (hw*tw, tp+hw/2, tw*hw**3/12), (bf*tf, tp+hw+tf/2, bf*tf**3/12)]
        s.A = sum(a for a, _, _ in q); s.c = sum(a*y for a, y, _ in q)/s.A; s.I = sum(i+a*(y-s.c)**2 for a, y, i in q); s.h = tp+hw+tf; s.Zf, s.Zp = s.I/(s.h-s.c), s.I/s.c; s.Av = hw*tw; s.kg = (hw*tw+bf*tf)*RHO/1e6; t = max(tp if steel is STEEL_HULL else 0, tw, tf); s.fy = (650. if steel is STEEL_HULL and t > 50 else 345. if steel is STEEL_DECK and t > 16 else steel['fy'])/steel['gamma']      # EN 10025: thicker plate yields earlier
        eps = math.sqrt(235/steel['fy']); assert hw/tw <= 124*eps*1.0 and (bf-tw)/2/tf <= 14*eps, (name, 'plate parts too slender', hw/tw, 124*eps, (bf-tw)/2/tf, 14*eps)
# ------------------------------------------------ 1 hull plate
TP = 25.; head('1  Hull plate, 25 mm S690QL')
D_ = E*TP**3/12/(1-NU**2); sb = PD*S**2/(2*TP**2); w = P*S**4/(384*D_)
say(f'A long panel between frames {FRAME} m apart, edges held: bending = p b² / 2t² = {PD:.3f} x {S:.0f}² / (2 x {TP:.0f}²) = {sb:.0f} MPa, limit {FH:.0f}.'); check('HP25 hull plate', 'bending between frames', sb, FH, 'MPa')
say(f'Deflection at working pressure p b⁴ / 384 D = {w:.1f} mm; limit b/200 = {S/200:.0f} mm.'); check('HP25 hull plate', 'deflection, working', w, S/200, 'mm')
def membrane(area, perim): return PD*area*1000/(perim*TP)      # MPa, area in m2, perimeter in m: end load of a closed body carried by its walls
def combined(sm):
    """von Mises on the frame line at mid storey, worse face of the plate: bending between the frames, end load, and the plate as flange of the frame"""
    f = lambda k: (k*sb, sm+k*NU*sb+Ms*1e6/F1.Zp); return max(math.sqrt(x*x+y*y-x*y) for x, y in (f(1), f(-1)))
# ------------------------------------------------ 2 frames
head('2  Frames F1, every 1.60 m, between the windows'); SOLID, LT = (FRAME-1.02)*1000, L/math.cos(math.atan(.275))
F1 = Sec('F1', SOLID, TP, 290, 14, 220, 30, STEEL_HULL); qd = PD*S; Ms = qd*LT**2/8/1e6; V = qd*LT/2
say(f'Single spans from deck to deck: {LT/1000:.2f} m along the leaning wall of the tower, 4.00 m elsewhere. Load {qd:.0f} kN/m, w L² / 8 = {Ms:.0f} kNm.')
say(f'T 290 x 14 + 220 x 30 on {SOLID:.0f} mm of plate, what is left between two window coamings: I = {F1.I/1e6:.0f} x 10⁶ mm⁴, Z = {F1.Zf/1e3:.0f} x 10³ mm³. Stress {Ms*1e6/F1.Zf:.0f} MPa.')
check('F1 frame', 'bending at mid height, tower', Ms*1e6/F1.Zf, F1.fy, 'MPa'); check('F1 frame', 'shear in the web', V/F1.Av, F1.fy/math.sqrt(3), 'MPa'); wf = 5*P*S*LT**4/(384*E*F1.I)+P*S*LT**2/8/(E/2.6*F1.Av); check('F1 frame', 'deflection with shear, working', wf, LT/500, 'mm')
BR = (1.05, 2.80); sp_ = (BR[1]-BR[0])*1000; if_ = math.sqrt(30*220**3/12/(30*220+290*14/6)); lf = sp_/(if_*93.9*math.sqrt(235/690)); pf = .5*(1+.76*(lf-.2)+lf*lf); cf = min(1, 1/(pf+math.sqrt(pf*pf-lf*lf))); check('F1 inner flange', f'tipping between brackets {sp_/1000:.2f} m apart, curve d', Ms*1e6/F1.Zf, cf*F1.fy, 'MPa')
say(f'Shear {V/1e3:.0f} kN gives {V/F1.Av:.0f} MPa. Deflection at working pressure {wf:.1f} mm, limit L/500 = {LT/500:.1f}.'); say(f'The hull bows outwards, so the inner flange is pressed. Brackets at {BR[0]:.2f} and {BR[1]:.2f} m, below and above the window, keep it from tipping: slenderness {lf:.2f}, factor {cf:.2f}.')
# ------------------------------------------------ 3 web frames and ring girder
head('3  Damage: ring girder RG1 and web frames WF1'); WF1 = Sec('WF1', SOLID, TP, 290, 20, 280, 30, STEEL_HULL); RG = Sec('RG1', 640, TP, 290, 25, 250, 30, STEEL_HULL); LD = WEB*1000
Mg = P*L*LD**2/8/1e6; say(f'If the joint of a deck to the hull is lost over 4.80 m, the ring girder RG1 just under the deck carries the wall across the gap: {P*L:.0f} kN/m at working pressure, w l² / 8 = {Mg:.0f} kNm. T 290 x 25 + 250 x 30, web level: {Mg*1e6/RG.Zf:.0f} MPa. It also takes the feet and heads of frames that meet no beam.'); check('RG1 ring girder', 'deck joint lost over 4.8 m, working', Mg*1e6/RG.Zf, RG.fy, 'MPa'); check('RG1 ring girder', 'shear, same case', P*L*LD/2/RG.Av, RG.fy/math.sqrt(3), 'MPa')
Ma = P*LD*LT**2/8/1e6; say(f'If the two frames beside a web frame are lost, WF1 holds 4.80 m of wall over one storey: {Ma:.0f} kNm, {Ma*1e6/WF1.Zf:.0f} MPa.'); check('WF1 web frame', 'both frames beside it lost, working', Ma*1e6/WF1.Zf, WF1.fy, 'MPa'); check('WF1 web frame', 'shear, same case', P*LD*LT/2/WF1.Av, WF1.fy/math.sqrt(3), 'MPa')
say(f'The sound deck on both sides of the gap takes {P*L*LD/2/1e3:.0f} kN more. Spread over 1.60 m that is {(P*L+P*L*LD/2/1600)/10:.0f} MPa in the 10 mm plate.'); check('DP10 beside the gap', 'deck joint lost over 4.8 m, working', (P*L+P*L*LD/2/1600)/10, FD, 'MPa'); say('The loss of a whole deck is not covered.')
# ------------------------------------------------ 4 deck as a tie
head('4  Decks as ties between the two sides of the hull'); TD = 10.; Nt = PD*L; tie = Nt/TD
say(f'Every deck holds one storey of wall: {PD*1000:.0f} kPa x {PITCH:.1f} m = {Nt:.0f} kN per metre of ship ({P*L:.0f} working). In 10 mm S355 plate alone {tie:.0f} MPa of {FD:.0f}.'); check('DP10 deck plate', 'tie between hull sides', tie, FD, 'MPa')
say('Where a shaft or an open court cuts the direct line, the tie runs round it as shear in the deck plate: see the table Load paths on S-501.')
# ------------------------------------------------ 5 deck plate and stiffeners
head('5  Deck plate and stiffeners'); sp = 533.; qp = (1.35*(.77+.60)+1.5*LIVE['plant'])/1000; sbp = qp*sp**2/(2*TD**2); check('DP10 deck plate', 'bending, plant load, with tie', sbp+tie, FD, 'MPa')
ST = Sec('ST1', 40*TD, TD, 100, 10, 30, 10, STEEL_DECK); qs = qp*sp; Mst = qs*S**2/10; say(f'ST1, T 100 x 10 + 30 x 10, every 533 mm, spanning 1.60 m between beams: {qs:.1f} kN/m under plant, M = {Mst/1e6:.1f} kNm, {Mst/ST.Zf:.0f} MPa. Plate between them {sbp:.0f} MPa plus tie {tie:.0f} MPa.'); check('ST1 deck stiffener', 'bending, plant load', Mst/ST.Zf, ST.fy, 'MPa')
# ------------------------------------------------ 6 deck beams
head('6  Deck beams DB1 to DB6, every 1.60 m or 0.80 m'); DMAX = (SLAB-FINISH)*1000
DB = [Sec('DB1', 400, TD, 235, 8, 100, 12, STEEL_DECK), Sec('DB2', 400, TD, 230, 10, 150, 16, STEEL_DECK), Sec('DB3', 400, TD, 225, 12, 200, 25, STEEL_DECK), Sec('DB4', 400, TD, 220, 15, 280, 32, STEEL_DECK)]
assert all(b.h <= DMAX for b in DB); say(f'Depth allowed: {SLAB*1000:.0f} less {FINISH*1000:.0f} finish = {DMAX:.0f} mm. Load per beam 1.60 x (1.35 x {G_K} + 1.5 x live), simply supported. Limits: yield with the tie force in the beam and its plate, live load deflection span/300, total span/200.')
DB5 = Sec('DB5', 400, TD, 410, 14, 260, 30, STEEL_DECK); DB6 = Sec('DB6', 400, TD, 390, 22, 460, 50, STEEL_DECK); DB += [DB5, DB6]       # long rooms only: they hang 170 mm into the 300 mm ceiling void
CHOICE = [(b, FRAME) for b in DB[:5]]+[(DB5, FRAME/2), (DB6, FRAME/2)]
def beam_util(b, span, live, tied=True, every=FRAME):
    """(strength, live deflection, total deflection) of beam b as parts of 1; span in m, live in kPa, every = spacing in m"""
    l = span*1000; qu = (1.35*G_K+1.5*live)*every; ql, qg = live*every, G_K*every; at = Nt*every*1000/(every*1000*TD+b.kg*1e6/RHO) if tied else 0.; k = 5*l**4/(384*E*b.I); return (qu*l*l/8/b.Zf+at)/b.fy, ql*k/(l/300), (ql+qg)*k/(l/200)
def pick_beam(span, live, tied=True):
    """(lightest beam, spacing) that carries it, or None: then a pillar line is needed"""
    return next(((b, e) for b, e in CHOICE if max(beam_util(b, span, live, tied, e)) <= 1), None)
def max_span(b, live, tied=True, every=FRAME): s = 1.; [s := s+.05 for _ in range(400) if max(beam_util(b, s+.05, live, tied, every)) <= 1]; return s
def freq(b, span, every=FRAME, live=1.): return math.pi/2*math.sqrt(E*1e6*b.I*1e-12/((G_K+live)*1000/9.81*every*span**4))      # Hz, simply supported, with 1 kPa of live load
SPANS = [(b.name+(' every 0.80' if e < FRAME else ''), [max_span(b, q, every=e) for q in (2.5, 5, 10, 12, 30)]) for b, e in CHOICE]
say('Longest span in m under 2.5 / 5 / 10 / 12 / 30 kPa:  '+';  '.join(f'{n} '+' / '.join(f'{x:.1f}' for x in v) for n, v in SPANS)+'.')
check('DB1 in a cabin', 'bending with tie, 6.0 m, 2.5 kPa', beam_util(DB[0], 6, 2.5)[0]*FD, FD, 'MPa')
b_, e_ = pick_beam(6, 12); u_ = beam_util(b_, 6, 12, every=e_); check(f'{b_.name} in a plant room', 'worst of stress and deflection, 6.0 m, 12 kPa', max(u_)*100, 100, '%')
TANK_EQ = {}
for t_, sp_, w_, h_ in (('Water plant', 10.05, 3.4, 2.6), ('Recycling plant', 8.8, 3.1, 3.0)):      # room, span, width and height of the largest tank in it (P_equipment.csv)
    m_ = 12*sp_**2/8+(9.81*h_-12)*w_*(sp_/4-w_/8); TANK_EQ[t_] = round(8*m_/sp_**2, 1); say(f'{t_}: a tank {w_} m wide and {h_} m deep at midspan of {sp_} m, 12 kPa beside it, bends a beam like {TANK_EQ[t_]} kPa on the whole floor.')
m_ = 117/2*(6.3/2-.8)+12*FRAME*(6.3**2/8-2.2*(6.3/4-2.2/8)); GEN_EQ = round(8*m_/FRAME/6.3**2, 1); b_, e_ = pick_beam(6.3, GEN_EQ); u_ = beam_util(b_, 6.3, GEN_EQ, every=e_); check(f'{b_.name} under a turbine generator', f'worst of stress and deflection, 6.3 m, like {GEN_EQ} kPa', max(u_)*100, 100, '%')
say(f'Turbine generators on deck 6: 33.7 t on 8 feet in the solids of cad/equipment; 45 t are allowed here until a maker confirms. A stiff base frame under the feet, HEB 200 or more, spreads them over four beams: 106 kN on a beam, 10 % more for uneven support. 12 kPa beside the machine: like {GEN_EQ} kPa on the whole floor, so {b_.name} every {e_:.2f} m in these four rooms. A short circuit pulls up to 66 kN up or down at a foot: four bolts M24, 8.8, at each foot.')
SLV2 = list(__import__('csv').DictReader(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'schedules/mech_hull_sleeves.csv')))); w_ = max(float(q['mm']) for q in SLV2)
say(f'{len(SLV2)} pipe sleeves of set M go through the hull plate, the largest {w_:.0f} mm, all between two frames (places in schedules/mech_hull_sleeves.csv). Each cuts {w_*TP:,.0f} mm² of plate. An insert plate {2*TP:.0f} mm thick and {2*w_:.0f} mm round puts the same area back.')
b_, e_ = pick_beam(12.3, 30); u_ = beam_util(b_, 12.3, 30, every=e_); check(f'{b_.name} every {e_:.2f} m, tank room', 'worst of stress and deflection, 12.3 m, 30 kPa', max(u_)*100, 100, '%'); qt = (1.35*(.77+.60)+1.5*30)/1000; check('DP10 under a tank', 'bending, 30 kPa, with tie', qt*sp**2/(2*TD**2)+tie, FD, 'MPa'); check('ST1 under a tank', 'bending, 30 kPa', qt*sp*S**2/10/ST.Zf, ST.fy, 'MPa')
Ap = math.pi*(168.3**2-(168.3-20)**2)/4; ip = math.sqrt(168.3**2+148.3**2)/4; lam = 3700/ip/93.9*math.sqrt(355/235); ph = .5*(1+.21*(lam-.2)+lam**2); NPL = Ap*FD/1e3/(ph+math.sqrt(ph**2-lam**2));
say(f'DB5 and DB6 are {DB5.h:.0f} mm deep and hang {DB5.h-DMAX:.0f} mm into the ceiling void of long rooms; ducts there run beside them. Beams every 0.80 m carry the long spans, so no room on a designed deck has a pillar.'); say(f'The longest beam, DB5 over 17 m, swings at {freq(DB5, 17., .8):.1f} Hz with 1 kPa on it; the aim is 3 Hz or more, so that walking is not felt.')
# holes for pipes in the web: shear on what is left of it, and the bending of the two halves beside a round hole (0.45 of the diameter counts), at the end of the beam and at its longest span. Under tanks (30 kPa) the end would be at 138 %, so holes there only in the middle half, where the shear is half
HOLE = 110; HWEB = dict(DB1=(235, 8, 100, 12), DB2=(230, 10, 150, 16), DB3=(225, 12, 200, 25), DB4=(220, 15, 280, 32), DB5=(410, 14, 260, 30), DB6=(390, 22, 460, 50)); hole_ = []
for b, e in CHOICE:
    hw, tw, bf, tf = HWEB[b.name]; r_ = (hw-HOLE)/2
    for q in (2.5, 5, 10, 12, 30):
        L_ = max_span(b, q, every=e); V_ = (1.35*G_K+1.5*q)*e*L_/2*1e3*(.5 if q == 30 else 1); tau = V_/(2*r_*tw); mv = V_/2*.45*HOLE/2; w_t = tw*r_**2/6; hole_.append((math.sqrt((mv/w_t)**2+3*tau**2)/b.fy*100, b.name, e, q, L_, tau))
h_ = max(hole_); check('Hole 110 in a beam web', f'{h_[1]} every {h_[2]:.2f} m, {h_[3]:g} kPa, {h_[4]:.1f} m', h_[0], 100, '%')
def pillar(q, span, n):
    """PL1 and PG1 for the few pillars that are left: q live load kPa, span of the room and number of parts it is cut into"""
    N = (1.35*G_K+1.5*q)*span/n*1.25*3.2; check('PL1 pillar, tube 168.3 x 10', f'buckling, {span:.1f} m in {n} parts, {q:g} kPa', N, NPL, 'kN'); check('PG1 girder (DB4)', 'bending over 3.2 m, same place', N*3.2/8*1e6/DB[3].Zf, DB[3].fy, 'MPa')      # 1.25: middle support of a beam that runs through
# ------------------------------------------------ 7 corridor bulkheads
head('7  Corridor and party bulkheads LB1, LB2, PW1'); TW, TW2 = 8., 10.
LB = Sec('LB1', 2*15*math.sqrt(235/355)*TW, TW, 100, 8, 80, 10, STEEL_DECK); LB2 = Sec('LB2', 2*15*math.sqrt(235/355)*TW2, TW2, 120, 10, 100, 12, STEEL_DECK); TRIB, W_OWN = 7.6, .85*3.7*1.35       # m of floor on a wall beside the deepest rooms; own weight of a wall, kN/m a storey
def wall_cap(b):
    i_ = math.sqrt(b.I/b.A); l_ = 3700/i_/93.9*math.sqrt(355/235); p_ = .5*(1+.49*(l_-.2)+l_**2); c_ = 1/(p_+math.sqrt(p_**2-l_**2)); return c_*b.A*FD/1e3/.533, i_, l_, c_
def wall_load(n, trib=TRIB): return n*(trib*(1.35*G_K+1.5*5*.7)+W_OWN)             # kN/m under n decks; live load 5 kPa taken at 70 % because not every deck is full at once
ND, NTK, WT_AVG = 11, 5, 5.2       # decks 3 to 13; tank rooms on top of each other, decks 9 to 13; kPa of water averaged over a tank room (P-609), always full: no 70 %
def wall_tanks(q): return wall_load(ND-NTK)+NTK*(TRIB*1.35*G_K+W_OWN+1.5*q)      # kN/m; q is the water that reaches one metre of wall
(NB, *a_), (NB2, *b_) = wall_cap(LB), wall_cap(LB2); NTa, NTs = wall_tanks(WT_AVG*TRIB), wall_tanks(29.5*3*(1-1.5/11.8)); nl = ND-NTK
say(f'LB1: 8 mm plate, T 100 x 8 + 80 x 10 every 533 mm. Strip of one stiffener: A = {LB.A:.0f} mm², i = {a_[0]:.0f} mm, slenderness {a_[1]:.2f}, factor {a_[2]:.2f} (curve c): {NB:.0f} kN/m. LB2, decks 9 to 13: 10 mm plate, T 120 x 10 + 100 x 12: {NB2:.0f} kN/m.')
say(f'A wall carries at most {TRIB} m of floor. Under {nl} decks {wall_load(nl):.0f} kN/m, under all {ND} {wall_load(ND):.0f}, if pressure is lost on both sides. Beside the tank rooms, with a 3 m tank tight against the wall on {NTK} decks, {NTs:.0f}.'); check('LB1 bulkhead, decks 3 to 8', f'buckling under {nl} decks', wall_load(nl), NB, 'kN/m'); check('LB2 bulkhead, decks 9 to 13', f'buckling, {NTK} tanks against the wall', NTs, NB2, 'kN/m')
# a corridor wall stands up to 1.1 m outside the one above: the party walls carry the load across, down by weight and up by the pressure on the roof
LEAN = 1.10; hw_ = 3700.; hold = PD*5.6*1000; Np = wall_tanks(WT_AVG*TRIB)*WEB; Nu = hold*WEB; Nm = max(Np, Nu); taup = Nm*1e3/(hw_*TW2); sgp = Nm*LEAN*1e6/(TW2*hw_**2/6); vmp = math.sqrt(sgp**2+3*taup**2); lim = .58*FD*.6
say(f'The tower grows {LEAN:.2f} m a side at every deck, so a corridor wall never stands on the one below. The party walls PW1, 3.7 m deep plates of 10 mm every 4.80 m, carry the load across the step: {Np:.0f} kN down beside tanks without pressure, {Nu:.0f} kN up with pressure on the roof. Shear {taup:.0f} MPa, limit {lim:.0f} with buckling; bending {sgp:.0f} MPa; together {vmp:.0f}.')
check('PW1 party wall, tower', 'shear at the step, larger of up and down', taup, lim, 'MPa'); check('PW1 party wall, tower', 'bending and shear together', vmp, FD, 'MPa'); Ax = 2*250*30+200*TW2; say(f'Where the walls cross, two flats 250 x 30 (CS1) bring {Nm:.0f} kN from one into the other: {Nm*1e3/Ax:.0f} MPa.'); check('CS1 at the crossing', 'crushing', Nm*1e3/Ax, 345., 'MPa')
# ------------------------------------------------ 8 roofs
head('8  Pressure roofs RB1, every 1.60 m'); RB = Sec('RB1', 640, TP, 400, 16, 200, 25, STEEL_HULL); Mrf = PD*S*6000**2/10/1e6; say(f'Flat roofs lift with {PD*1000:.0f} kPa. Beams above the ceiling span 6.0 m from hull to corridor wall: M = {Mrf:.0f} kNm, {Mrf*1e6/RB.Zf:.0f} MPa.'); check('RB1 roof beam', 'bending, 6.0 m', Mrf*1e6/RB.Zf, RB.fy, 'MPa')
say(f'The bulkheads below hold it down: {hold:.0f} kN/m, {hold/TW:.0f} MPa in 8 mm plate at the top of the tower.'); check('LB1 bulkhead', 'tension, holding down the roof', hold/TW, FD, 'MPa')
# ------------------------------------------------ 9 windows
head('9  Windows, 0.90 x 1.35 m'); BETA, ALLOW = .66, 20.; TG = 55.; PB2 = 940.; sg = BETA*P*PB2**2/TG**2
say(f'Where the hull leans most, a window 1.35 m high is 2.16 m long in the plate, so the pane is 0.94 x 2.20 m: β = 0.66. Two panes of 55 mm chemically strengthened glass, each able to hold cabin pressure alone: β p b² / t² = {sg:.0f} MPa, held under {ALLOW:.0f} for lasting load. A 20 mm outer pane takes dust and grit and carries no pressure.'); check('W1 pane, one alone', 'bending, working', sg, ALLOW, 'MPa')
need = 900*TP/2; have = 60*20+40*70+20*70.; say(f'The coaming, 60 x 160 mm all round less the steps for the glass, replaces the plate that was cut: {have:.0f} mm² a side for {need:.0f} needed at full plate stress; the plate works at {{m:.0f}} MPa at most, so the need is {{n:.0f}} mm².'); COAM = (need, have); LG = PD*980*2240/(2*(980+2240)); say(f'The coaming is cut in two steps of 20 mm. Each pane is wider than the opening outside it and lies on its step, so pressure presses it onto the seat: {PD*980*2240/1e3:.0f} kN on the larger pane, {LG/20:.1f} MPa on the seat, through a PTFE strip. A bolted frame inside holds the panes when there is no pressure.'); check('W1 seat', 'pressure on glass edge, design', LG/20, 10., 'MPa')
# ------------------------------------------------ 10 pressure bulkhead
head('10  Holding pressure on one side only'); q1 = P*S; M1 = q1*6000**2/8/1e6; Mdb = DB[1].Zf*FD/1e6
say(f'A bulkhead that spans deck to deck sees the same load as the hull wall, so HP25 with F1 will do (PB1). An ordinary deck will not: {q1:.0f} kN/m on a 6 m beam is {M1:.0f} kNm, and a DB2 yields at {Mdb:.0f} kNm.'); say('So the ship must be divided by upright bulkheads, and decks inside one compartment need vents that keep both sides at the same pressure. The lines on decks 23 and 24 are on the framing plans; the tower has none yet. A compartment also needs a floor and a roof that hold pressure: beams RB1 every 1.60 m in place of deck beams, up to 6 m of span. They are not placed yet.')
# ------------------------------------------------ 11 columns under the big halls
import basis as _B
head('11  Columns and roof trusses of the vehicle hold and the cold store'); QH = 2*(1.35*G_K+1.5*12)+4.; HT = 3.4
say(f'Decks 23 and 24 stand on these roofs: 2 x (1.35 x {G_K:.2f} + 1.5 x 12) and 4 for the trusses = {QH:.0f} kPa. Two rows of columns in each hall. The trusses fill the empty deck 25, {HT} m between the middles of their chords; every span is taken as simply supported.')
def box_col(a, t, L, fy):
    """capacity in kN of a square tube a x t mm, L mm long, buckling curve b"""
    A = a*a-(a-2*t)**2; i = math.sqrt((a*a+(a-2*t)**2)/12); l = L/i/93.9*math.sqrt(fy/235); p = .5*(1+.34*(l-.2)+l*l); return A*fy/1e3/(p+math.sqrt(p*p-l*l)), A, l
CC1, CA1, cl1 = box_col(600, 30, 16000., 345.)
def _wide(v): return max((v[i+1]-v[i-1])/2 for i in range(1, len(v)-1)), max(b-a for a, b in zip(v, v[1:]))
HALLT = {}
for nm_, xs, ys in (('Vehicle hold', (7., *_B.HALL_COLS['Vehicle hold']['x'], 70.), (176., *_B.HALL_COLS['Vehicle hold']['y'], 262.)), ('Cold store', (-42., -8.5, 8.5, 42.), (266., *_B.HALL_COLS['Cold store']['y'], 326.)), ('Cold store, dock', (-50., -8.5, 8.5, 50.), (266., 275., 284.))):
    (tx, sx_), (ty, sy_) = _wide(xs), _wide(ys); N_ = QH*tx*ty; w_ = QH*ty; Mh = w_*sx_**2/8; ch = {'Cold store, dock': ('HT2', 700*70)}.get(nm_, ('HT1', 550*60)); HALLT[nm_] = dict(N=N_, span=sx_, w=w_, chord=ch, M=Mh)
    say(f'{nm_}: a column carries {tx:.1f} x {ty:.1f} m, {N_:,.0f} kN. The truss across spans {sx_:.1f} m with {w_:.0f} kN/m: {Mh:,.0f} kNm, {Mh/HT:,.0f} kN in a chord.'); check('CC1 column 600 x 600 x 30', f'buckling over 16 m, {nm_.lower()}', N_, CC1, 'kN'); check(f'{ch[0]} truss chord', f'{sx_:.1f} m, {nm_.lower()}', Mh/HT*1e3/ch[1], 650/1.1, 'MPa')
sy_ = 16.2; w_ = QH*9.; check('HT3 truss along the ship', 'chord 250 x 40, 16.2 m, every 9 m', w_*sy_**2/8/HT*1e3/(250*40), 690/1.1, 'MPa')
say(f'CC1: square tube 600 x 600 x 30, S355, 16 m tall, slenderness {cl1:.2f}, holds {CC1:,.0f} kN. With 90 mm of fire board, guard and cladding it is 0.90 m square. In the cold store, at -24 °C, it is S355NL, tough to -50 °C.')
FT = max(v['N'] for v in HALLT.values()); check('CC1 base plate', '1200 x 1200 on the deck, pressure', FT*1e3/1200**2, 345., 'MPa'); say(f'The foot brings up to {FT:,.0f} kN into the floor at -24 m. What carries it further down is not designed: open point.')
# ------------------------------------------------ 12 floor and sides of the water tanks
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../source')); import halls as _H; TKW = _H.TANK
head('12  Water tanks, floor at +4 (S-131)'); HW = TKW['water']-TKW['z0']; WA = 9.81*HW; QW = 1.35*(WA+5.); XB = 66.65; ST_ = 4.0; W_TANK = 0.
def tank_hull(y): o = TKW['outer']; i = next(i for i in range(len(o)-1) if y <= o[i+1][0]); (a, u), (b, v) = o[i:i+2]; return u+(v-u)*(y-a)/(b-a)
def tank_in(y): return TKW['xg'] if y < TKW['yg'] else TKW['x0']
_ys = [TKW['y0']+.5*(i+.5) for i in range(int((TKW['y1']-TKW['y0'])*2))]; W_TANK = sum((tank_hull(y)-tank_in(y))*.5 for y in _ys)*HW
class Deep:
    """welded girder from three plates, bf x tf both sides, web hw x tw, S690QL, the web held by stiffeners along it so that it does not buckle"""
    def __init__(s, name, hw, tw, bf, tf): s.name, s.hw, s.tw, s.bf, s.tf = name, hw, tw, bf, tf; s.h = hw+2*tf; s.I = tw*hw**3/12+2*bf*tf*((hw+tf)/2)**2+2*bf*tf**3/12; s.Z = 2*s.I/s.h; s.Av = hw*tw; s.kg = (s.Av+2*bf*tf)*RHO/1e6; s.fy = (690. if max(tw, tf) <= 50 else 650.)/1.1
TG1, TG2, TF1, TF2 = Deep('TG1', 2400, 20, 500, 40), Deep('TG2', 3400, 30, 700, 60), Deep('TF1', 1900, 20, 500, 50), Deep('TF2', 900, 16, 350, 40)
say(f'{W_TANK:,.0f} t of water in each tank, {HW:.1f} m deep: {WA:.0f} kPa on the floor. With 5 kPa of steel and a factor of 1.35: {QW:.0f} kPa. Girders stand on the floor inside the water, every {ST_:.1f} m, from the inner wall to the hull. They rest on the wall at {XB} m and on the hull and carry the inner wall at their free end.')
TANKG = []
for y in (174., 190., 206., 222., 240., 250., 262., 274., 286., 298.):
    o, i = tank_hull(y), tank_in(y); a, c = o-XB, XB-i; w_ = QW*ST_; wall = 1.35*12.*ST_            # a: outer span, c: free end, wall: weight of the inner wall, kN on one girder
    if y < TKW['cells'][2]: Mn = w_*c*c/2+wall*c; Rh = w_*a/2-Mn/a; Mp = Rh**2/(2*w_) if Rh > 0 else 0.; Rb = w_*(a+c)+wall-Rh; Ri = 0.; Vm = max(w_*c+wall, w_*a-Rh)
    else: s_ = 54.9; e_ = s_-i; b_ = XB-s_; m1 = w_*e_*e_/2+wall*e_; Mn = max(w_*b_*b_/8+m1/2, m1); Mp = w_*b_*b_/8; Ri = w_*e_+wall+w_*b_/2+m1/b_; Rb = w_*b_/2+Mn/b_+w_*a/2*1.25; Rh = w_*a/2; Vm = max(w_*b_/2+Mn/b_, w_*e_+wall)       # third line of support at x 54.9 where the hull comes in
    g = TG1 if max(Mn, Mp)*1e6/TG1.Z <= .9*TG1.fy else TG2; TANKG.append(dict(y=y, inner=i, hull=o, Mn=Mn, Mp=Mp, Rh=Rh/ST_, Rb=Rb/ST_, Ri=Ri/ST_, V=Vm, g=g, util=max(Mn, Mp)*1e6/g.Z/g.fy, tau=Vm*1e3/g.Av))
for n_ in ('TG1', 'TG2'):
    g_ = max((q for q in TANKG if q['g'].name == n_), key=lambda q: q['util']); check(f'{n_} tank girder', f"bending, y {g_['y']:.0f}", g_['util']*g_['g'].fy, g_['g'].fy, 'MPa')
g_ = max(TANKG, key=lambda q: q['Mn']); v_ = max(TANKG, key=lambda q: q['tau']); check(f"{v_['g'].name} tank girder", f"shear, y {v_['y']:.0f}", v_['tau'], v_['g'].fy/math.sqrt(3), 'MPa')
say(f"Longest free end 16.65 m at y {g_['y']:.0f}: M = {g_['Mn']:,.0f} kNm. {g_['g'].name}, {g_['g'].h:.0f} deep, web {g_['g'].tw}, flanges {g_['g'].bf} x {g_['g'].tf}: {g_['Mn']*1e6/g_['g'].Z:.0f} MPa.")
def _tip(q): c, a = (XB-q['inner'])*1e3, (q['hull']-XB)*1e3; w = (WA+5)*ST_; I = q['g'].I; return w*c**4/(8*E*I)+c*(w*c*c/2*a/3-w*a**3/24)/(E*I)
t_ = max((q for q in TANKG if not q['Ri']), key=_tip); say(f"Free end goes down {_tip(t_):.0f} mm at y {t_['y']:.0f} when the tank fills. The girders are built {round(_tip(t_)/10)*10:.0f} mm high there."); check('Tank girder free end', 'deflection, 2 x 16.65 m / 300', _tip(t_), 2*16650/300, 'mm')
TS1 = Sec('TS1', 400, 20, 225, 14, 200, 25, STEEL_DECK); ws = QW*.8; ms = ws*ST_**2/10; check('TS1 floor stiffener', 'bending, 4.0 m, every 0.80 m', ms*1e6/TS1.Zf, TS1.fy, 'MPa'); check('DP20 tank floor', 'bending between stiffeners', QW/1e3*800**2/(2*20**2), FD, 'MPa')
say(f'Floor: 20 mm plate, stiffeners T 225 x 14 + 200 x 25 every 0.80 m from girder to girder: {ms*1e6/TS1.Zf:.0f} MPa.')
qh = PD*1e3+1.35*WA; hs = TKW['z1']-TKW['z0']; tri = 1-HW/hs+2*HW/3/hs*math.sqrt(HW/3/hs); Mh_ = PD*1e3*ST_*hs**2/8+1.35*WA*ST_*HW**2/6*tri; check('HP25 beside a tank', 'bending, stringers every 0.80 m', qh/1e3*800**2/(2*TP**2)+145., FH, 'MPa'); check('F1 as stringer', '4.0 m between frames TF1', qh*.8*16/8*1e6/F1.Zf, F1.fy, 'MPa')
check('TF1 frame on the hull side', '14 m, air and water', Mh_*1e6/TF1.Z, TF1.fy, 'MPa'); say(f'Hull side: air and water press with {qh:.0f} kPa at the floor and there is no deck for {hs:.0f} m. Stringers F1 every 0.80 m along the ship, frames TF1 every {ST_:.1f} m, 2.0 m deep, from floor to roof: {Mh_:,.0f} kNm, {Mh_*1e6/TF1.Z:.0f} MPa.')
mw = 1.35*WA*ST_*HW**2/6*tri; check('TF2 frame on the tank walls', '14 m, one cell full, next empty', mw*1e6/TF2.Z, TF2.fy, 'MPa'); say(f'Inner wall and the walls between cells: frames TF2 every {ST_:.1f} m, {TF2.h:.0f} deep, on the dry side: {mw:,.0f} kNm, {mw*1e6/TF2.Z:.0f} MPa.')
RB_ = max(q['Rb'] for q in TANKG); ab = 1600*TP+290*14+220*30; ib = math.sqrt(Sec('PB', 1600, TP, 290, 14, 220, 30, STEEL_HULL).I/ab); lb = 3700/ib/93.9*math.sqrt(690/235); pb = .5*(1+.49*(lb-.2)+lb*lb); PBN = ab*FH/1e3/(pb+math.sqrt(pb*pb-lb*lb))/1.6; check('PB1 under the tank', 'load per metre, buckling over 3.7 m', RB_, PBN, 'kN/m')
RV = max(q['Rb'] for q in TANKG if q['y'] <= 262); dx, dz = 70-XB, 3.9; ns, nh = RV*math.hypot(dx, dz)/dz, RV*dx/dz; ls = math.hypot(dx, dz)*1e3/ib/93.9*math.sqrt(690/235); check('Sloping plate SB1 in deck 25', 'as PB1, thrust per metre', ns, PBN*.8, 'kN/m'); check('DP20, floor of deck 25', 'pull across the ship', nh/20, FD, 'MPa'); N7 = RV*3.2; check('CC1 in the wall at 70 m', 'every 3.20 m over 16 m', N7, CC1, 'kN')
say(f'The wall at {XB} m takes up to {RB_:,.0f} kN per metre: 25 mm plate with F1 every 1.60 m, as PB1, holds {PBN:,.0f}. Over the vehicle hold a sloping plate SB1 in deck 25 leads {RV:,.0f} kN/m out to the hold wall at 70 m, so the roof trusses stay free of it. It pushes outwards with {nh:,.0f} kN/m, held by a 20 mm plate as floor of deck 25. The wall at 70 m gets columns CC1 every 3.20 m, {N7:,.0f} kN each.')
RA = max(q['Rb'] for q in TANKG if q['y'] < TKW['yg']); SLV, LIG = 350, 150; na, nb = (q*1e3/(t_*1e3*LIG/(SLV+LIG)) for q, t_ in ((RA, 25), (RB_, 40)))
check('PB1 between sleeves', 'aft of y 246, 25 plate, net section', na, FH, 'MPa'); check('PB1 between sleeves', 'y 246 to 276, 40 insert plate', nb, FH, 'MPa')
say(f'Ducts pass this wall in round sleeves up to {SLV} mm with {LIG} mm of plate between them (M-504), so 30 % of the plate is left: {na:.0f} MPa in 25 mm aft of y 246. From y 246 to 276 a 40 mm insert plate 0.90 m high stands round the sleeves: {nb:.0f} MPa. No sleeve cuts a frame F1. The frames stand at y 172.00 + n x 1.60, three sleeves at most between two of them.')
R54 = max(q['Ri'] for q in TANKG); check('LB2 at 54.9 m', 'load per metre', R54, 2034., 'kN/m'); KGT = sum((tank_hull(TKW['y0']+ST_*(i+.5))-tank_in(TKW['y0']+ST_*(i+.5)))*(TG2 if TKW['yg'] <= TKW['y0']+ST_*(i+.5) < TKW['cells'][2] else TG1).kg for i in range(int((TKW['y1']-TKW['y0'])/ST_)))/1e3
DOORC = (179.2, 220.8, 252.8); CC2, CA2, cl2 = box_col(600, 40, 16000., 650/1.1); _r = lambda y: min(TANKG, key=lambda q: abs(q['y']-y))['Rb']; Nd = max(_r(y) for y in DOORC)*3.2*1.5; check('CC2 beside a door', '4.80 m of wall, 16 m tall, S690', Nd, CC2, 'kN')
say(f'At y 179.2, 220.8 and 252.8 a door of the hold stands where a column would be. The column is left out below the head of the door; the 25 mm wall plate above carries its load to the two next to it. These are CC2, 600 x 600 x 40 in S690QL: {Nd:,.0f} of {CC2:,.0f} kN.')
say(f'Girders alone: {KGT:,.0f} t in each tank. Not covered: waves in the tank when the ship pushes sideways, and the levels under the walls.')
def finish(worst_membrane):
    """the lines that need the real geometry"""
    m = worst_membrane; n = COAM[0]*m/FH; i = next(k for k, l in enumerate(LINES) if '{m:.0f}' in l); LINES[i] = LINES[i].format(m=m, n=n); check('W1 coaming', 'steel put back beside the opening', n, COAM[1], 'mm²')
    i = next(k for k, l in enumerate(LINES) if l.startswith('#2 ')); LINES[i:i] = [f'End load: pressure on the roof and floor of the tower pulls its walls. Worst deck: p A / (perimeter x t) = {m:.0f} MPa. With the panel bending and the plate as outer flange of the frame, von Mises {combined(m):.0f} MPa on the worse face. The peak at window corners needs a finite element model.']; check('HP25 hull plate', 'bending with end load', combined(m), FH, 'MPa')
    bad = [c for c in CHECKS if c[2] > c[3]]; assert not bad, bad
if __name__ == '__main__':
    finish(200.); print('\n'.join(LINES)); [print(f'{a:28s} {b:48s} {d:9.1f} {c:9.1f} {u:5s} {d/c:5.2f}') for a, b, d, c, u in CHECKS]
