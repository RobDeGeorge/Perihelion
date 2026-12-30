"""Structural drawings S: basis and checks, the written calculation, a framing plan of every deck, wall and joint details, steel by deck.   python steel.py [S-108 ...]"""
import itertools; import sheet as K; from sheet import *; import struct_calc as Q, framing as FR; from basis import *
BLUE, RED, GRN, ORA = '#1f5fa8', '#c0301c', '#2b7a45', '#c7761a'; PB = '#b0127b'; COL = {'DB1': '#7d8b97', 'DB2': GRN, 'DB3': ORA, 'DB4': '#8e3fa0', 'DB5': RED, 'DB6': '#7a0f0f'}; LWT = {'DB1': .18, 'DB2': .25, 'DB3': .3, 'DB4': .35, 'DB5': .4, 'DB6': .5}
def tower(z):
    p = max(polys(G.hull(z).intersection(box(-300, 0, 300, 600))), key=lambda q: q.area); return p.area, p.exterior.length
def worst():
    return max((Q.membrane(*tower(z)), z) for z in DK if 38 < z < 86)
def prep():
    if any(c[0] == 'W1 coaming' for c in Q.CHECKS): return
    c = {k: v for z in DK for k, v in FR.frame(z)['cut'].items()}
    for sp, n, lv in sorted(set((round(a, 1), b, l) for a, b, l in c.values())): Q.pillar(lv, sp, n)
    Q.finish(worst()[0])
def checks(pdf):
    prep(); s = Sheet('S-001', 'Structural basis and checks', 'No scale', 'What holds, with how much to spare')
    y = s.table(30, 548, [('Member', 48, 'l'), ('Check', 78, 'l'), ('Found', 20, 'r'), ('Limit', 20, 'r'), ('Unit', 14, 'l'), ('Use', 16, 'r')], [(a, b, f'{d:,.1f}', f'{c:,.1f}', u, f'{d/c:.0%}') for a, b, d, c, u in Q.CHECKS], 7, head='Checks')
    s.table(30, y-20, [('Load', 58, 'l'), ('Value', 60, 'l'), ('Factor', 78, 'l')], [('Cabin pressure, working', f'{P_IN} kPa', 'deflection, one deck lost'), ('Cabin pressure, design', f'{P_DESIGN:.0f} kPa', '1.5 x working, included'), ('Floor, own weight', f'{Q.G_K} kPa: '+' + '.join(f'{q:g}' for _, q in Q.G_FLOOR), '1.35'), ('Live load', 'by room, G-002', '1.5; walls take 70 % of it, tanks 100 %'), ('Thrust, sideways', f'{THRUST} m/s², 5 % of gravity', 'fixings 1.0 m/s²')], 7, head='Loads')
    y = s.table(255, 548, [('Mark', 16, 'l'), ('Part', 44, 'l'), ('Size, mm', 72, 'l'), ('Steel', 22, 'l'), ('Spacing', 30, 'l'), ('kg/m', 16, 'r')], MEMBERS(), 7, head='Members')
    s.table(255, y-20, [('Steel, mm', 36, 'l'), ('Yield, MPa', 26, 'r'), ('Factor', 20, 'r'), ('Used for', 90, 'l')], [('S690QL', '690', '1.10', 'pressure hull, frames, roofs'), ('S690QL over 50', '650', '1.10', 'coamings'), ('S355J2', '355', '1.00', 'decks, bulkheads, pillars'), ('S355J2 over 16', '345', '1.00', 'beams with thick flanges')], 7, head='Steel')
    s.table(480, 548, [('From outside to inside', 78, 'l'), ('mm', 18, 'r'), ('Sum', 18, 'r')], STACK, 7, head=f'Hull zone, {SKIN*1000:.0f} mm')
    y = 400; s.t(480, y, 'How it stands up', 10, w='bold'); T = ['Cabin air pushes outwards with ten tonnes on every square metre. In a vacuum that is the load that sizes the hull; floor loads come second.', 'Plate carries it to frames, frames carry it up and down to the decks, and every deck ties one side of the ship to the other.', 'Floors rest on the corridor walls and party walls of the deck below. The tower leans in 1.1 m a deck, so those walls do not line up; the party walls work as deep beams and bring the load across.', 'A ring girder under the edge of every deck carries the frames that meet no beam, and bridges a gap of 4.80 m if the joint of deck and hull fails there.', 'Steel gets brittle in the cold. The pressure plate is therefore inside the insulation, with the debris shield outside, and stays near cabin temperature.']
    for m in T: L = textwrap.wrap(m, 88); [s.t(480, y-6-i*4.6, l, 8, va='top') for i, l in enumerate(L)]; y -= len(L)*4.6+3
    s.notes(['#Reading this', 'The working is on S-002, step by step.', 'First-order hand calculation. No finite element model, no fatigue, no weld design yet. Stress peaks at window corners and at the ends of openings are not in it.', '#Not covered', 'The hull below the tower and along the spine, the hangar bays, the thruster mounts and the reactor hall have no structure drawn. So the ship as a whole beam has not been checked.', 'Open points are on G-003.']); s.save(pdf)
import steel_big
def MEMBERS():
    f = lambda b: f'T {b.hw} x {b.tw} + {b.bf} x {b.tf}'
    return [('HP25', 'Hull plate', '25', 'S690QL', '-', f'{25*7.85:.0f}/m²'), ('F1', 'Frame', f(Q.F1), 'S690QL', '1.60 m', f'{Q.F1.kg:.0f}'), ('WF1', 'Web frame', f(Q.WF1), 'S690QL', 'party walls, 4.8 m', f'{Q.WF1.kg:.0f}'), ('RG1', 'Ring girder', f(Q.RG), 'S690QL', 'every deck edge', f'{Q.RG.kg:.0f}'), ('RB1', 'Roof beam', f(Q.RB), 'S690QL', '1.60 m', f'{Q.RB.kg:.0f}'), ('DP10', 'Deck plate', '10', 'S355J2', '-', f'{78.5:.0f}/m²'), ('ST1', 'Deck stiffener', f(Q.ST), 'S355J2', '533 mm', f'{Q.ST.kg:.0f}')]+[(b.name, 'Deck beam', f(b), 'S355J2', {'DB5': '1.60 or 0.80 m', 'DB6': '0.80 m'}.get(b.name, '1.60 m'), f'{b.kg:.0f}') for b in Q.DB]+[('PG1', 'Girder', 'as DB4, flush', 'S355J2', 'on pillars', f'{Q.DB[3].kg:.0f}'), ('PL1', 'Pillar', 'tube 168.3 x 10', 'S355J2', '3.20 m', '39'), ('LB1', 'Corridor bulkhead', f'8 + {f(Q.LB)}', 'S355J2', '533 mm', f'{8*7.85+Q.LB.kg/.533:.0f}/m²'), ('LB2', 'Same, decks 9 to 13', f'10 + {f(Q.LB2)}', 'S355J2', '533 mm', f'{10*7.85+Q.LB2.kg/.533:.0f}/m²'), ('PW1', 'Party wall, tower', 'plate and stiffeners as LB2', 'S355J2', 'room walls', f'{10*7.85+Q.LB2.kg/.533:.0f}/m²'), ('CS1', 'Stiffeners at crossing', '2 flats 250 x 30', 'S355J2', 'PW1 on LB', '118'), ('CC1', 'Column, big halls', 'tube 600 x 600 x 30', 'S355', 'S-130', f'{Q.CA1*7.85e-3:.0f}'), ('HT1', 'Hall roof trusses', 'chords, see S-130', 'S690QL', 'S-130', '-'), ('W1', 'Window coaming', 'flat 160 x 60, stepped', 'S690QL', 'each window', f'{150*60*7.85e-3:.0f}'), ('TG1', 'Tank girders, frames', 'see S-131', 'S690QL', 'S-131', '-'), ('PB1', 'Pressure bulkhead', 'as HP25 and F1', 'S690QL', 'decks 23, 24', '-')]
def _stack():
    q = [('Debris shield, aluminium', 6), ('Gap with blanket insulation', 94), ('Pressure plate HP25', 25), ('Frames F1 and WF1', 320), ('Insulation and vapour barrier', 90), ('Lining', 25), ('Allowance for building', 40)]; t = 0; out = []
    for a, b in q: t += b; out.append((a, b, t))
    assert t == SKIN*1000 and Q.F1.h == 25+320 and 100+Q.WF1.h+25+40 <= 600, (t, Q.F1.h, Q.WF1.h); return out
