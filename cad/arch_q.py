"""A-842: study of stairs Q from deck 14 down to deck 24. A-843: every room over the walk and what we propose. Walks from schedules/A_whatif.json, arch_whatif.py. Nothing of this is in the 3D model."""
import functools, arch_data as A, arch_plan as P, arch_fab as FB, arch_whatif as WI, basis as B, halls; from sheet import *; from arch_plan import adim, Tags
Q = WI.Q; SH = box(*Q['shaft']); WALL = .3; OUT = SH.buffer(WALL, join_style=2); L0, L1 = Q['lane']; F = halls.FAB; NEW, NEWC = '#a0208c', '#f6dff2'
LANE = box(Q['x0']+.5, L0, Q['x1']-.3, L1); FREE = box(LANE.bounds[0], L0+Q['wall'], LANE.bounds[2], L1-Q['wall']); IDS = WI.CASES[0][2]
CR = dict(west=(-30.6, 2.5), east=(12.5, 7.0), half=2.2, beam=(F['z0']+14.7, F['z0']+16.0))          # build_fab_hall.py: middle and travel of the two cranes, half their width, height of the bridge
_t = open(os.path.join(HERE, '../source/build_fab_hall.py')).read(); assert "crane('CraneEast', 1, 700, 12.5" in _t and "crane('CraneWest', 1, 250, -30.6" in _t, 'the cranes have moved'
def case(n): return WI.data()['cases'][n]
def shaft_plan(ax, door=True):
    draw(ax, T2(OUT), NEW, NEW, .2, 6); draw(ax, T2(SH), 'w', NEW, .2, 6.1); x0, y0, x1, y1 = SH.bounds; m = (x0+x1)/2; line(ax, [t2((m, y0+1.3)), t2((m, y1-1.3))], INK, .3, 6.3); [line(ax, [t2((x0, y)), t2((x1, y))], INK, .1, 6.2) for y in np.arange(y0+1.3, y1-1.29, .28)]
    if door: draw(ax, T2(box(Q['door'][0]-.55, y0-.3, Q['door'][0]+.55, y0)), 'w', OKC, .4, 6.4)
OKC = '#1f8a4c'
def lane(ax, roof=False): draw(ax, T2(LANE.difference(OUT)), NEW, NEW, .15, 5.4); draw(ax, T2(FREE.difference(OUT)), HALLC, NEW, .15, 5.5)
def plan(s, x, y, z, clip, sc, head):
    k = 1000/sc; x0, y0, x1, y1 = clip.bounds; ax = s.view(x, y, (y1-y0)*k, (x1-x0)*k, y0, -x1, sc, z=z); s.t(x, y+(x1-x0)*k+2, head, 10, w='bold'); d = DK[z]; T = Tags(ax); draw(ax, T2(d.plate.intersection(clip)), '#fbfaf6', 'none', 0, 1); draw(ax, T2(d.hall.intersection(clip)), HALLC, 'none', 0, 1.5)
    for r in d.rooms:
        if r.fp.intersects(clip): draw(ax, T2(r.fp.intersection(clip)), '#fdf3d8' if r.id in IDS else 'w', INK, .25, 2)
    for _, _, g in d.shaft: g.intersects(clip) and draw(ax, T2(g.intersection(clip)), '#bfe5cf', INK, .2, 2.4)
    if z == 0: FB.pits(ax, 3.)
    lane(ax); shaft_plan(ax)
    for e in d.doors:
        if clip.contains(Point(e['p'])): ax.plot(*t2(e['p']), marker='s', ms=2.2, c='#c0392b', zorder=7)
    w = 'Q'
    for r in d.rooms:
        if r.id in IDS and clip.contains(r.fp.centroid): c = r.fp.centroid; v = case('Q2' if r.id in case('Q2')['then'] else w); a, b = v['now'][r.id][0], v['then'][r.id][0]; T.put(*t2((c.x, c.y-5 if r.fp.intersects(LANE) else c.y)), [r.id, r.type, f'{a:.1f} m, then {b:.1f}'], 6.5, 0, INK, None)
    for i, zz, xx in (('23EN109', 0., 24.3), ('24EN132', -4., 24.)):
        if zz == z and clip.contains(Point(xx, 161.3)): draw(ax, T2(box(xx-.55, 161., xx+.55, 161.65)), 'w', NEW, .5, 7); P.side_label(T, t2((xx, 161.)), ['Second door'], 6.5, NEW, reach=(6, 8, 11))
    P.side_label(T, t2((-12.8, 175.6)), ['Stairs Q'], 7.5, NEW, reach=(9, 12, 15)); P.side_label(T, t2((-8 if z else -8, L0)), [f'Lane {Q["lane"][1]-Q["lane"][0]-2*Q["wall"]:.2f} clear'], 6.5, NEW, reach=(7, 10, 13)); return ax, T
