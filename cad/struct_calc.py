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
b_, e_ = pick_beam(12.3, 30); u_ = beam_util(b_, 12.3, 30, every=e_); check(f'{b_.name} every {e_:.2f} m, tank room', 'worst of stress and deflection, 12.3 m, 30 kPa', max(u_)*100, 100, '%'); qt = (1.35*(.77+.60)+1.5*30)/1000; check('DP10 under a tank', 'bending, 30 kPa, with tie', qt*sp**2/(2*TD**2)+tie, FD, 'MPa'); check('ST1 under a tank', 'bending, 30 kPa', qt*sp*S**2/10/ST.Zf, ST.fy, 'MPa')
Ap = math.pi*(168.3**2-(168.3-20)**2)/4; ip = math.sqrt(168.3**2+148.3**2)/4; lam = 3700/ip/93.9*math.sqrt(355/235); ph = .5*(1+.21*(lam-.2)+lam**2); NPL = Ap*FD/1e3/(ph+math.sqrt(ph**2-lam**2));
say(f'DB5 and DB6 are {DB5.h:.0f} mm deep and hang {DB5.h-DMAX:.0f} mm into the ceiling void of long rooms; ducts there run beside them. Beams every 0.80 m carry the long spans, so no room on a designed deck has a pillar.'); say(f'The longest beam, DB5 over 17 m, swings at {freq(DB5, 17., .8):.1f} Hz with 1 kPa on it; the aim is 3 Hz or more, so that walking is not felt.')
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
need = 900*TP/2; have = 60*20+40*70+20*70.; say(f'The coaming, 60 x 160 mm all round less the steps for the glass, replaces the plate that was cut: {have:.0f} mm² a side for {need:.0f} needed at full plate stress; the plate works at {{m:.0f}} MPa at most, so the need is {{n:.0f}} mm².'); COAM = (need, have); LG = PD*980*2240/(2*(980+2240)); say(f'The coaming is cut in two steps of 20 mm. Each pane is wider than the opening outside it and lies on its step, so pressure presses it onto the seat: {PD*980*2240/1e3:.0f} kN on the larger pane, {LG/20:.1f} MPa on the seat, through a 3 mm PTFE strip. A bolted frame inside holds the panes when there is no pressure.'); check('W1 seat', 'pressure on glass edge, design', LG/20, 10., 'MPa')
# ------------------------------------------------ 10 pressure bulkhead
head('10  Holding pressure on one side only'); q1 = P*S; M1 = q1*6000**2/8/1e6; Mdb = DB[1].Zf*FD/1e6
say(f'A bulkhead that spans deck to deck sees the same load as the hull wall, so HP25 with F1 will do (PB1). An ordinary deck will not: {q1:.0f} kN/m on a 6 m beam is {M1:.0f} kNm, and a DB2 yields at {Mdb:.0f} kNm.'); say('So the ship must be divided by upright bulkheads, and decks inside one compartment need vents that keep both sides at the same pressure. The lines on decks 23 and 24 are on the framing plans; the tower has none yet. A compartment also needs a floor and a roof that hold pressure: beams RB1 every 1.60 m in place of deck beams, up to 6 m of span. They are not placed yet.')
def finish(worst_membrane):
    """the lines that need the real geometry"""
    m = worst_membrane; n = COAM[0]*m/FH; i = next(k for k, l in enumerate(LINES) if '{m:.0f}' in l); LINES[i] = LINES[i].format(m=m, n=n); check('W1 coaming', 'steel put back beside the opening', n, COAM[1], 'mm²')
    i = next(k for k, l in enumerate(LINES) if l.startswith('#2 ')); LINES[i:i] = [f'End load: pressure on the roof and floor of the tower pulls its walls. Worst deck: p A / (perimeter x t) = {m:.0f} MPa. With the panel bending and the plate as outer flange of the frame, von Mises {combined(m):.0f} MPa on the worse face. The peak at window corners needs a finite element model.']; check('HP25 hull plate', 'bending with end load', combined(m), FH, 'MPa')
    bad = [c for c in CHECKS if c[2] > c[3]]; assert not bad, bad
if __name__ == '__main__':
    finish(200.); print('\n'.join(LINES)); [print(f'{a:28s} {b:48s} {d:9.1f} {c:9.1f} {u:5s} {d/c:5.2f}') for a, b, d, c, u in CHECKS]