STACK = _stack()
def calculation(pdf):
    prep(); s = Sheet('S-002', 'Structural calculation', 'No scale', 'Step by step, so that it can be checked'); x, y = 30, 560
    for m in Q.LINES[:next(i for i, l in enumerate(Q.LINES) if l.startswith('#12'))]:
        hd = m.startswith('#'); L = textwrap.wrap(m.lstrip('#'), 88); h = len(L)*7.4+(3 if hd else 2)
        if y-h-(30 if hd else 0) < 22: x += 325; y = 560
        if hd: y -= 4
        for l in L: s.t(x, y, l, 16 if hd else 13, w='bold' if hd else 'normal', va='top'); y -= 9 if hd else 7.4
        y -= 3
    if x > 360: print('CALCULATION OFF THE SHEET')
    s.notes(['#Symbols', 'p pressure, b spacing of frames, t plate thickness, w load per metre, L span, D plate stiffness, Z section modulus, I second moment of area, A area.', '#Sources', 'Plate and beam formulas: Roark. Column curves and slenderness limits: EN 1993-1-1. Load factors: EN 1990. Glass pane factor 0.66 for sides 1 : 2.3, all edges simply held.', '#Program', 'Step 12, the water tanks, is on S-131; steps 13 to 15, shield tank, cistern and propellant, are on S-132 and S-133. cad/struct_calc.py makes this text and the table on S-001 from the same numbers, and stops if a member is overloaded.']); s.save(pdf)
def bulkheads(z):
    """pressure bulkheads that stand on this deck, from source/shaping.py"""
    import bulkhead; return bulkhead.lines(z)
def below(z, f, d):
    if z == -4: return 'Beams rest on the walls of the deck below. Deck 25 is not designed: the walls of this deck are taken to go on downwards. Under the vehicle hold, cold store and fore stores they land on the hall roof, which has to carry them: open point.'
    if f['own'] and d.z-4 in DK: return f'Beams rest on the walls of deck {d.no+1}, which are not the walls shown in grey. '+('Aft' if f['own'] == {False} else 'Forward')+' nothing is designed below: there the walls of this deck are taken to go on downwards, and what carries them is an open point.'
    if f['own']: return 'Nothing is designed below this deck, so its own walls are taken to go on downwards. What carries them is an open point.'
    return f'Beams rest on the walls of the deck below (deck {d.no+1}), which are not the walls shown in grey.'