def q_sheet(no, pdf):
    s = Sheet(no, 'Study: stairs Q down to deck 24', 250, 'Three plans, a section and the walks. Proposal, not in the 3D model', where=[(0, OUT)]); clip = box(-46, 157, 31, 187); plan(s, 28, 232, -4., clip, 250, 'A  Deck 24, 1:250. Bow to the right'); plan(s, 158, 232, 0., clip, 250, 'B  Deck 23, 1:250, with the entry pits')
    # the hall above
    sc = 250; k = 4.; c = box(-48, 153, 48, 192); ax = s.view(288, 128, 39*k, 96*k*.99, 153, -47.6, sc, z=4.); T = Tags(ax); s.t(288, 128+96*k*.99+2, 'C  Fabrication hall, floor +4, 1:250. Bow to the right', 10, w='bold'); draw(ax, T2(FB.HALL), 'w', INK, .4, 1.2); FB.pits(ax)
    for n in ('west', 'east'): m, r = CR[n]; h = CR['half']; draw(ax, T2(box(m-r-h, F['y0'], m+r+h, F['y1'])), '#dfe9f5', '#5b7ea6', .2, 1.5, ls=(0, (4, 3))); [draw(ax, T2(box(m+e-.3, F['y0']+.5, m+e+.3, F['y1']-.5)), '#e9c46a', INK, .2, 5) for e in (-1.2, 1.2)]; T.put(*t2((m, 160)), [f'Crane {n}', 'and its travel'], 6.5, 0, '#2f5d8a', None)
    import arch_tanks as TK; TK.loops(ax, TK.cut('fab', 2, 5.2), T2, FB.HALL.buffer(-.1), z=3); draw(ax, T2(LANE.intersection(box(-20, 160, -4, 180)).difference(OUT)), NEWC, NEW, .3, 5.3); shaft_plan(ax, False); P.side_label(T, t2((-12.8, 175.6)), ['Shaft of stairs Q', 'closed, no door here'], 7, NEW, reach=(10, 13, 17)); P.side_label(T, t2((-17, 172)), ['Roof of the lane, +2.7'], 6.5, NEW, reach=(8, 12, 16)); gap = box(CR['west'][0]+CR['west'][1]+CR['half'], 187, OUT.bounds[0], 187.1); adim(ax, t2((CR['west'][0]+CR['west'][1]+CR['half'], 182)), t2((OUT.bounds[0], 182)), 1, 7); adim(ax, t2((OUT.bounds[2], 182)), t2((CR['east'][0]-CR['east'][1]-CR['half'], 182)), 1, 7)
    # section, x across, looking to the bow
    sc = 400; k = 2.5; bx = s.view(456, 262, 84*k, 53*k, -48, -9, sc); T = Tags(bx); s.t(456, 262+53*k+2, 'D  Section at y 175.6, 1:400, looking to the bow', 10, w='bold')
    for z in (36, 40): draw(bx, box(-36 if z else -47, z-.6, 36, z), '#59656f', 'none', 0, 3); T.put(-30, z+1.4, [f'Deck {DK[float(z)].no}, {z:+d}'], 6.5, 0, INK, None)
    hull = lambda x0, z0, x1, z1: draw(bx, box(x0, z0, x1, z1), '#59656f', 'none', 0, 3)
    draw(bx, box(-47, F['z0'], 36, F['z1']), 'w', INK, .35, 1.2); hull(-47, 24, 36, 24.6); hull(-47, 3.4, -20, 4); hull(-4, 3.4, 4, 4); hull(20, 3.4, 36, 4); hull(-47, -.6, 36, 0); hull(-47, -4.6, 36, -4); T.put(26, 1.4, ['Deck 23, +0'], 6.5, 0, INK, None); T.put(26, -2.4, ['Deck 24, -4'], 6.5, 0, INK, None); T.put(26, 21, ['Fabrication hall, +4 to +24'], 7, 0, INK, None); T.put(12, 30, ['Void: no room, no pipe', 'and no duct in the way'], 6.5, 0, SOFT, None)
    for n in ('west', 'east'): m, r = CR[n]; h = CR['half']; draw(bx, box(max(m-r-h, -47), CR['beam'][0], min(m+r+h, 36), CR['beam'][1]), '#dfe9f5', '#5b7ea6', .2, 1.5, ls=(0, (4, 3))); [draw(bx, box(m+e-.3, *[CR['beam'][0]], m+e+.3, CR['beam'][1]), '#e9c46a', INK, .2, 5) for e in (-1.2, 1.2)]; T.put(m, CR['beam'][0]-1.6, [f'Crane {n}'], 6.5, 0, '#2f5d8a', None)
    x0, _, x1, _ = SH.bounds; o0, _, o1, _ = OUT.bounds; draw(bx, box(o0, -4.6, o1, 43), NEW, NEW, .2, 6); draw(bx, box(x0, -4, x1, 42.6), 'w', NEW, .2, 6.1)
    for z in range(-4, 40, 4): line(bx, [(x0, z), (x1, z)], INK, .35, 6.3); line(bx, [(x0, z), (x1, z+2)], INK, .15, 6.3); line(bx, [(x1, z+2), (x0, z+4)], INK, .15, 6.2, ls=(0, (3, 2)))
    for z in (-4, 0): draw(bx, box(-28.7, z, o0, z+Q['roof']), HALLC, NEW, .3, 5); draw(bx, box(o1, z, -1.3, z+Q['roof']), HALLC, NEW, .3, 5); T.put(-24, z+1.35, ['Lane, 3 m aft'], 6.2, 0, NEW, None)
    [draw(bx, box(q*1.3 if q > 0 else -1.3, z, 1.3, z+3), HALLC, INK, .2, 4) for q in (-1,) for z in (-4, 0)]; P.side_label(T, (-12.8, 30), ['Stairs Q, 10 storeys', 'more than today'], 7.5, NEW, reach=(9, 12, 15)); adim(bx, (o0-1.2, 0), (o0-1.2, 24), 1, 7)
    rows = []
    for i in IDS: v = case('Q'); u = case('Q2')['then'].get(i); r = WI.ROOM[i]; rows.append([i, r['type'], f"{v['now'][i][0]:.1f}", f"{v['then'][i][0]:.1f}", f'{u[0]:.1f}' if u else '-', 'yes' if (u or v['then'][i])[0] < 60 else 'NO'])
    assert all(r[-1] == 'yes' for r in rows); y = s.table(456, 552, [('Room', 20, 'l'), ('Type', 30, 'l'), ('Now, m', 15, 'r'), ('With Q', 15, 'r'), ('+ door', 15, 'r'), ('Under 60', 16, 'c')], rows, 7.5, head='Farthest corner to a stair, 3D model')
    n = sum(v[0] < 60 for v in case('Q')['then'].values())
    y = s.notes(['#Study, not in the model', f'Stairs Q stand on decks 10 to 14, at x {Q["shaft"][0]} to {Q["shaft"][2]}, y {Q["shaft"][1]} to {Q["shaft"][3]}. Here the same shaft goes on down to deck 24.', '#What it brings', f'{n} of the {len(IDS)} rooms come under 60 m with stairs and lanes alone. 23EN109 and 24EN132 on starboard do not: they need a second door in the aft wall too. That door without stairs Q brings nothing.', f'24EN132 is then at {case("Q2")["then"]["24EN132"][0]} m: tight.', '#Lane', f'On decks 23 and 24 a corridor from the main corridor to the alley at x -30, y {L0} to {L1}, {L1-L0-2*Q["wall"]:.2f} m clear. Without it the stairs reach nobody.', 'Deck 24: it cuts the recycling plants 24EN135, 136 and 137 in two, 57 m² in all.', 'Deck 23: a closed tunnel 2.70 high through the port entry pit, between its two flights, with a door to each half of the pit. It cuts the parts store 23EN114 in two. Two boxes and one bin in the pit move.', '#Cranes', f'Shaft in the hall: 3.2 x 5.2 m, 24 m high from the pit floor. As built the west crane keeps {OUT.bounds[0]-(CR["west"][0]+CR["west"][1]+CR["half"]):.1f} m away and the east crane {CR["east"][0]-CR["east"][1]-CR["half"]-OUT.bounds[2]:.1f} m. The rails go on, but no crane can pass the shaft any more: each keeps its half. Stops on the rails at x -16.5 and -9.', 'No machine stands in the way on the hall floor.', '#Walls and doors', 'Shaft 2 h, doors 1.10 x 2.15 on decks 23 and 24 only. The hall gets no door to it: the shaft stands in the pit. Lanes 1 h.', '#For the others', 'S: openings in the decks at 36, 24, 0 and shaft on deck 24, about 60 t as a first guess; free height 24 m in the hall. M: more air for the pressure in the stairs. F: riser and smoke; one sprinkler branch in 24EN136 is in the way, the only pipe the routes show. E and T: light, signs, telephone.', '#Recommendation', 'Build it: nothing else brings the two rooms 24EN133 and 24EN136 near 60 m.'], size=7.8, width=60)
    s.key([(NEW, NEW, None, 'Stairs Q and lane, proposed'), ('#fdf3d8', INK, None, 'Room over 60 m today'), ('#dfe9f5', '#5b7ea6', None, 'Travel of a crane'), ('#e9c46a', INK, None, 'Crane where it stands')], 238); s.save(pdf)
