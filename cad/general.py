"""General sheets: cover and index, design basis, outside views, long section, zoning.   usage: python general.py [sheet numbers...]   -> pdf/G.pdf"""
import sheet as K; from sheet import *
import textwrap, basis as B, outside, areas; from areas import STATS
from collections import Counter
def halls(): return [q for q in json.load(open(f'{HERE}/../bevy_demo/assets/ships/space_plan.json')) if q.get('built')]
CUT_H, BEH_H = '#b9d8cd', '#e3eee9'      # big halls: cut by the centre line; behind it
def section(pdf):
    s = Sheet('G-020', 'Long section', 1000, 'On the centre line, looking to port. Decks 4.00 m apart', where=('line', (0, -500), (0, 500))); k = 1000
    for (ox, oy, y0, h, lo, hi, nm) in ((130, -82, 330, 235, 130, 400, 'Forward half'), (-500, -90, 60, 235, -500, 130, 'Aft half')):
        a = s.view(20, y0, 664, h, ox, oy, k); hl = G.outline(G.cut(0, .37)); draw(a, hl, '#f4f0ea', '#8a8f94', .35, 1); draw(a, hl, 'none', '#d2c8b6', 0, 1.1, hatch='////')
        for z in range(-72, 100, 4): lv = z in DK and (y0 > 200 or z in (80, 76, 72, 68, 0)); a.plot([ox, ox+664*k/1000], [z, z], c='#9aa6af' if lv else '#d5dbdf', lw=.4 if lv else .2, ls=(0, (6, 3)), zorder=1.2); lv and s.t(23, y0+(z-oy)*1000/k+.2, f'Deck {DK[z].no}  {z:+d}', 5.5, bbox=dict(fc='w', ec='none', pad=.4))
        for q in sorted(halls(), key=lambda q: -min(abs(p[0]) for p in q['outline'])):
            P_ = Polygon(q['outline']); cut = P_.intersection(LineString([(0, -600), (0, 600)])); port = P_.centroid.x < -1 and P_.bounds[2] > -10
            if cut.is_empty and not port: continue
            u0, u1 = (min(l.bounds[1] for l in getattr(cut, 'geoms', [cut])), max(l.bounds[3] for l in getattr(cut, 'geoms', [cut]))) if not cut.is_empty else (P_.bounds[1], P_.bounds[3])
            draw(a, box(u0, q['floor'], u1, q['top']), BEH_H if cut.is_empty else CUT_H, INK, .13, 1.5 if cut.is_empty else 1.6)
            if max(u0, ox) < min(u1, ox+664) and u1-u0 > 20: a.text((max(u0, ox)+min(u1, ox+664))/2, q['top']-3.2 if q['name'] == 'Jump drive' else (q['floor']+q['top'])/2+(4 if q['floor'] < 2 < q['top'] else 0), q['name'], fontsize=5.5, ha='center', va='center', zorder=6, bbox=dict(fc='w', ec='none', pad=.5, alpha=.8), clip_on=True)
        for z, d in DK.items():
            for g, c_, h_ in [(d.hall, HALLC, HALL_H)]+[(r.fp, '#bcd3ea', min(r.h, 14)) for r in d.rooms]:
                for q in polys(g):
                    x = q.intersection(LineString([(0, -600), (0, 600)]))
                    for l in getattr(x, 'geoms', [x]):
                        if l.is_empty or l.length < .2: continue
                        u = [p[1] for p in l.coords]; draw(a, box(min(u), z, max(u), z+h_), c_, INK, .13, 3)
        for n, kd, b, z0, z1, st in G.shafts():
            if kd != 'lift 2': draw(a, box(b.bounds[1], z0, b.bounds[3], z1+3), '#e8b9ae' if kd == 'stair' else '#f1d6a8', INK, .13, 3.5)
        a.set_xlim(ox, ox+664*k/1000); s.t(24, y0+h-6, nm+', 1:1000', 10, w='bold')
    s.bar(36, 22, 1000); s.bow(200, 24); y = s.key([('#bcd3ea', INK, None, 'Room cut by the section'), (HALLC, INK, None, 'Corridor'), ('#e8b9ae', INK, None, 'Stairs'), ('#f1d6a8', INK, None, 'Lift shaft'), (CUT_H, INK, None, 'Big hall cut by the section'), (BEH_H, INK, None, 'Big hall behind it, to port'), ('#f4f0ea', '#c9bfae', '////', 'Inside the hull, nothing designed yet')], 566); s.notes(['#How the zones join', 'Stairs A and lifts: bridge to flight control, decks 1 to 36.', 'Stairs B: decks 3 to 13, 23 and 24. Stairs C: decks 7 to 13, 23 and 24.', 'Spine: 414 m walk on deck 23 from the bow half to the aft lifts.', 'Aft stairs and lifts: deck 23 up to the reactor housing, decks 3 to 6.', 'Hangar stairs: decks 35, 36 and 38.', 'Decks 14 to 22 and 25 to 34 have big halls and the ways to them, but no rooms.'], y-6); s.save(pdf)