def framing_plan(no, z, nm, c, pdf):
    d = DK[z]; s, ax, sc = deck_view(no, f'Framing plan, deck {d.no}', z, nm, c, tags=False); f = FR.frame(z); m = sc/1000; IN = lambda p: c.contains(Point(p)); cnt = {}
    for k, a, b, r, L in f['beams']:
        if not IN((a+b)/2): continue
        line(ax, [t2(a), t2(b)], COL[k], LWT[k], 5); cnt[k] = cnt.get(k, 0)+1
    # one name per group of equal neighbours
    G_ = {}
    for k, a, b, r, L in f['beams']: r and IN((a+b)/2) and G_.setdefault((r, k), []).append(((a+b)/2, L, b-a))
    for (r, k), P in G_.items():
        q = P[len(P)//2]; L = max(p[1] for p in P); v = t2(q[2]); an = (math.degrees(math.atan2(v[1], v[0]))+90) % 180-90
        if L/m > 17: label(ax, *t2(q[0]), f'{len(P)} {k}  L {L:.1f}', 1.8, COL[k] if k != 'DB1' else SOFT, 9, rotation=an, rotation_mode='anchor')
    for k, a, b, r in f['girders']: IN((a+b)/2) and line(ax, [t2(a), t2(b)], BLUE, .5, 6)
    np_ = 0
    for p, r in f['pillars']:
        if IN(p): q = t2(p); w = 1.0*m; ax.add_patch(plt.Rectangle((q[0]-w, q[1]-w), 2*w, 2*w, fc=BLUE, ec='w', lw=.3, zorder=8)); np_ += 1
    n1 = nw = 0; last = None
    for k, p, o, r in f['frames']:
        if not IN(p): continue
        a, b = np.array(p)-0*o, np.array(p)+o*(.42 if k == 'WF1' else .35)*max(1, sc/200); line(ax, [t2(a), t2(b)], INK if k == 'WF1' else BLUE, .6 if k == 'WF1' else .3, 7); nw += k == 'WF1'; n1 += k == 'F1'
        if k == 'WF1' and (last is None or math.dist(last, p) > 15*m*1.0): label(ax, *t2(np.array(p)-o*2.6*m), 'W', 1.8, INK, 9); last = p
    draw(ax, T2(G.hull(z).intersection(c)), 'none', INK, .5, 6.5); pb = bulkheads(z)
    if z == -24:                                    # the vehicle hold round the lobby: outline only, its steel is an open point
        import halls as HA; v = HA.VEH; h_ = unary_union([box(k*v['x0'] if k > 0 else -v['x1'], v['y0'], v['x1'] if k > 0 else -v['x0'], v['y1']) for k in (1, -1)]+[box(-v['x0'], v['cross'][0], v['x0'], v['cross'][1])]); draw(ax, T2(h_.intersection(c)), '#eef1f4', INK, .35, .5)
        for k, n_ in ((1, 'Vehicle hold, starboard half'), (-1, 'Vehicle hold, port half')): label(ax, *t2((k*(v['x0']+6), 212)), n_, 2.6, INK, 9)
    for q in pb:
        w_ = q.intersection(c)
        for g in getattr(w_, 'geoms', [w_]):
            if g.length > 1: e_ = list(g.coords); line(ax, [t2(e) for e in e_], PB, 1.1, 8, ls=(0, (7, 2))); label(ax, *t2(np.array(g.interpolate(min(9., g.length/2)).coords[0])+(0, 1.2*m)), 'PB1', 2.2, PB, 9)
    for sid in f['odd']: r = next(q for q in d.rooms if q.id == sid); IN(r.fp.centroid.coords[0]) and label(ax, *t2(r.c.coords[0]), f'{sid} {r.type}\nfloor structure open', 2.2, RED)
    t = FR.tie(z); bare = [f'Without a frame: {a} m of {b} m of hull line '+('forward' if k else 'aft')+'. The hull stands clear of the rooms there; its frames and what holds them are not designed.' for k, (a, b) in f['bare'].items() if a > 30 and z not in (0, -4)]; y = s.key([('line', INK, '-', 'Hull plate HP25', .6), ('line', BLUE, '-', f'Frame F1: {n1}', .4), ('line', INK, '-', f'Web frame WF1, marked W: {nw}', .7)]+[('line', COL[b.name], '-', f'{b.name} T {b.hw} x {b.tw} + {b.bf} x {b.tf}: {cnt[b.name]}', LWT[b.name]) for b in Q.DB if b.name in cnt]+([('line', PB, '--', 'Pressure bulkhead PB1, deck to deck', 1.1)] if pb else [])+([('line', BLUE, '-', 'Girder PG1 on pillars', .6), (BLUE, 'w', None, f'Pillar PL1 under the floor: {np_}')] if np_ else []), 566)
    s.notes(['#Notes', 'Steel of the floor of this deck, and the hull frames that stand on it.', below(z, f, d), 'Beams every 1.60 m, over long spans every 0.80 m. "4 DB1 L 6.0": four beams of 6.0 m span. Deck plate 10 mm with stiffeners every 533 mm across the beams.', f'Of the lines across the ship, {t:.0%} run through deck steel without a break. '+('The hangar bays take the rest of the width on this deck. Ring frames round the bays have to tie the hull there; they are not designed.' if t < .1 and z in (-48, -52, -56) else 'The vehicle hold takes the rest of this deck. It is 16 m high and up to 63 m wide, and its roof and floor have no steel yet (G-003).' if z == -24 else 'Halls and shafts cut the rest.' if t < .1 else 'The others go round shafts and open courts.')]+bare+['A ring girder RG1 runs under the edge of the deck along the hull. It is not drawn: see S-301.']+(['Red beams (DB5, DB6) hang 170 mm into the ceiling void of the room below.'] if 'DB5' in cnt or 'DB6' in cnt else []), y-6, 8.2); s.save(pdf)
# ------------------------------------------------ details
def rect(ax, x0, y0, x1, y1, fc='#39454f', ec=INK, lw=.18, z=4, **k): ax.add_patch(plt.Polygon([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], fc=fc, ec=ec, lw=lw/.3528, zorder=z, **k))
def quad(ax, P, fc='#39454f', ec=INK, lw=.18, z=4, **k): ax.add_patch(plt.Polygon(P, fc=fc, ec=ec, lw=lw/.3528, zorder=z, **k))
def wall_section(ax, lean):
    """hull wall of one storey, outside to the left; x = 0 outside of the shield at the middle of the window, y = 0 finished floor. lean = metres it moves inwards per metre of height"""
    X = lambda x, y: x+(y-1.925)*lean; lo, hi = -1.0, 4.75
    def layer(a, b, fc, y0, y1, z=4, **k): quad(ax, [(X(a, y0), y0), (X(b, y0), y0), (X(b, y1), y1), (X(a, y1), y1)], fc, z=z, **k)
    room = X(.6, HEAD_) if lean else .6; room = .6+(ROOM_H-1.925)*lean if lean else .6
    for y0, y1 in ((lo, SILL_), (HEAD_, hi)):
        layer(0, .006, '#8fa3b3', y0, y1); layer(.006, .1, '#f7e7c0', y0, y1, 3, hatch='xx'); layer(.1, .125, INK, y0, y1)
    for y0, y1 in ((lo, -.29), (0, 3.71), (4.0, hi)): layer(.125, .415, '#dbe3ea', y0, y1, 2.5); layer(.415, .445, '#39454f', y0, y1)
    for y0 in (0., 4.):                                              # deck: plate, beam, finish, stiffeners; ends at the pressure plate
        xe = X(.125, y0-.02); rect(ax, xe, y0-.03, 3.3, y0-.02, INK); rect(ax, xe, y0-.02, 3.3, y0, '#d8c9a8', z=3.5); xi = X(.445, y0-.2); rect(ax, xi, y0-.265, 3.3, y0-.03, '#c9d6e2', z=3); rect(ax, xi, y0-.277, 3.3, y0-.265, '#39454f'); rect(ax, X(.125, y0-.278), y0-.290, X(.415, y0-.278), y0-.265, INK, z=5); quad(ax, [(X(.415, y0-.40), y0-.40), (X(.445, y0-.40), y0-.40), (X(.445, y0-.15), y0-.15), (X(.415, y0-.15), y0-.15)], INK, z=5.5); quad(ax, [(X(.125, y0-.265), y0-.265), (X(.415, y0-.265), y0-.265), (X(.415, y0-.03), y0-.03), (X(.125, y0-.03), y0-.03)], '#dbe3ea', z=2.6); [rect(ax, u, y0-.13, u+.01, y0-.03, INK, z=5) for u in np.arange(1.0, 3.2, .533)]
        for sg in (1,): q = y0; a = X(.445, q); quad(ax, [(a, q), (a+.13, q), (X(.445, q+sg*.25), q+sg*.25)], '#8fa3b3', z=5)
    for y in (1.05, 2.8): quad(ax, [(X(.125, y), y-.006), (X(.445, y), y-.006), (X(.445, y), y+.006), (X(.125, y), y+.006)], INK, z=5)
    # window: coaming, two panes, outer pane
    for y in (SILL_, HEAD_): sg = -1 if y == SILL_ else 1; quad(ax, [(X(.085, y), y), (X(.245, y), y), (X(.245, y+sg*.06), y+sg*.06), (X(.085, y+sg*.06), y+sg*.06)], INK, z=6)
    layer(.02, .04, '#a9d4ee', SILL_, HEAD_, 6); layer(.105, .160, '#7fbfe6', SILL_-.02, HEAD_+.02, 6.5); layer(.177, .232, '#7fbfe6', SILL_-.04, HEAD_+.04, 6.5)
    for y, sg in ((SILL_, -1), (HEAD_, 1)): quad(ax, [(X(.160, y), y+sg*.02), (X(.177, y), y+sg*.02), (X(.177, y), y), (X(.160, y), y)], '#c0301c', z=6.6); quad(ax, [(X(.232, y), y+sg*.05), (X(.250, y), y+sg*.05), (X(.250, y), y-sg*.01), (X(.232, y), y-sg*.01)], '#8a94a0', z=6.7)
    for y in (SILL_, HEAD_): line(ax, [(X(.245, y), y), (room, y+(0 if not lean else 0))], '#8a6d3b', .35, 6)
    for y0, y1 in ((0, SILL_), (HEAD_, ROOM_H)): rect(ax, room-.025, y0, room, y1, '#b9a27a'); layer(.445, .535, '#f7e7c0', y0, min(y1, 3.38), 3.2, hatch='xx')
    rect(ax, room, 3.38, 3.3, 3.40, '#cfd6dc'); return X, room
SILL_, HEAD_ = G.SILL, G.HEAD
def wall_sheet(no, title, sub, lean, where, pdf):
    s = Sheet(no, title, 10, sub, where=where); W_, H_ = 645, 555; ox, oy = -1.6, -.95; ax = s.view(30, 20, W_, H_, ox, oy, 10); ax.set_clip_on(True); X, room = wall_section(ax, lean)
    tx = -1.45
    for y, tip, m in ((4.35, (X(.003, 4.35), 4.35), 'Debris shield, 6 mm aluminium'), (4.15, (X(.05, 4.2), 4.2), 'Gap 94 mm, blanket insulation'), (3.85, (X(.112, 3.9), 3.9), 'Pressure plate HP25, 25 mm S690QL'), (3.45, (X(.3, 3.4), 3.4), f'Frame F1 every 1.60 m\nT {Q.F1.hw} x {Q.F1.tw} + {Q.F1.bf} x {Q.F1.tf}'), (2.95, (X(.3, 2.8), 2.8), 'Bracket against tipping'), (2.45, (X(.16, 2.63), 2.63), 'Coaming W1, flat 160 x 60\nwelded all round'), (2.05, (X(.03, 2.05), 2.05), 'Outer pane 20 mm, no pressure'), (1.7, (X(.125, 1.7), 1.7), 'Two panes of 55 mm, each on a\nstep: each holds the pressure alone'), (.45, (X(.52, .06), .06), 'Bracket 130 x 250 x 15\nabove the deck'), (.0, (X(.43, -.33), -.33), 'Ring girder RG1, web level\nT 290 x 25 + 250 x 30'), (-.45, (X(.125, -.025), -.025), 'Full strength weld, plate to\ndeck edge, 100 % tested')): leader(ax, tip, (tx, y), m, 2.6, ha='left')
    for tip, at, m in (((1.2, -.025), (2.0, .55), 'Deck plate DP10, 10 mm S355J2, ties the two sides of the ship'), ((1.33, -.2), (2.0, .38), 'Deck beam, every 1.60 m, welded to the ring girder'), ((1.54, -.09), (2.0, .21), 'Stiffeners ST1, T 100 x 10 + 30 x 10 every 533 mm'), ((X(.49, .85), .85), (2.0, .95), 'Insulation 90 mm and vapour barrier, lining 25 mm'), ((2.4, 3.39), (2.0, 3.15), 'Ceiling at 3.40 m, void of 300 mm for branch ducts and cables')): leader(ax, tip, at, m, 2.6, ha='left')
    dim(ax, (3.45, 0), (3.45, ROOM_H), -4, 8); dim(ax, (3.45, ROOM_H), (3.45, 3.7), -4, 8); dim(ax, (3.45, 3.7), (3.45, 4.), -4, 8); dim(ax, (3.45, 0), (3.45, 4.), -16, 8); dim(ax, (room+.25, 0), (room+.25, SILL_), -2, 8); dim(ax, (room+.25, SILL_), (room+.25, HEAD_), -2, 8)
    y = 1.0; [dim(ax, (X(a, y), y), (X(b, y), y), -3-5*i, 7, m) for i, (a, b, m) in enumerate(((0, .1, '100'), (.1, .125, '25'), (.125, .445, '320')))]
    dim(ax, (X(0, ROOM_H), ROOM_H), (room, ROOM_H), 5, 8, f'{(room-X(0, ROOM_H))*1000:.0f}'); dim(ax, (X(0, 0), 0), (room, 0), -8, 8, f'{(room-X(0, 0))*1000:.0f}')
    s.bar(560, 24, 10); s.notes(['#Section through a window', 'Outside is to the left. Whole numbers are millimetres, decimals are metres. The outside line is the hull you see in the 3D model.', f'Hull zone {SKIN*1000:.0f} mm at the ceiling'+(f'. The wall leans {math.degrees(math.atan(lean)):.0f} degrees, so at the floor the zone is {(room-X(0, 0))*1000:.0f} mm deep. The lining is upright; the space behind it takes sill heaters and pipes.' if lean else ', the same at the floor.'), '#Order of work', '1. Pressure plate, frames and deck edge.', '2. Test at 152 kPa from inside.', '3. Blanket insulation and shield from outside.', '4. Inner insulation, services and lining.', '#Sums', 'S-002, steps 1 to 5 and 9.']); s.save(pdf)
def joints(pdf):
    s = Sheet('S-303', 'Window and deck joints', 5, 'Plan at a window, and the beam end at the hull'); a1 = s.view(30, 330, 645, 235, -1.62, -.42, 5)
    # plan cut through window at y=1.9; X along the wall, Y inwards
    a = a1; W2 = .45
    for x0, x1 in ((-1.6, -W2), (W2, 1.6)): rect(a, x0, 0, x1, .006, '#8fa3b3'); rect(a, x0, .006, x1, .1, '#f7e7c0', z=3, hatch='xx'); rect(a, x0, .1, x1, .125, INK); rect(a, x0, .575, x1, .600, '#b9a27a'); rect(a, x0, .445, x1, .535, '#f7e7c0', 'none', 0, 2, hatch='xx')
    for sg in (-1, 1): quad(a, [(sg*W2, .085), (sg*(W2+.06), .085), (sg*(W2+.06), .245), (sg*(W2+.04), .245), (sg*(W2+.04), .170), (sg*(W2+.02), .170), (sg*(W2+.02), .105), (sg*W2, .105)], INK, z=6); rect(a, sg*.8-.007, .125, sg*.8+.007, .415, '#39454f', z=6); rect(a, sg*.8-.11, .415, sg*.8+.11, .445, '#39454f', z=6); line(a, [(sg*W2, .245), (sg*(W2+.0), .600)], '#8a6d3b', .35, 6)
    rect(a, -W2, .02, W2, .04, '#a9d4ee', z=5); rect(a, -W2-.017, .108, W2+.017, .163, '#7fbfe6', z=6.5); rect(a, -W2-.037, .177, W2+.037, .232, '#7fbfe6', z=6.5)
    for sg in (-1, 1): [rect(a, sg*w, y, sg*(w+.02), y1_, '#c0301c', z=6.8) for w, y, y1_ in ((W2, .105, .108), (W2+.02, .170, .177))]; rect(a, sg*(W2-.01), .163, sg*(W2+.018), .177, '#c0301c', z=6.6); quad(a, [(sg*(W2-.012), .234), (sg*(W2+.038), .234), (sg*(W2+.038), .245), (sg*(W2+.058), .245), (sg*(W2+.058), .250), (sg*(W2-.012), .250)], '#8a94a0', z=7)
    dim(a, (-W2, .600), (W2, .600), 6, 8); dim(a, (-.8, .600), (.8, .600), 14, 8); dim(a, (.45, .600), (.8, .600), 6, 8); dim(a, (1.45, 0), (1.45, .1), -4, 7, '100'); dim(a, (1.45, .125), (1.45, .445), -4, 7, '320'); dim(a, (1.3, .0), (1.3, .600), 4, 7, '600')
    for tip, at, m in (((-.81, .37), (-1.5, .40), 'Frame F1'), ((-.49, .1), (-1.2, -.12), 'Coaming W1 60 x 160, two steps of 20 mm. Fillet welds 15 mm both sides'), ((-.46, .1065), (-.35, -.2), 'Seat: PTFE strip, 3 mm outside, 7 mm inside, and two seals, leak test port between'), ((-.47, .242), (-1.2, .30), 'Bolted frame, holds the panes without pressure'), ((.2, .125), (.55, -.12), 'Pressure panes 2 x 55 mm'), ((.1, .03), (.55, -.2), 'Debris pane 20 mm, changed from outside')): leader(a, tip, at, m, 2.4, ha='left')
    s.t(30, 566, 'Plan through a window  1:5', 10, w='bold')
    b = s.view(30, 22, 400, 285, -.12, -.9, 5); s.t(30, 310, 'Beam end at an upright hull  1:5', 10, w='bold')
    rect(b, 0, -.9, .006, .5, '#8fa3b3'); rect(b, .006, -.9, .1, .5, '#f7e7c0', z=3, hatch='xx'); rect(b, .1, -.9, .125, .5, INK)
    for y0, y1 in ((-.9, -.29), (0-.02, .5)): rect(b, .125, y0, .415, y1, '#dbe3ea', z=2.5); rect(b, .415, y0, .445, y1, '#39454f')
    rect(b, .125, -.265, .415, -.03, '#dbe3ea', z=2.6); rect(b, .415, -.40, .445, -.15, INK, z=5.5)
    rect(b, .125, -.03, 1.85, -.02, INK); rect(b, .125, -.02, 1.85, 0, '#d8c9a8'); rect(b, .445, -.265, 1.85, -.03, '#c9d6e2', z=3); rect(b, .445, -.277, 1.85, -.265, '#39454f'); rect(b, .125, -.290, .415, -.265, INK, z=5)
    quad(b, [(.445, -.02), (.575, -.02), (.445, .23)], '#8fa3b3', z=5); [rect(b, u, -.13, u+.01, -.03, INK, z=6) for u in (.95, 1.483)]
    b.add_patch(plt.Circle((1.2, -.15), .05, fc='w', ec=INK, lw=.8, zorder=7))
    for tip, at, m in (((.125, -.025), (.85, .38), 'Deck plate to hull plate: full strength weld, both sides'), ((.55, .05), (.85, .28), 'Bracket 130 x 250 x 15 above the deck'), ((.3, -.278), (.85, -.62), 'Ring girder RG1: web 290 x 25 in line with the beam flange, flange 250 x 30'), ((.3, -.1), (.85, -.54), 'Plate 14 mm under every frame, between deck and ring girder'), ((1.2, -.15), (.85, -.45), 'Holes up to 110 mm in the middle of the web, 0.50 m from the end, 0.30 m apart. Under tanks: middle half only'), ((.435, -.7), (.85, -.75), 'Frame of the deck below')): leader(b, tip, at, m, 2.4, ha='left')
    s.notes(['#Sizes', 'Whole numbers are millimetres, decimals are metres.', '#Load at this joint', f'Deck pulls {Q.Nt:.0f} kN per metre at design pressure. The frame above and the one below each bring {Q.V/1e3:.0f} kN.', 'The weld of deck to hull is the most important one in the ship. If it opens over 4.80 m, the ring girder holds the wall across the gap. A longer gap is not covered.', '#Glass', 'Either 55 mm pane holds full cabin pressure. The gap between them is watched by a pressure sensor (see set C).', '#Movement', 'The plate bows 6 mm between frames when the ship is filled with air. Lining and window trims have sliding joints of 10 mm.']); s.save(pdf)
def hall_columns(pdf):
    """S-130: columns and roof trusses of the vehicle hold and the cold store"""
    import basis as B, halls as HA; v, c = HA.VEH, HA.COLD; D = B.HALL_COL; vc, cc = B.HALL_COLS['Vehicle hold'], B.HALL_COLS['Cold store']
    H = [*[box(min(k*v['x0'], k*v['x1']), v['y0'], max(k*v['x0'], k*v['x1']), v['y1']) for k in (1, -1)], unary_union([box(-c['dock'], c['y0'], c['dock'], c['yd']), box(-c['x'], c['yd'], c['x'], c['y1'])])]; L = v['lift']; shaft = box(L[0]-1.2, c['y0'], L[1]+1.2, L[3]+1.6)
    s = Sheet('S-130', 'Columns of the big halls', 300, 'Vehicle hold and cold store, floor at -24 m, decks 25 to 28', where=(-24, unary_union(H))); b = T2(unary_union(H)).bounds; w, h = 540, 510; ax = s.view(22, 34, w, h, (b[0]+b[2])/2-w*.15+3, (b[1]+b[3])/2-h*.15, 300, z=-24)
    for g in H: draw(ax, T2(g), '#f6f7f9', INK, .5, 1)
    draw(ax, T2(shaft), '#dfe3e7', INK, .35, 1.2); label(ax, *t2(shaft.centroid.coords[0]), 'Freight lift', 2.2, SOFT); draw(ax, T2(box(-v['x1'], v['cross'][0], v['x1'], v['cross'][1])), '#eef0e6', 'none', .1, 1.1); [draw(ax, T2(box(min(k*31, k*41), v['y0'], max(k*31, k*41), v['y1'])), '#eef0e6', 'none', .1, 1.1) for k in (1, -1)]
    for k in (1, -1): label(ax, *t2((k*36, 184)), 'Road', 2.2, SOFT); label(ax, *t2((k*36, 212)), 'Road', 2.2, SOFT)
    x_ = 11.; R_ = [q for q in (-18.2, -11, 11, 18.2, 25.4, 32.6)]; [draw(ax, T2(box(q-1.5, 288, q+1.5, 318)), '#e6e2d8', SOFT, .13, 1.2) for q in R_]; label(ax, *t2((R_[4], 303)), 'Rack', 1.9, SOFT); label(ax, *t2((R_[0], 303)), 'Rack', 1.9, SOFT)
    n = 0
    def tr(a, b_, m): line(ax, [t2(a), t2(b_)], {'HT1': BLUE, 'HT2': RED, 'HT3': '#8d9aa5'}[m], .5 if m != 'HT3' else .25, 4, ls='-' if m != 'HT3' else (0, (6, 3)))
    for k in (1, -1):
        for y in vc['y']: tr((k*v['x0'], y), (k*v['x1'], y), 'HT1')
        [tr((k*q, v['y0']), (k*q, v['y1']), 'HT3') for q in (13., 21., *vc['x'], 36., 52.5, 61.)]
    for y in cc['y']: e = c['dock'] if y < c['yd']+.1 else c['x']; m = 'HT2' if e > 45 else 'HT1'; tr((-e, y), (e if y > L[3]+1.6 else L[0]-1.2, y), m); y < L[3]+1.6 and tr((L[1]+1.2, y), (e, y), m)
    [tr((q, c['y0']), (q, c['y1']), 'HT3') for q in (-34., -25., -17., -8.5, 0., 8.5, 34.)]; [tr((q, L[3]+1.6), (q, c['y1']), 'HT3') for q in (17., 25.)]; s.bar(40, 24, 300); s.bow(170, 25)
    for k in (1, -1):
        for q in (vc, cc):
            for x in q['x']:
                for y in q['y']: draw(ax, T2(box(k*x-D/2, y-D/2, k*x+D/2, y+D/2)), INK, INK, .13, 8); n += 1
    for i, y in enumerate(vc['y']): label(ax, *t2((73.5, y)), f'V{i+1}', 2.6, INK, 9)
    for i, y in enumerate(cc['y']): label(ax, *t2((54.5 if y < 285 else 46., y)), f'C{i+1}', 2.6, INK, 9)
    Y = [v['y0'], *vc['y'], v['y1']]; [dim(ax, t2((-73, a)), t2((-73, b_)), 3, 7) for a, b_ in zip(Y, Y[1:])]; Y = [c['y0'], *cc['y'], c['y1']]; [dim(ax, t2((-54, a)), t2((-54, b_)), 3, 7) for a, b_ in zip(Y, Y[1:])]
    X = [7., *vc['x'], 70.]; [dim(ax, *([t2((k*a, 172.5)), t2((k*b_, 172.5))] if k > 0 else [t2((k*b_, 172.5)), t2((k*a, 172.5))]), 3, 7) for k in (1, -1) for a, b_ in zip(X, X[1:])]; X = [-42., -8.5, 8.5, 42.]; [dim(ax, t2((a, 329.5)), t2((b_, 329.5)), -4, 7) for a, b_ in zip(X, X[1:])]
    label(ax, *t2((56, 226)), 'Vehicle hold, starboard half', 2.8, INK, 9); label(ax, *t2((-56, 226)), 'Vehicle hold, port half', 2.8, INK, 9); label(ax, *t2((-27, 279.5)), 'Cold store, dock', 2.8, INK, 9); label(ax, *t2((0, 304.7)), 'Avenue', 2.2, SOFT)
    y0 = s.table(548, 566, [('Mark', 18, 'l'), ('Part', 42, 'l'), ('Size, mm', 46, 'l'), ('Steel', 22, 'l')], [('CC1', 'Column, vehicle hold', 'tube 600 x 600 x 30', 'S355J2'), ('CC1', 'Column, cold store', 'tube 600 x 600 x 30', 'S355NL'), ('HT1', 'Truss across', 'chords 550 x 60', 'S690QL'), ('HT2', 'Truss across the dock', 'chords 700 x 70', 'S690QL'), ('HT3', 'Truss along, every 9 m', 'chords 250 x 40', 'S690QL')], size=7, head='Members')
    y1 = s.table(548, y0-18, [('Line of trusses', 42, 'l'), ('Span, m', 22, 'r'), ('Column, kN', 28, 'r'), ('Chord, kN', 28, 'r')], [(k, f"{q['span']:.1f}", f"{q['N']:,.0f}", f"{q['M']/Q.HT:,.0f}") for k, q in Q.HALLT.items()], size=7, head='Loads')
    s.t(548, y1-18, 'Section across the vehicle hold, 1:500', 10, w='bold'); a = s.view(545, y1-18-58, 140, 52, 3., -26., 500)
    draw(a, box(7, -24.4, 70, -24), '#39454f', INK, .1, 3); draw(a, box(7, -4.3, 70, -4), '#39454f', INK, .1, 3); [draw(a, box(q-.15, -24, q+.15, -4), '#39454f', INK, .1, 3) for q in (7, 70)]
    for z in (-4.6, -7.9): line(a, [(7, z), (70, z)], BLUE, .5, 5)
    q = np.linspace(7, 70, 22); [line(a, [(q[i], -7.9 if i % 2 else -4.6), (q[i+1], -4.6 if i % 2 else -7.9)], BLUE, .18, 5) for i in range(21)]
    for x in vc['x']: draw(a, box(x-D/2, -24, x+D/2, -8), INK, INK, .1, 6)
    draw(a, box(vc['x'][0]+.45, -11.9, vc['x'][1]-.45, -11.2), '#c7961a', INK, .1, 5); label(a, 36.3, -13.1, 'crane', 1.9, SOFT); label(a, 36.3, -22.4, 'road', 1.9, SOFT); label(a, 17, -6.2, 'deck 25', 1.9, SOFT); dim(a, (8.6, -24), (8.6, -8), 3, 6)
    s.notes(['#What this is', f'{n} columns carry decks 23 and 24 over the two widest halls. Without them the chords would be 92,000 and 164,000 mm².', '#Column CC1', 'Square tube in 90 mm of fire board, guard and cladding: 0.90 m outside. Yellow and black up to 2.0 m. Base plate 1200 x 1200.', '#Where they stand', 'Vehicle hold: on both sides of the 10 m road, clear of everything that stands there. Every parking bay opens between two columns. The outer row is the row that the model has today; its fourth column moves off the cross road to V4.', 'Cold store: at the edges of the avenue, 0.55 m clear of the racks.', '#Trusses', f'In the empty deck 25, {Q.HT} m between chord middles. Services may cross between the diagonals.', '#Sums', 'S-002, step 11. The floor below the columns is an open point.']); s.save(pdf)
def water_tanks(pdf):
    """S-131: floor girders and side frames of the two water tanks, and the way the weight goes down"""
    W = Q.TKW; XB = Q.XB; s = Sheet('S-131', 'Water tanks', 250, 'Floor at +4, roof at +18, starboard. Port is the mirror image', where=(4, unary_union([Polygon([(k*W['x0'], W['y0'])]+[(k*x, y) for y, x in W['outer']]+[(k*W['x0'], W['y1'])]) for k in (1, -1)])))
    ax = s.view(24, 330, 575, 220, 168., -93., 250); T = lambda x, y: (y, -x)          # bow to the right, starboard down, as on all plans
    P = lambda q: Polygon([T(*c) for c in q]); full = [(W['x0'], W['y0'])]+[(x, y) for y, x in W['outer']]+[(W['x0'], W['y1'])]; wet = [(W['xg'], W['y0'])]+[(x, y) for y, x in W['outer']]+[(W['x0'], W['y1']), (W['x0'], W['yg']), (W['xg'], W['yg'])]
    draw(ax, P(full), '#f1f2f4', INK, .5, 1); draw(ax, P(wet), '#dcecf6', INK, .35, 1.1); label(ax, *T(54, 189), 'Dry gallery', 2.4, SOFT)
    n = int((W['y1']-W['y0'])/Q.ST_); N = [0, 0]
    for i in range(n):
        y = W['y0']+Q.ST_*(i+.5); big = W['yg'] <= y < W['cells'][2]; N[big] += 1; line(ax, [T(Q.tank_in(y), y), T(Q.tank_hull(y), y)], RED if big else BLUE, .8 if big else .5, 5)
    for y in W['cells']: line(ax, [T(Q.tank_in(y+.01), y), T(Q.tank_hull(y), y)], INK, .7, 6)
    line(ax, [T(XB, W['y0']), T(XB, 303)], '#7a4a1e', .9, 7, ls=(0, (8, 3))); line(ax, [T(54.9, W['cells'][2]), T(54.9, W['y1'])], '#7a4a1e', .9, 7, ls=(0, (8, 3)))
    label(ax, *T(XB-1.6, 197), f'Wall under the tank, x {XB}', 2.4, '#7a4a1e', 9); label(ax, *T(53.2, 296), 'Wall at x 54.90', 2.4, '#7a4a1e', 9)
    for i, (a, b) in enumerate(zip((W['y0'], *W['cells']), (*W['cells'], W['y1']))): label(ax, *T(71.5 if i < 3 else 61., (a+b)/2), f'Cell {i+1}', 3.2, INK, 9); dim(ax, T(95, a), T(95, b), -3, 7)
    for y in (180., 270.): label(ax, *T(76 if y < 200 else 73.5, y+3.), 'TG1' if y < 200 else 'TG2', 2.4, BLUE if y < 200 else RED, 9)
    dim(ax, T(W['x0'], 168.8), T(XB, 168.8), 3, 7); dim(ax, T(XB, 168.8), T(80, 168.8), 3, 7); s.t(30, 552, 'A  Tank floor, girders, 1:250', 10, w='bold'); s.bar(40, 340, 250); s.bow(180, 340)
    Y0, y_ = 24, 206.; a = s.view(24, Y0, 330, 262, 45., -26.5, 200); s.t(30, 290, f'B  Section at y {y_:.0f}, over the vehicle hold, looking to the bow, 1:200', 10, w='bold'); xh = Q.tank_hull(y_); G = Q.TG1.h/1e3
    draw(a, box(W['xg'], 4, xh, W['water']), '#dcecf6', 'none', .1, 1); draw(a, box(W['x0'], 3.7, xh+.1, 4), '#39454f', INK, .1, 5); draw(a, box(W['x0'], 18, xh, 18.3), '#39454f', INK, .1, 5); draw(a, box(W['xg'], 4, xh, 4+G), '#a9c6dd', BLUE, .3, 4); label(a, 80.5, 4+G/2, 'Girder TG1 on the floor', 2.2, BLUE, 9)
    draw(a, box(xh-2., 4+G, xh, 18), '#a9c6dd', BLUE, .3, 4); draw(a, box(W['xg']-Q.TF2.h/1e3, 4, W['xg'], 18), '#a9c6dd', BLUE, .3, 4); label(a, xh-1, 13, 'TF1', 2.2, BLUE, 9); label(a, W['xg']-2.6, 11, 'TF2', 2.2, BLUE, 9); line(a, [(W['xg'], W['water']), (xh-2., W['water'])], BLUE, .35, 6); label(a, 74, W['water']+.9, f"Water level +{W['water']}", 2.2, BLUE, 9)
    for z, m in ((0., 'Deck 23'), (-4., 'Deck 24')): draw(a, box(45.5, z-.3, 98, z), '#39454f', INK, .1, 3); label(a, 50.5, z+1.6, m, 2.2, SOFT, 9)
    draw(a, box(XB-.18, -4, XB+.18, 3.7), '#c98f5a', '#7a4a1e', .3, 6); draw(a, Polygon([(XB-.2, -4.3), (XB+.2, -4.3), (70.2, -8), (69.8, -8)]), '#c98f5a', '#7a4a1e', .3, 6); draw(a, box(69.7, -24, 70.3, -8), '#c98f5a', '#7a4a1e', .3, 6); draw(a, box(45.5, -8.3, 70, -8), RED, RED, .1, 5); draw(a, box(45.5, -24.4, 70.3, -24), '#39454f', INK, .1, 3)
    for z in (-4.6, -7.9): line(a, [(45.5, z), (69.6, z)], SOFT, .3, 4)
    q = np.linspace(45.5, 69.6, 10); [line(a, [(q[i], -7.9 if i % 2 else -4.6), (q[i+1], -4.6 if i % 2 else -7.9)], SOFT, .15, 4) for i in range(9)]
    label(a, 56, -16, 'Vehicle hold', 2.8, SOFT, 9); label(a, 74.2, -6.1, 'SB1', 2.4, '#7a4a1e', 9); label(a, 76.2, -16, 'Columns CC1 in the wall', 2.2, '#7a4a1e', 9); label(a, 58, -9.4, 'DP20, floor of deck 25', 2.2, RED, 9); label(a, 62.2, 1.9, 'PB1', 2.4, '#7a4a1e', 9)
    dim(a, (W['xg'], 20.2), (XB, 20.2), 3, 7); dim(a, (XB, 20.2), (xh, 20.2), 3, 7); dim(a, (47.5, -24), (47.5, -8), 3, 7); dim(a, (47.5, 4), (47.5, 18), 3, 7)
    y0 = s.table(372, 290, [('Mark', 16, 'l'), ('Part', 72, 'l'), ('Size, mm', 92, 'l'), ('Steel', 22, 'l')], [('TG1', f'Floor girder every {Q.ST_:.1f} m, {N[0]} in each tank', f'{Q.TG1.h:.0f} deep, web {Q.TG1.tw}, flanges {Q.TG1.bf} x {Q.TG1.tf}', 'S690QL'), ('TG2', f'The same, y 246 to 276, {N[1]} in each tank', f'{Q.TG2.h:.0f} deep, web {Q.TG2.tw}, flanges {Q.TG2.bf} x {Q.TG2.tf}', 'S690QL'), ('TF1', 'Frame on the hull side, every 4.0 m', f'{Q.TF1.h:.0f} deep, web {Q.TF1.tw}, flanges {Q.TF1.bf} x {Q.TF1.tf}', 'S690QL'), ('TF2', 'Frame on inner wall and cell walls, every 4.0 m', f'{Q.TF2.h:.0f} deep, web {Q.TF2.tw}, flanges {Q.TF2.bf} x {Q.TF2.tf}', 'S690QL'), ('TS1', 'Floor stiffener every 0.80 m', 'T 225 x 14 + 200 x 25 on 20 plate', 'S355J2'), ('F1', 'Stringer on the hull side every 0.80 m', 'T 290 x 14 + 220 x 30 on 25 plate', 'S690QL'), ('PB1', f'Wall at x {XB}, decks 23 and 24', '25 plate, 40 round sleeves from y 246 to 276, F1 every 1.60 m', 'S690QL'), ('SB1', 'Sloping plate in deck 25, y 176 to 262', '25 plate, F1 every 1.60 m', 'S690QL'), ('LB2', 'Wall at x 54.90, y 276 to 306', '10 plate, T 120 x 10 + 100 x 12', 'S355J2'), ('CC1', 'Column in the wall at x 70, every 3.20 m', 'tube 600 x 600 x 30', 'S355J2'), ('CC2', 'The same, on both sides of the three doors', 'tube 600 x 600 x 40', 'S690QL')], size=7, head='Parts')
    s.table(372, y0-16, [('y', 14, 'r'), ('Outer span, m', 28, 'r'), ('Free end, m', 26, 'r'), ('Moment, kNm', 28, 'r'), ('On hull, kN/m', 28, 'r'), (f'On x {XB}, kN/m', 36, 'r'), ('Girder', 18, 'l'), ('Used', 14, 'r')], [(f"{q['y']:.0f}", f"{q['hull']-XB:.1f}", f"{XB-q['inner']:.1f}" if not q['Ri'] else f"{54.9-q['inner']:.1f}", f"{max(q['Mn'], q['Mp']):,.0f}", f"{q['Rh']:,.0f}", f"{q['Rb']:,.0f}", q['g'].name, f"{q['util']*100:.0f} %") for q in Q.TANKG], size=7, head='Loads along the tank, with factors')
    up = -min(q['Rh'] for q in Q.TANKG); y_ = 146; i = next(i for i, l in enumerate(Q.LINES) if l.startswith('#12')); s.t(372, y_, 'Working', 10, w='bold'); y_ -= 7
    for m in itertools.takewhile(lambda l: not l.startswith('#'), Q.LINES[i+1:]):
        for l in textwrap.wrap(m, 132): s.t(372, y_, l, 8, va='top'); y_ -= 4.5
        y_ -= 1.8
    if y_ < 18: print('TANK WORKING OFF THE SHEET', y_)
    s.notes(['#What this is', f"Each tank holds {Q.W_TANK:,.0f} t of water, {Q.HW:.1f} m deep: {Q.WA:.0f} kPa on the floor, eight times a plant room. The working is at the bottom right.", '#How it stands', f'The decks below have one wall that runs along the whole tank, at x {XB}. The girders rest on it and on the hull. Inboard of it they are free and carry the inner wall.', f'Between y 246 and 276 the free end is so long that the hull holds the girders down there, with up to {up:,.0f} kN/m.', '#Over the vehicle hold', 'The sloping plate SB1 leads the load past the roof trusses into the wall of the hold.', '#Compared with the 3D model', 'The model shows the girders, frames and wall columns in these sizes. It does not show the sloping plate SB1. Pipes pass the girders through holes at mid depth. Drain holes of 0.24 m at the floor every 4 m: round, at least 1 m from the walls that carry the girder.', '#Open', 'Waves in the tank when the ship pushes sideways. Welds and fatigue. The wall at x 66.65 aft of y 202.85 and forward of the bulkhead is a party wall today and has to become PB1, with frames round its doors. What carries the load below -24, and below -8 forward of the hold. In the model the columns CC1 stand 0.34 m proud of the wall at x 70.']); s.save(pdf)
def sections(pdf):
    s = Sheet('S-304', 'Steel sections', 5, 'Every frame and beam, cut across'); L = [Q.F1, Q.WF1, Q.RG, Q.RB, Q.LB, Q.LB2, Q.ST, *Q.DB]; x, y = 40, 330
    for i, b in enumerate(L):
        w = 150 if b.bp >= 600 else 92; 
        if x+w > 680: x, y = 40, 60
        a = s.view(x, y, w, 200, -w*.005/2, -.05, 5); c = '#39454f' if b.steel is STEEL_HULL else '#5b7488'; k = 1/1000; bp = min(b.bp, 640)*k/2
        rect(a, -bp, 0, bp, -b.tp*k, c); rect(a, -b.tw*k/2, 0, b.tw*k/2, b.hw*k, c); rect(a, -b.bf*k/2, b.hw*k, b.bf*k/2, (b.hw+b.tf)*k, c); dim(a, (-max(b.bf/2, 40)*k, 0), (-max(b.bf/2, 40)*k, (b.hw+b.tf)*k), 5, 7, f'{b.hw+b.tf:.0f}'); dim(a, (-b.bf*k/2, (b.hw+b.tf)*k), (b.bf*k/2, (b.hw+b.tf)*k), 4, 7, f'{b.bf:.0f}')
        s.t(x+w/2, y+192, b.name, 11, w='bold', ha='center'); s.t(x+w/2, y+186, f'T {b.hw} x {b.tw} + {b.bf} x {b.tf} on {b.tp:.0f}', 6.6, ha='center'); s.t(x+w/2, y+2, f'I {b.I/1e6:.0f} x 10⁶ mm⁴', 6.6, ha='center'); s.t(x+w/2, y-3, f'Z {b.Zf/1e3:.0f} x 10³ mm³, {b.kg:.0f} kg/m', 6.6, ha='center'); x += w+5
    s.notes(['#Notes', 'Sizes in millimetres. Drawn with the plate at the bottom.', 'Plate width shown is the part that works with the section: what is left between windows for hull frames, 400 mm for deck beams.', 'Dark: S690QL. Light: S355J2.', 'All are welded from plate, so sizes can change without new rolls.', 'Values of I and Z include the plate.']); s.save(pdf)
@functools.lru_cache(None)
def tonnage(z):
    d = DK[z]; f = FR.frame(z); lean = 1/math.cos(math.atan(.275)) if 38 < z < 86 else 1.; e = sum(math.dist(*q) for q in f['edge']); pl = unary_union([d.plate, *[r.fp for r in d.rooms if r.h < 5]]).area; kg = {b.name: b.kg for b in Q.DB}; nf = {k: sum(q[0] == k for q in f['frames']) for k in ('F1', 'WF1')}
    hull = e*4*lean*25*7.85; fr = (nf['F1']*Q.F1.kg+nf['WF1']*Q.WF1.kg)*4*lean+e*Q.RG.kg; W_ = (10, Q.LB2.kg) if 38 < z < 86 else (8, Q.LB.kg); deck = pl*(78.5+Q.ST.kg/.533); bm = sum(kg[b[0]]*math.dist(b[1], b[2]) for b in f['beams'])+sum(math.dist(g[1], g[2])*kg['DB4'] for g in f['girders'])+len(f['pillars'])*39*3.7; wl = d.wall.area/.3*ROOM_H*(W_[0]*7.85+W_[1]/.533); nw = sum(len(r.wins) for r in d.rooms); win = sum((2*(.96+1.41*k)*160*60*7.85e-3+(2*.055*.96*1.41+.02*.9*1.35)*k*2480) for r in d.rooms for _ in r.wins for k in [min(1.6, lean)])
    return dict(deck=d.no, plate=pl, wall=e, F1=nf['F1'], WF1=nf['WF1'], **{b.name: sum(q[0] == b.name for q in f['beams']) for b in Q.DB}, pillars=len(f['pillars']), windows=nw, hull=hull/1000, frames=fr/1000, decks=deck/1000, beams=bm/1000, walls=wl/1000, glass=win/1000, total=(hull+fr+deck+bm+wl+win)/1000, tie=FR.tie(z))
def schedule(pdf):
    s = Sheet('S-501', 'Steel by deck', 'No scale', 'Counts and weights, from the framing plans'); T = [tonnage(z) for z in sorted(DK, reverse=True)]; H = [('Deck', 12, 'c'), ('Floor m²', 20, 'r'), ('Outer wall m', 24, 'r'), *[(k, 13, 'r') for k in ('F1', 'WF1', 'DB1', 'DB2', 'DB3', 'DB4', 'DB5', 'DB6')], ('Pillars', 16, 'r'), ('Windows', 18, 'r')]; H2 = [('Deck', 12, 'c'), *[(k, 21, 'r') for k in ('Hull plate', 'Frames', 'Deck plate', 'Beams', 'Bulkheads', 'Windows')], ('Total t', 22, 'r'), ('kg/m² floor', 25, 'r')]; H3 = [('Deck', 12, 'c'), ('Lines tied', 24, 'r'), ('Tie stress, MPa', 32, 'r')]
    k1 = ['deck', 'plate', 'wall', 'F1', 'WF1', 'DB1', 'DB2', 'DB3', 'DB4', 'DB5', 'DB6', 'pillars', 'windows']; k2 = ['deck', 'hull', 'frames', 'decks', 'beams', 'walls', 'glass', 'total']; tot = {k: sum(t[k] for t in T) for k in (*k1, *k2)}; tot['deck'] = 'All'; n = lambda v: f'{v:,.0f}' if not isinstance(v, str) else v
    s.table(30, 545, H, [[n(t[k]) for k in k1] for t in (*T, tot)], 7.5, head='Members'); s.table(30, 400, H2, [[n(t[k]) for k in k2]+[n(t['total']*1000/t['plate'])] for t in (*T, tot)], 7.5, head='Weight, tonnes'); s.table(250, 400, H3, [[t['deck'], f"{t['tie']:.0%}", f"{Q.tie/t['tie']:.0f}" if t['tie'] > .2 else 'open'] for t in T], 7.5, head='Load paths')
    s.t(330, 393, 'Lines tied: how many lines across the ship meet no gap in the deck.\nThe target is that every line is tied, straight or round an opening.\n\nTie stress: the pull of the whole hull side on the part of the deck\nthat runs through, 10 mm plate, design pressure. Limit 355 MPa.\nPeaks at the corners of openings are not in it. Open: hangar bays\nand the vehicle hold leave no deck to tie the hull.', 8, va='top')
    s.notes(['#Notes', 'Weights are of steel and glass in the parts of the ship that have rooms, with no allowance for welds, brackets and waste. Add 8 %. Where the hull leans more than in the tower, windows and plate get longer: glass up to 14 % more.', 'The big hangar rooms, the reactor hall, the garden and the 34 levels without rooms are not in it.', 'The same table: cad/schedules/steel.csv.']); s.save(pdf)
    write_csv('steel', list(T[0]), [[round(v, 2) if isinstance(v, float) else v for v in t.values()] for t in T])
OPEN = [('Hangar bays cut decks 35 and 36', 'Bays A and B are 18 m high, so these two decks exist only at the ends and on the island between the bays. The hull sides there have no deck to tie them. Deep ring frames round the bays, joined by a girder at the bay ceiling, have to do it. Not designed.', 'Structure'),
 ('The pond of the garden cuts deck 23', 'The basin is 1.25 m deep and about 170 m² (x 20.5 to 38.7 starboard, y 233.4 to 245.5). No deck beam can cross it. Its bottom needs its own shallow beams, 170 mm from the ceiling of the four crop halls below, and carries 200 t of water.', 'Structure'),
 ('Cargo wells cut deck 23', 'Between y 281 and 346 deck 23 is a strip beside the wells and cannot tie the hull. Deck 24 and the floor of the hold, 4 m above and below, take its share: twice the load in 10 mm plate, 122 MPa. The strip has to span between them, 65 m of edge.', 'Structure'),
 ('Pressure bulkheads on decks 23 and 24', 'Their lines are fixed now: across the ship at y 202.85, 280.85 and 346.55, and along it 66.65 m to each side (source/shaping.py, BULKHEAD). In the outer ring they step to the nearest party wall, along the wall of the corridor (cad/bulkhead.py). The doors where corridors cross them are not in the 3D model.', 'Modeller'),
 ('Columns of the big halls stand on nothing yet', 'Two rows of columns in the vehicle hold and two in the cold store carry decks 23 and 24 (S-130). Each brings up to 15,000 kN into the floor at -24 m. The hangar bays lie below part of the vehicle hold; what takes the load from there down is not designed.', 'Structure'),
 ('Openings at the roots of the aft pylons', 'The way into the drive halls cuts an opening about 7 m wide and 6 to 10 m high through the hull side and one through the nacelle skin. The pylon carries the thrust of the nacelle through this spot: not calculated.', 'Structure, modeller'),
 ('Shield tank, cistern, propellant: what is left', 'S-132 and S-133 size what carries them. Open: joints, waves, the levels below the cistern, what carries the rack of the oxygen drums, and where the field plates sit that pull on 167,000 t of water. The 3D model still shows other columns.', 'Structure, modeller'),
 ('Drive halls and engine plants', 'Ten coil rings 26 m across in each nacelle, turbopumps up to 22 m long and tanks 9.6 m across on decks 15 and 35. Their weights are not known and their floors are not designed.', 'Structure'),
 ('Water tanks at +4: what is left', 'Each tank holds 36,000 t of water. Floor girders, side frames and the way down over the vehicle hold are on S-131. Open: waves in the tank, the wall at 66.65 m aft of y 202.85, and what carries the load below the hold.', 'Structure, modeller'),
 ('Fore stores and other halls under deck 24', 'The fore stores are 16 m wide the short way and get trusses HT3 with no columns. Garden, fabrication hall and heat halls are not checked for load from above.', 'Structure'),
 ('Compartments on decks 23 and 24 have no pressure floor or roof', 'The bulkheads PB1 stand between the floor of deck 24 and the ceiling of deck 23. A compartment holds pressure only if that floor and ceiling do too: beams RB1 every 1.60 m, 6 m of span at most, in place of deck beams. The garden stands open on deck 23 and has to be a compartment of its own.', 'Structure, architecture'),
 ('Pressure bulkheads are thicker than the walls they replace', 'PB1 with lining and fire wool is 400 mm thick (A-501), the plans of decks 23 and 24 have 300. The rooms on one side lose 100 mm.', 'Architecture, modeller'),
 ('Hull that stands clear of the rooms', 'On deck 13 about 180 m of the 451 m of hull line, on decks 35 and 36 about 190 m each and on deck 1 about 80 m have no room behind them, so no deck edge holds the frames. They need longer frames or a deck strip out to the hull.', 'Structure'),
 ('Walls below decks 6 aft, 13, 24 and 36', 'The reactor housing, the tower, the equator and the hangar island each stand on a level that is not designed. Weight comes down there and the pull of the pressure on the roof goes up: 850 kN per metre of corridor wall in the tower.', 'Structure'),
 ('Steps of the walls in the tower', 'The party walls carry the load across a step of 1.10 m a deck. Rooms without a party wall in line need a frame there instead. Their places have not been checked one by one.', 'Structure'),
 ('Hangar bays A and B stand up to 3.8 m outside the hull at their floor', 'At z -60 the hull has already drawn in: 73 m² of bay A and 54 m² of bay B lie outside it (S-138). Four metres higher it is 46 and 48 m², from z -44 up nothing. The bays have to get narrower at the bottom, or the hull wider.', 'Modeller'),
 ('Roofs and sideways thrust', 'Roof beams RB1 are sized but on no plan. Sideways thrust of 0.5 m/s² has to go through the party walls as shear; it is 5 % of the weight and not checked.', 'Structure'),
 ('Where the pressure bulkheads go in the tower and the reactor housing', 'An ordinary deck cannot hold pressure on one side, so upright bulkheads must divide the ship. They need doors that shut by themselves and a stair on both sides. Size PB1 is ready.', 'Architecture, fire'),
 ('Structure of the garden, reactor hall, cargo hold, vehicle hold, engine halls and hangar bays', 'Rooms 16 to 64 m high have no deck to tie their walls. They need their own deep frames or curved walls, and the garden ceiling a pressure floor above or full pressure on both sides.', 'Structure'),
 ('The ship as one beam', 'Bending and twisting under thrust, and the mounts of the four thrusters, have not been checked. The spine is the narrowest part.', 'Structure'),
 ('Fatigue and cracks in S690 steel', 'Every loss and return of cabin pressure is a load cycle. Needs a number of cycles, a crack growth check and inspection intervals for the deck edge weld.', 'Owner'),
 ('Beams 170 mm into the ceiling void', 'Beams DB5 and DB6 over long rooms leave 130 mm of clear height above the ceiling, and stand 0.80 m apart over the longest spans. Ducts must run between them or pass below at 3.52 m. Clash check with set M follows.', 'Mechanical'),
 ('Pillars', 'No room has a pillar. Twelve stand under 24EN107 and 24EN123, eleven under the bridge, all in levels that are not designed yet.', 'Structure')]
if __name__ == '__main__':
    load(); prep(); FR.lines(); write_csv('open_S', ['item', 'why', 'decision'], OPEN); [(FR.frame(z), tonnage(z)) for z in DK]
    sec = ('line', (-30., 203.), (30., 203.))
    K.run('S', 'Structural', [('S-001', checks, ()), ('S-002', calculation, ()), *[q for n, z, nm, c in deck_sheets('S') if n != 'S-130' for q in [(n, framing_plan, (n, z, nm, c))]+([('S-130', hall_columns, ()), ('S-131', water_tanks, ()), ('S-132', steel_big.shield, ()), ('S-133', steel_big.propellant, ())] if n == 'S-129' else [])], ('S-301', wall_sheet, ('S-301', 'Hull wall of the tower', 'Section at a window, decks 3 to 13', .275, sec)), ('S-302', wall_sheet, ('S-302', 'Hull wall, decks 23 and 24', 'Section at a window', 0., ('line', (-90., 240.), (90., 240.)))), ('S-303', joints, ()), ('S-304', sections, ()), ('S-501', schedule, ())], procs=2)