# ---- A-843
KIND = {'1': 'Way through a room of the same use. From the outer corridor through two crop halls', '2': 'Way through a room of the same use', '3': 'Way through a room of the same use. 24EN67 is tight', '4': 'Smaller room. A door to the cold room 24EN46 would give 59.3', '5': 'Second door in its own wall, to the corridor', '6': 'Smaller room', '7': 'Two doors in its own wall', '8': 'Way through the next room', 'Q': 'Stairs Q, A-842', 'Q2': 'Stairs Q and a second door'}
def rows():
    o = []
    for n in ('1', '2', '3', '4', '5', '6', '7', '8', 'Q', 'Q2'):
        v = case(n)
        for i in v['now']:
            if n == 'Q' and i in case('Q2')['now']: continue
            o.append([i, WI.ROOM[i]['type'], f"{v['now'][i][0]:.1f}", f"{v['then'][i][0]:.1f}", n.replace('Q2', 'Q')])
    return o
def sketch(s, x, y, n, sc=500):
    import arch_whatif as W_; c = next(q for q in W_.CASES if q[0] == n); z = WI.ROOM[c[2][0]]['floor_y']; z = min(DK, key=lambda q: abs(q-z)); R_ = [r for r in DK[z].rooms if r.id in c[2] and r.fp.centroid.x > 0] or [r for r in DK[z].rooms if r.id in c[2]]; u = unary_union([r.fp for r in R_]); ce = u.centroid; w, h = 60, 60; m = sc/1000; clip = box(ce.x-h*m/2, ce.y-w*m/2, ce.x+h*m/2, ce.y+w*m/2); ax = s.view(x, y, w, h, clip.bounds[1], -clip.bounds[2], sc, z=z); T = Tags(ax); draw(ax, T2(DK[z].hall.intersection(clip)), HALLC, 'none', 0, 1); s.r(x, y, w, h, .3)
    for r in DK[z].rooms:
        if r.fp.intersects(clip): g = r.fp.intersection(clip); draw(ax, T2(g), '#fdf3d8' if r in R_ else 'w', INK, .25, 2); g.area > 40 and T.put(*t2(g.representative_point().coords[0] if not g.contains(g.centroid) else g.centroid.coords[0]), [r.id], 6, 0, INK, None)
    [draw(ax, T2(g.intersection(clip)), '#bfe5cf', INK, .2, 2.4) for _, _, g in DK[z].shaft if g.intersects(clip)]; [ax.plot(*t2(e['p']), marker='s', ms=2, c='#c0392b', zorder=6) for e in DK[z].doors if clip.contains(Point(e['p']))]
    for a, b in c[3]:
        p = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        if clip.contains(Point(p)): ax.plot(*t2(p), marker='D', ms=5.5, c=NEW, zorder=8)
    for b, _ in c[5]: clip.contains(box(*b).centroid) and draw(ax, T2(box(*b).intersection(u)), NEWC, NEW, .4, 5, hatch='///')
    s.t(x, y+h+1.5, f'{n}  Deck {DK[z].no}', 9, w='bold')
