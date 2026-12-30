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
        s.A = sum(a for a, _, _ in q); s.c = sum(a*y for a, y, _ in q)/s.A; s.I = sum(i+a*(y-s.c)**2 for a, y, i in q); s.h = tp+hw+tf; s.Zf, s.Zp = s.I/(s.h-s.c), s.I/s.c; s.Av = hw*tw; s.kg = (hw*tw+bf*tf)*RHO/1e6; s.fy = steel['fy']/steel['gamma']
        eps = math.sqrt(235/steel['fy']); assert hw/tw <= 124*eps*1.0 and (bf-tw)/2/tf <= 14*eps, (name, 'plate parts too slender', hw/tw, 124*eps, (bf-tw)/2/tf, 14*eps)
# ------------------------------------------------ 1 hull plate
TP = 25.; head('1  Hull plate, 25 mm S690QL')
D_ = E*TP**3/12/(1-NU**2); sb = PD*S**2/(2*TP**2); w = P*S**4/(384*D_)
say(f'A long panel between frames {FRAME} m apart, edges held: bending = p b² / 2t² = {PD:.3f} x {S:.0f}² / (2 x {TP:.0f}²) = {sb:.0f} MPa, limit {FH:.0f}.'); check('HP25 hull plate', 'bending between frames', sb, FH, 'MPa')
say(f'Deflection at working pressure p b⁴ / 384 D = {w:.1f} mm; limit b/200 = {S/200:.0f} mm.'); check('HP25 hull plate', 'deflection, working', w, S/200, 'mm')
def membrane(area, perim): return PD*area*1000/(perim*TP)      # MPa, area in m2, perimeter in m: end load of a closed body carried by its walls
def combined(sm): x, y = sb, sm+NU*sb; return math.sqrt(x*x+y*y-x*y)
# ------------------------------------------------ 2 frames
head('2  Ordinary frames F1, every 1.60 m, between the windows'); SOLID = (FRAME-.9)*1000
F1 = Sec('F1', SOLID, TP, 300, 12, 150, 20, STEEL_HULL); qd = PD*S; Ms = qd*L**2/8/1e6
say(f'Span deck to deck {PITCH:.1f} m. The windows of one deck do not stand over those of the next, so frames stop at each deck and are taken as single spans. Load {qd:.0f} kN/m, w L² / 8 = {Ms:.0f} kNm.')
say(f'T 300 x 12 + 150 x 20 on {SOLID:.0f} mm of plate, all that is left beside a window: I = {F1.I/1e6:.0f} x 10⁶ mm⁴, Z = {F1.Zf/1e3:.0f} x 10³ mm³. Stress {Ms*1e6/F1.Zf:.0f} MPa.')
check('F1 frame', 'bending at mid height', Ms*1e6/F1.Zf, F1.fy, 'MPa'); V = qd*L/2; check('F1 frame', 'shear in the web', V/F1.Av, F1.fy/math.sqrt(3), 'MPa'); wf = 5*P*S*L**4/(384*E*F1.I); check('F1 frame', 'deflection, working', wf, L/500, 'mm')
say(f'Shear {V/1e3:.0f} kN gives {V/F1.Av:.0f} MPa. Deflection at working pressure {wf:.1f} mm.'); say('The hull bows outwards, so the inner flange is pressed. Brackets at 1.3 and 2.65 m, above and below the window, keep it from tipping. The ends sit on the deck edge plate with brackets 250 x 250 x 15.')
# ------------------------------------------------ 3 web frames
head('3  Web frames WF1, every 4.80 m, and the loss of one deck'); WF1 = Sec('WF1', SOLID, TP, 350, 20, 250, 30, STEEL_HULL)
Ma = P*WEB*1000*(2*L)**2/12/1e6; Mr = (WF1.Zf*WF1.fy+2*F1.Zf*F1.fy)/1e6
say(f'If a deck edge is cut, 4.8 m of wall spans two storeys: at working pressure w (2L)² / 12 = {Ma:.0f} kNm, limit at yield. Web frames must therefore run through two storeys.'); say(f'T 350 x 20 + 250 x 30 gives {WF1.Zf*WF1.fy/1e6:.0f} kNm and the two F1 beside it {2*F1.Zf*F1.fy/1e6:.0f} kNm: together {Mr:.0f} kNm.'); check('WF1 with two F1', 'one deck lost, working pressure', Ma, Mr, 'kNm')
check('WF1 web frame', 'shear, one deck lost', P*WEB*1000*L/(WF1.Av+2*F1.Av), F1.fy/math.sqrt(3), 'MPa')
# ------------------------------------------------ 4 deck as a tie
head('4  Decks as ties between the two sides of the hull'); TD = 10.; Nt = PD*L; tie = Nt/TD
say(f'Every deck holds one storey of wall: {PD*1000:.0f} kPa x {PITCH:.1f} m = {Nt:.0f} kN per metre of ship ({P*L:.0f} working). In 10 mm S355 plate alone {tie:.0f} MPa of {FD:.0f}.'); check('DP10 deck plate', 'tie between hull sides', tie, FD, 'MPa')
say('Where a shaft or an open court cuts the direct line, the tie runs round it as shear in the deck plate: see the table Load paths on S-501.')
# ------------------------------------------------ 5 deck plate and stiffeners
head('5  Deck plate and stiffeners'); sp = 533.; qp = (1.35*(.77+.60)+1.5*LIVE['plant'])/1000; sbp = qp*sp**2/(2*TD**2); check('DP10 deck plate', 'bending, plant load, with tie', sbp+tie, FD, 'MPa')
ST = Sec('ST1', 40*TD, TD, 100, 10, 30, 10, STEEL_DECK); qs = qp*sp; Mst = qs*S**2/10; say(f'Bulb flat 110 x 10 every 533 mm, spanning 1.60 m between beams: {qs:.1f} kN/m under plant, M = {Mst/1e6:.1f} kNm, {Mst/ST.Zf:.0f} MPa. Plate between them {sbp:.0f} MPa plus tie {tie:.0f} MPa.'); check('ST1 deck stiffener', 'bending, plant load', Mst/ST.Zf, ST.fy, 'MPa')
# ------------------------------------------------ 6 deck beams
head('6  Deck beams DB1 to DB5, every 1.60 m, on the frame lines'); DMAX = (SLAB-FINISH)*1000
DB = [Sec('DB1', 400, TD, 235, 8, 100, 12, STEEL_DECK), Sec('DB2', 400, TD, 230, 10, 150, 16, STEEL_DECK), Sec('DB3', 400, TD, 225, 12, 200, 25, STEEL_DECK), Sec('DB4', 400, TD, 220, 15, 280, 32, STEEL_DECK)]
assert all(b.h <= DMAX for b in DB); say(f'Depth allowed: {SLAB*1000:.0f} less {FINISH*1000:.0f} finish = {DMAX:.0f} mm. Load per beam 1.60 x (1.35 x {G_K} + 1.5 x live), simply supported. Limits: yield with the tie force in the beam and its plate, live load deflection span/300, total span/200.')
DB5 = Sec('DB5', 400, TD, 410, 14, 260, 30, STEEL_DECK); DB.append(DB5)       # long rooms only: hangs 180 mm into the 300 mm ceiling void
def beam_util(b, span, live, tied=True):
    """(strength, live deflection, total deflection) of beam b as parts of 1; span in m, live in kPa"""
    l = span*1000; qu = (1.35*G_K+1.5*live)*FRAME; ql, qg = live*FRAME, G_K*FRAME; at = Nt*S/(S*TD+b.kg*1e6/RHO) if tied else 0.; k = 5*l**4/(384*E*b.I); return (qu*l*l/8/b.Zf+at)/b.fy, ql*k/(l/300), (ql+qg)*k/(l/200)