def zoning(pdf):
    s = Sheet('G-030', 'Use of space, proposed', 'No scale', 'What could fill the rest of the hull. Decks and big halls in blue are modelled'); Z = [-72, -64, -48, -32, -20, -8, 0, 8, 20, 32, 40, 52, 64, 76, 88]; k = 4700; w, h = 217, 100
    for i, z in enumerate(Z):
        x, y = 16+(i % 3)*224, 470-(i//3)*111; a = s.view(x, y, w, h, -505, -230, k); hl = G.hull(z); [draw(a, T2(hl.intersection(b)), G.ZONES[n][1], '#7a7f85', .05, 2) for n, b in G.zone_boxes(z)]; draw(a, T2(hl), 'none', INK, .13, 3)
        if z in DK: draw(a, T2(DK[z].plate), '#1f4e79', '#1f4e79', .05, 4)
        [draw(a, T2(Polygon(q['outline'], q['holes'])), '#6f9cc4', '#1f4e79', .13, 3.5) for q in halls() if q['floor'] <= z < q['top']]
        s.t(x+3, y+h-6, f'Deck {round((92-z)/4)}, level {z:+d}', 8, w='bold')
    tot = {}; [tot.__setitem__(n, tot.get(n, 0)+a) for q in STATS.values() for n, a in q['zones'].items()]; y = 566; s.t(695, y, 'Proposed zones', 10, w='bold', va='top'); y -= 9; import textwrap
    for n, (m, c, u) in enumerate(G.ZONES):
        s.p.add_patch(plt.Rectangle((695, y-4.5), 8, 4.5, fc=c, ec=INK, lw=.5)); s.t(706, y, f'{m}: {tot.get(n, 0):,.0f} m²', 7.5, w='bold', va='top'); y -= 4.6
        for l in textwrap.wrap(u, 56): s.t(706, y, l, 6.5, va='top'); y -= 3.4
        y -= 3.4
    s.p.add_patch(plt.Rectangle((695, y-4.5), 8, 4.5, fc='#1f4e79', ec=INK, lw=.5)); s.t(706, y, 'Decks, designed and modelled', 7.5, w='bold', va='top'); y -= 8; s.p.add_patch(plt.Rectangle((695, y-4.5), 8, 4.5, fc='#6f9cc4', ec=INK, lw=.5)); s.t(706, y, 'Big halls, designed and modelled', 7.5, w='bold', va='top'); s.notes(['Areas are floor area if every 4 m level had a floor. Tanks and engine rooms would have far fewer.'], y-12); s.bow(20, 22); s.save(pdf)
def ga(pdf):
    k = 2000; s = Sheet('G-010', 'General arrangement', k, 'Side, top and front, seen from outside'); X = 90
    def v(y, w, h, ox, oy, axis, sg, x=X): a = s.view(x, y, w, h, ox, oy, k, kind='outside'); a.add_collection(LineCollection(outside.lines(axis, sg), colors=INK, linewidths=.1/.3528, capstyle='round')); return a
    a = v(425, 540, 135, -520, -110, 0, 1); dim(a, (-500, -73.2), (500, -73.2), -8, 8); dim(a, (500, -73.2), (500, 132.25), -6, 8); s.t(24, 548, 'Starboard side', 11, w='bold')
    a = v(190, 540, 222, -520, -222, 2, 1); dim(a, (-500, -195.75), (-500, 195.75), 7, 8); s.t(24, 400, 'Top', 11, w='bold')
    a = v(48, 240, 130, -240, -100, 1, 1, X+150); dim(a, (-195.75, -73.2), (195.75, -73.2), -7, 8); s.t(24, 165, 'Front', 11, w='bold'); s.bar(36, 22, k); s.bow(250, 24)
    s.notes(['#Overall size', 'Length 1000.0 m', 'Width over nacelles 391.5 m', 'Height, keel to mast 205.4 m', f'{len(G.D["rooms"])} rooms on {len(DK)} decks', '#How this is drawn', 'Every line is an edge of the hull model that can be seen from that side. Lines hidden behind other parts are removed. The lines are vectors, so you can zoom in or snap to them.']); s.save(pdf)
ORDER = 'GASMPFETC'
def others(): return [json.load(open(f'{OUT}/{d}.json')) for d in ORDER if d != 'G' and os.path.exists(f'{OUT}/{d}.json')]
def cover(pdf):
    s = Sheet('G-000', 'Cover and areas', 'No scale', 'What is in the set, and what is in the ship'); s.t(30, 545, 'ISV PERIHELION', 34, w='bold'); s.t(30, 531, f'Concept drawing set, issue {K.ISSUE}', 16)
    T = {k: sum(q[k] for q in STATS.values()) for k in ('hull', 'rooms', 'halls', 'cores', 'free')}; n0 = lambda v: f'{v:,.0f}'
    rows = [(d.no, NAMES.get(z, ''), f'{z:+d}', n0(q['hull']), len(d.rooms), n0(q['rooms']), n0(q['halls']), n0(q['free']), f"{q['walk'][0][0]:.0f} m" if q['walk'] else '-', ' + '.join(str(w[2]) for w in q['walk']) if q['walk'] else '-') for z in sorted(DK, reverse=True) for d, q in [(DK[z], STATS[z])]]
    o = [q for z, q in STATS.items() if z not in DK]; rows += [('', f'{len(o)} other levels', '', n0(sum(q['hull'] for q in o)), 0, 0, 0, n0(sum(q['free'] for q in o)), '-', '-'), ('', 'Total', '', n0(T['hull']), len(G.D['rooms']), n0(T['rooms']), n0(T['halls']), n0(T['free']), '', '')]
    y = s.table(30, 508, [('Deck', 14, 'c'), ('Name', 40, 'l'), ('Level', 16, 'r'), ('Hull m²', 26, 'r'), ('Rooms', 18, 'r'), ('Room m²', 24, 'r'), ('Corridor m²', 26, 'r'), ('Not designed m²', 32, 'r'), ('Longest walk', 28, 'r'), ('Stairs', 18, 'c')], rows, 7.5, head='Floor area by deck')
    s.t(30, y-10, f"Rooms, corridors, stairs and lifts fill {100*(T['rooms']+T['halls']+T['cores'])/T['hull']:.1f}% of the floor area the hull could hold.", 10, w='bold', c='#a8321f')
    bh = [q for q in json.load(open(f'{HERE}/../bevy_demo/assets/ships/space_plan.json')) if q.get('built')]; s.t(30, y-18, f"{len(bh)} big halls add {sum(q['area'] for q in bh):,.0f} m² of floor. They fill {sum(q['volume'] for q in bh)/T['hull']/4*100:.0f}% of the volume of the hull.", 10, w='bold', c='#a8321f')
    s.table(300, 508, [('Set', 14, 'c'), ('Discipline', 60, 'l'), ('Sheets', 22, 'r'), ('File', 24, 'l')], [('G', 'General', 5+len(points()[0]), 'G.pdf')]+[(q['id'], q['name'], len(q['sheets']), q['id']+'.pdf') for q in others()], 9, head='Drawings')
    s.notes(['#How to read these', 'All sizes are in metres unless a note says millimetres. Print at A1 for the scales to be true.', 'The key plan above the title block marks in red which part of the ship a sheet shows.', 'Bow is to the right on every plan. Grid lines give metres from the middle of the ship: + is towards the bow, S is starboard, P is port.', 'Deck n has its floor at 92 - 4n metres.', 'Letters and numbers along the frame name the zones of a sheet, so a comment can say "M-108, C4".', '#One model', 'The drawings, the game, the website and the CAD files are made from the same plan, so they agree.', 'Every line is a vector. There are no pictures on the sheets.', '#Status', 'Concept. Sizes come from first-order calculations after the codes named on G-002. Nothing is certified.', 'What is still open is listed on G-003A and the sheets after it.', '#Withdrawn', 'S-147 of the issue of 31 December 2026, 05:44: its steel box between the hydrogen tanks would have cut a walkway and the stairs. S-147 and S-147B of this issue replace it.', '#State of the ship', 'This issue shows the ship before the changes of 31 December 2026: more escape pods, taller dishes, stairs A and D down to the hangar, the second coil of the jump drive and new doors at the big wheels. The 3D model on the website already has them.']); s.save(pdf)
def basis_sheet(pdf):
    s = Sheet('G-002', 'Design basis', 'No scale', 'The numbers every discipline works from'); R = []; C1 = [('Item', 74, 'l'), ('Value', 58, 'l'), ('Why', 84, 'l')]; C1 = [('Item', 70, 'l'), ('Value', 60, 'l'), ('Source', 74, 'l')]
    g = [('Gravity on the decks', f'{B.GRAVITY} m/s², normal to the floor', 'Assumed by the setting: field plates'), ('Thrust', f'{B.THRUST} m/s² to the bow; {2*B.THRUST:g} for fixings', 'Set here'), ('Cabin pressure', f'{B.P_IN} kPa absolute, vacuum outside', 'Sea level air'), ('Relief, structural design pressure', f'{B.P_RELIEF:g} kPa, {B.P_DESIGN:g} kPa', '1.5 x working pressure'), ('Berths, most aboard', f'{B.CREW}, {B.PEAK_ABOARD}', 'Room plan'), ('Deck pitch, slab', f'{B.PITCH:.2f} m, {B.SLAB:.2f} m', 'Room plan'), ('Room and corridor height', f'{B.ROOM_H:.2f} m, {B.HALL_H:.2f} m', 'Room plan'), ('Hull zone, plating to lining', f'{B.SKIN:.2f} m', 'Room plan'), ('Frames, web frames', f'every {B.FRAME} m, {B.WEB} m', 'Window grid 1.60 m')]
    a = [('Heating and cooling set points', f'{B.T_DB[0]:g} and {B.T_DB[1]:g} °C, {B.RH:g} %', 'ASHRAE 55'), ('Fresh air', f'{B.OA_PERSON:g} L/s person + {B.OA_AREA} L/s m²', 'ASHRAE 62.1 office'), ('Oxygen, carbon dioxide', f'{B.O2_PERSON}, {B.CO2_PERSON:.2f} kg per person day', 'NASA life support baseline'), ('Carbon dioxide limit', f'{B.CO2_MAX} ppm', 'Comfort level'), ('Chilled, heating water', f'{B.CHW[0]:g}/{B.CHW[1]:g} °C, {B.HHW[0]:g}/{B.HHW[1]:g} °C', 'Usual practice'), ('Duct speed, friction', f"main {B.DUCT_V['main']:g} m/s, {B.DUCT_DP} Pa/m at most", 'ASHRAE handbook range'), ('Water per person', f'{B.WATER_PERSON:g} L/day, {B.HOT_PERSON:g} hot', 'Ship practice'), ('Generation, distribution', '13.8 kV, 480Y/277 V, 208Y/120 V, 60 Hz', 'NEC practice'), ('Redundancy', 'sides A and B, 25 % spare', 'Set here'), ('Horizontal data cable', f'{B.CABLE_MAX:g} m at most, {B.CAT}', 'TIA-568'), ('Controls', B.BAS.split(',')[0], 'ASHRAE 135'), ('Walk to a stair, dead end', f'{B.WALK_MAX:g} m, {B.DEAD_END:g} m at most', 'After NFPA 101')]
    y = s.table(30, 556, C1, g, 7.2, head='Ship and structure'); y = s.table(30, y-14, C1, a, 7.2, head='Services'); s.table(30, y-14, [('Lane', 30, 'l'), ('Across, m', 44, 'l'), ('Above floor, m', 44, 'l'), ('Use', 86, 'l')], [(k, f'{v[0]:+.2f} to {v[1]:+.2f}', f'{v[2]:.2f} to {v[3]:.2f}', u) for (k, v), u in zip(B.LANES.items(), ('supply air main', 'return air main', 'pipes: M upper half, P and F lower half', 'power trays', 'data and controls tray', 'ceiling, lights, sprinklers, detectors'))], 7.2, head='Lanes above the corridor ceiling')
    from collections import defaultdict; cnt = Counter(r.type for d in DK.values() for r in d.rooms)
    rows = [(n, cnt[n], f"{q['people']:g}", f"{q['ach']:g}", f"{q['exhaust']:g}" if q['exhaust'] else '', f"{q['equip']:g}", f"{q['light']:g}", f"{q['lux']:g}", f"{q['nc']:g}", {'0': '', '+': 'over', '-': 'under'}[q['press']], q['hazard'], q['power'], f"{q['live']:g}", ' '.join(f'{k}{v}' for k, v in q['fixtures'].items()), f"{q['data']:g}") for n, q in B.TYPES.items() if cnt[n]]
    s.table(250, 556, [('Room type', 50, 'l'), ('No.', 15, 'r'), ('People', 18, 'r'), ('Air ch/h', 19, 'r'), ('Exh L/s', 19, 'r'), ('Equip W/m²', 25, 'r'), ('Light W/m²', 25, 'r'), ('Lux', 15, 'r'), ('NC', 13, 'r'), ('Pressure', 21, 'c'), ('Hazard', 21, 'c'), ('Power cl.', 21, 'c'), ('Live kPa', 20, 'r'), ('Fixtures', 60, 'l'), ('Data', 15, 'r')], rows, 6.8, head='Room types')
    s.notes(['#Rooms', 'People, loads and fixtures are per room, not per type.', 'Hazard: LH light, OH ordinary, EH extra hazard, AGENT clean agent, MIST water mist.', 'Power class: 1 life safety, 2 critical, 3 essential, 4 normal, which is shed first.', 'Pressure: over or under the corridor.', '#Air', *[' '.join(q.split()) for q in B.AIR_SYSTEM.split('\n')]]); s.save(pdf)
def points():
    """open points of every set, wrapped and dealt out over sheets of two columns -> [[(x, y, set, title lines, text lines, decision lines)]], how many there are"""
    import glob; P = [('G', *q) for q in (('Safety: cooling of the reactor after it stops', 'No sheet shows it, and the basis does not say what kind of reactor it is. If it is fission, 3,276 MW leave about 42 MW of heat an hour after the stop and 22 MW after a day. The fuel cells give 8.7 MW for the whole ship, so pumps are no safe answer. Proposed: loops without pumps into the shield tank above the reactor; 30 days of this heat would warm its water by about 52 K. First estimate', 'Owner, mechanical'), ('Most of the hull is empty', 'Decks 14 to 22 and most of decks 25 to 34 have no rooms, only the big halls. G-030 shows what is planned there.', 'Owner'), ('Gravity', 'Everything hangs on field plates that make 1 g. If gravity came from thrust, the decks would have to stand across the ship.', 'Owner'), ('The hull model is a surface', 'It is accurate to look at but not a sealed solid, so mass and strength of the whole ship are estimates.', 'Structural'))]
    for f in sorted(glob.glob(f'{HERE}/schedules/open_*.csv'), key=lambda f: ORDER.index(f[-5])): P += [(f[-5], *(q+['', '', ''])[:3]) for q in list(csv.reader(open(f)))[1:]]
    # the same small point at many places becomes one line; the places stay in the CSV
    key = lambda q: (q[0], q[1].split(', deck')[0]); N = Counter(map(key, P)); seen = set(); Z = []
    for q in P:
        k = key(q)
        if N[k] < 5: Z.append(q)
        elif k not in seen: seen.add(k); w = Counter(e[3] for e in P if key(e) == k); Z.append((q[0], f'{k[1]}: {N[k]} places', f'For example{q[1][len(k[1]):]}: {q[2]}. All places are in schedules/open_{q[0]}.csv', ', '.join(w)))
    P = Z; S = [[]]; x = 30; y = 560; n = lambda w, k=1: int(w/(FS*.197*k))
    for d, a, b, c in P:
        A, L, C = textwrap.wrap(a, n(250, 1.14)), textwrap.wrap(b, n(250)), textwrap.wrap(c, n(46)); h = max(len(A)+len(L), len(C))*FS*.52+2.6
        if y-h < 24:
            x += 318; y = 560
            if x > 400: S.append([]); x = 30
        S[-1].append((x, y, d, A, L, C)); y -= h
    return S, len(P)
FS = 7.
def open_points(k, pdf):
    S, n = points(); s = Sheet('G-003'+('' if len(S) == 1 else 'ABCDEFGHIJ'[k]), 'Open points', 'No scale', f'What needs a decision, sheet {k+1} of {len(S)}'); sets = list(dict.fromkeys(q[2] for q in S[k]))
    for x in sorted({q[0] for q in S[k]}): [s.t(x+q, 566, m, 7.5, w='bold') for q, m in ((0, 'Set'), (11, 'Open point, and why it matters'), (264, 'Decision'))]; s.p.plot([x, x+310], [564, 564], c=INK, lw=.8)
    for x, y, d, A, L, C in S[k]: s.t(x, y, d, FS, w='bold', va='top'); [s.t(x+11, y-i*FS*.52, l, FS, w='bold' if i < len(A) else 'normal', va='top') for i, l in enumerate(A+L)]; [s.t(x+264, y-i*FS*.52, l, FS, va='top') for i, l in enumerate(C)]
    s.notes(['#Open points', f'{n} points, collected from every discipline. This sheet: '+', '.join(sets)+'.', 'The same lists are in cad/schedules/open_*.csv.']); s.save(pdf)
if __name__ == '__main__':
    K.load(); areas.stats(); K.run('G', 'General', [('G-000', cover, ()), ('G-002', basis_sheet, ()), *[('G-003'+('' if len(points()[0]) == 1 else 'ABCDEFGHIJ'[k]), open_points, (k,)) for k in range(len(points()[0]))], ('G-010', ga, ()), ('G-020', section, ()), ('G-030', zoning, ())])