def rooms_sheet(no, pdf):
    s = Sheet(no, 'Rooms over 60 m and proposals', 500, 'One proposal for each room or group, measured in the 3D model', where=[(0, box(-90, 240, 90, 262))]); R_ = rows(); assert all(float(r[3]) < 60 for r in R_), R_
    for i, n in enumerate('12345678'): sketch(s, 28+(i % 4)*66, 478-(i//4)*74, n)
    y = s.table(28, 382, [('No', 10, 'c'), ('What we propose', 122, 'l'), ('How', 130, 'l')], [[n, WI.data()['cases'][n]['what'], KIND[n]] for n in ('1', '2', '3', '4', '5', '6', '7', '8', 'Q', 'Q2')], 6.8, head='Proposals')
    s.table(312, 552, [('Room', 20, 'l'), ('Type', 34, 'l'), ('Now, m', 16, 'r'), ('Then', 16, 'r'), ('No', 10, 'c')], [[*r] for r in R_], 7.5, head=f'{len(R_)} rooms')
    t = [r for r in R_ if float(r[3]) > 59]; s.notes(['#What this shows', f'{len(R_)} rooms are over {B.WALK_MAX:.0f} m from their farthest corner to a stair, as measured on the graph of the 3D model with its furniture. With the proposals none is.', '#How it was measured', 'The same graph with one link more at the new door, or with the strip closed that the room gives up. The model itself has to be built and measured again.', '#Tight', ', '.join(f'{r[0]} {r[3]}' for r in t)+': under 60 m by less than 1 m. The furniture must not move into their aisles.', '#Ways through another room', 'Nos 1, 2, 3 and 8 lead through a second room. That is allowed only if its doors open from both sides without a key and the way is marked on the floor. The six doors between rooms that are built already work the same way.', '#No 1', 'One door on each side solves three rooms on each side. The door agreed between 24ES04 and 24EK05 is then not needed.', '#Not needed', 'No exception to the 60 m is asked for.'], size=8.4, width=50)
    s.key([('#fdf3d8', INK, None, 'Room over 60 m'), ('line', NEW, '-', 'Diamond: new door', 1.), (NEWC, NEW, '///', 'Given up'), ('line', '#c0392b', '-', 'Square: door that exists', .8)], 236); s.save(pdf)
def jobs(): return [('A-842', q_sheet, ('A-842',)), ('A-843', rooms_sheet, ('A-843',))]
def check():
    bad = []; WI.data()['key'] == WI.key() or bad.append('A_whatif.json is of another model'); OUT.bounds[0]-(CR['west'][0]+CR['west'][1]+CR['half']) > 1 or bad.append('stairs Q in the way of the west crane'); CR['east'][0]-CR['east'][1]-CR['half']-OUT.bounds[2] > 1 or bad.append('stairs Q in the way of the east crane'); any(float(r[3]) >= 60 for r in rows()) and bad.append('a proposal over 60 m'); b = [f for f in A_over() if f not in {r[0] for r in rows()}]; b and bad.append(f'rooms over 60 m without a proposal {b}'); return bad
def A_over(): import arch_routes as RT; return [i for i, v in RT.data()['rooms'].items() if v > B.WALK_MAX]
def open_points(): n = [r for r in rows()]; return [('LIFE SAFETY: ' f'{len(n)} rooms are over {B.WALK_MAX:.0f} m from their farthest corner', f'A-843 has one proposal for each, measured: with them the longest is {max(float(r[3]) for r in n):.1f} m. {sum(r[4] == "Q" for r in n)} of them need stairs Q down to deck 24, A-842', 'Lead, modeller, structure')]