def pick_beam(span, live, tied=True):
    """lightest beam that carries it, or None: then a pillar line is needed"""
    return next((b for b in DB if max(beam_util(b, span, live, tied)) <= 1), None)
def max_span(b, live, tied=True): s = 1.; [s := s+.05 for _ in range(400) if max(beam_util(b, s+.05, live, tied)) <= 1]; return s
SPANS = [(b.name, [max_span(b, q) for q in (2.5, 5, 10, 12)]) for b in DB]
say('Longest span in m under 2.5 / 5 / 10 / 12 kPa:  '+';  '.join(f'{n} '+' / '.join(f'{x:.1f}' for x in v) for n, v in SPANS)+'.')
check('DB1 in a cabin', 'bending with tie, 6.0 m, 2.5 kPa', beam_util(DB[0], 6, 2.5)[0]*FD, FD, 'MPa')
b_ = pick_beam(6, 12); u_ = beam_util(b_, 6, 12); check(f'{b_.name} in a plant room', 'worst of stress and deflection, 6.0 m, 12 kPa', max(u_)*100, 100, '%')
TANK_EQ = {}
for t_, sp_, w_, h_ in (('Water plant', 10.05, 3.4, 2.6), ('Recycling plant', 8.8, 3.1, 3.0)):      # room, span, width and height of the largest tank in it (P_equipment.csv)
    m_ = 12*sp_**2/8+(9.81*h_-12)*w_*(sp_/4-w_/8); TANK_EQ[t_] = round(8*m_/sp_**2, 1); say(f'{t_}: a tank {w_} m wide and {h_} m deep at midspan of {sp_} m, 12 kPa beside it, bends a beam like {TANK_EQ[t_]} kPa on the whole floor.')
b_ = pick_beam(8.6, 30); u_ = beam_util(b_, 8.6, 30); check(f'{b_.name} under a tank room', 'worst of stress and deflection, 8.6 m, 30 kPa', max(u_)*100, 100, '%'); qt = (1.35*(.77+.60)+1.5*30)/1000; check('DP10 under a tank', 'bending, 30 kPa, with tie', qt*sp**2/(2*TD**2)+tie, FD, 'MPa'); check('ST1 under a tank', 'bending, 30 kPa', qt*sp*S**2/10/ST.Zf, ST.fy, 'MPa')
q_ = (1.35*G_K+1.5*LIVE['plant'])*5.*3200**2/8/1e6; check('PG1 pillar girder (DB4)', 'bending, 3.2 m, 5 m of plant floor', q_*1e6/DB[3].Zf, FD, 'MPa')
say(f'DB5 is {DB5.h:.0f} mm deep and hangs {DB5.h-DMAX:.0f} mm into the ceiling void of long rooms; ducts there run beside it, not under it. Beyond its reach: pillars every 3.20 m under a DB4 girder, M = {q_:.0f} kNm.')
NP = (1.35*G_K+1.5*LIVE['plant'])*5*3.2; Ap = math.pi*(168.3**2-(168.3-20)**2)/4; ip = math.sqrt(168.3**2+148.3**2)/4; lam = 3700/ip/93.9*math.sqrt(355/235); ph = .5*(1+.21*(lam-.2)+lam**2); chi = 1/(ph+math.sqrt(ph**2-lam**2)); check('PL1 pillar, tube 168.3 x 10', 'buckling, one deck of plant', NP, chi*Ap*FD/1e3, 'kN')
NPt = (1.35*G_K+1.5*TANK_EQ['Water plant'])*5.2*3.2; check('PL1 under a water plant', 'buckling, 5.2 x 3.2 m of tank floor', NPt, chi*Ap*FD/1e3, 'kN'); check('PG1 under a water plant', 'bending, 3.2 m, 5.2 m of tank floor', NPt*3.2/8*1e6/DB[3].Zf, FD, 'MPa')
# ------------------------------------------------ 7 corridor bulkheads
head('7  Corridor and party bulkheads LB1: 8 mm plate, T 100 x 8 + 80 x 10 every 533 mm'); TW = 8.
LB = Sec('LB1', 2*15*math.sqrt(235/355)*TW, TW, 100, 8, 80, 10, STEEL_DECK); TRIB = 5.6
def wall_load(n): return n*TRIB*(1.35*G_K+1.5*5*.7)             # kN/m under n decks; live load 5 kPa taken at 70 % because not every deck is full at once
i_ = math.sqrt(LB.I/LB.A); lam = 3700/i_/93.9*math.sqrt(355/235); ph = .5*(1+.49*(lam-.2)+lam**2); chi = 1/(ph+math.sqrt(ph**2-lam**2)); NB = chi*LB.A*FD/1e3/.533; ND = 11
say(f'Column strip of one stiffener: A = {LB.A:.0f} mm², i = {i_:.0f} mm, slenderness {lam:.2f}, factor {chi:.2f} (curve c): {NB:.0f} kN/m. Floor carried: {TRIB} m wide.'); say(f'Deck 13 carries the most, {ND} decks: {wall_load(ND):.0f} kN/m if pressure is lost on both sides. With pressure in the tower the walls are in tension and this never governs.'); check('LB1 bulkhead', f'buckling under {ND} decks', wall_load(ND), NB, 'kN/m')
WT_AVG, NTK = 5.2, 5      # kPa of water averaged over a tank room (P-609), and how many tank rooms stand on top of each other, decks 9 to 13. Tanks are always full: no 70 %
def wall_tanks(q): return wall_load(ND-NTK)+NTK*(TRIB*1.35*G_K+1.5*q)      # kN/m; q is the water that reaches one metre of wall
NTa, NTs = wall_tanks(WT_AVG*TRIB), wall_tanks(29.5*3*(1-1.5/11.8)); say(f'Beside the tank rooms, {NTK} decks of them: {NTa:.0f} kN/m on average. With a 3 m tank tight against the wall on all of them {NTs:.0f} kN/m.'); check('LB1 beside tanks', f'buckling, {NTK} tanks against the wall', NTs, NB, 'kN/m')
# a corridor wall stands up to 1.1 m outside the one above: the party walls carry the load across
LEAN = 1.10; Np = wall_load(ND)*WEB; Mp = Np*LEAN; hw_ = 3700.; taup = Np*1e3/(hw_*TW); check('PW1 party wall', 'shear from the step between decks', taup, .58*FD*.6, 'MPa'); check('PW1 beside tanks', 'shear, average load of the tank rooms', taup*NTa/wall_load(ND), .58*FD*.6, 'MPa')
say(f'The tower grows {LEAN:.2f} m a side at every deck, so a corridor wall never stands on the one below. The party walls, 3.7 m deep plates every 4.8 m, carry {Np:.0f} kN across the step: {taup:.0f} MPa shear, limit {.58*FD*.6:.0f} with buckling. Rooms without a party wall in line need a web frame ring there: open point.')
# ------------------------------------------------ 8 roofs
head('8  Pressure roofs RB1, every 1.60 m'); RB = Sec('RB1', 640, TP, 400, 16, 200, 25, STEEL_HULL); Mrf = PD*S*6000**2/10/1e6; say(f'Flat roofs lift with {PD*1000:.0f} kPa. Beams above the ceiling span 6.0 m from hull to corridor wall: M = {Mrf:.0f} kNm, {Mrf*1e6/RB.Zf:.0f} MPa.'); check('RB1 roof beam', 'bending, 6.0 m', Mrf*1e6/RB.Zf, RB.fy, 'MPa')
hold = PD*TRIB*1000; say(f'The bulkheads below hold it down: {hold:.0f} kN/m, {hold/TW:.0f} MPa in 8 mm plate.'); check('LB1 bulkhead', 'tension, holding down the roof', hold/TW, FD, 'MPa')
# ------------------------------------------------ 9 windows
head('9  Windows, 0.90 x 1.35 m'); BETA, ALLOW = .485, 20.; TG = 50.; sg = BETA*P*900**2/TG**2
say(f'Two panes of 50 mm chemically strengthened glass, each able to hold cabin pressure alone: β p b² / t² = {sg:.0f} MPa, held under {ALLOW:.0f} for lasting load. A 20 mm outer pane takes dust and grit and carries no pressure.'); check('W1 pane, one alone', 'bending, working', sg, ALLOW, 'MPa')
need = 900*TP/2; have = 60*150.; say(f'The coaming, 60 x 150 mm all round, replaces the plate that was cut: {have:.0f} mm² a side for {need:.0f} needed at full plate stress; the plate works at {{m:.0f}} MPa at most, so the need is {{n:.0f}} mm².'); COAM = (need, have)
# ------------------------------------------------ 10 pressure bulkhead
head('10  Holding pressure on one side only'); q1 = P*S; M1 = q1*6000**2/8/1e6; Mdb = DB[1].Zf*FD/1e6
say(f'A bulkhead that spans deck to deck sees the same load as the hull wall, so HP25 with F1 will do (PB1). An ordinary deck will not: {q1:.0f} kN/m on a 6 m beam is {M1:.0f} kNm, and a DB2 yields at {Mdb:.0f} kNm.'); say('So the ship must be divided by upright bulkheads, and decks inside one compartment need vents that keep both sides at the same pressure. The lines on decks 23, 24 and 29 are on the framing plans; the tower has none yet.')
def finish(worst_membrane):
    """the lines that need the real geometry"""
    m = worst_membrane; n = COAM[0]*m/FH; i = next(k for k, l in enumerate(LINES) if '{m:.0f}' in l); LINES[i] = LINES[i].format(m=m, n=n); check('W1 coaming', 'steel put back beside the opening', n, COAM[1], 'mm²')
    i = next(k for k, l in enumerate(LINES) if l.startswith('#2 ')); LINES[i:i] = [f'End load: pressure on the roof and floor of the tower pulls its walls. Worst deck: p A / (perimeter x t) = {m:.0f} MPa. With the panel bending, von Mises {combined(m):.0f} MPa.']; check('HP25 hull plate', 'bending with end load', combined(m), FH, 'MPa')
    bad = [c for c in CHECKS if c[2] > c[3]]; assert not bad, bad
if __name__ == '__main__':
    finish(200.); print('\n'.join(LINES)); [print(f'{a:28s} {b:48s} {d:9.1f} {c:9.1f} {u:5s} {d/c:5.2f}') for a, b, d, c, u in CHECKS]
