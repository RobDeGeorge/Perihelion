"""A-296B: ways into the cold space under the coolant cistern. Decided, nothing of it is in the 3D model yet. Hull plate from the hull model; the three reserve tanks end at it (set S). Floor FL8 and posts of S-133, pipes of sets P, F and M (M-269). Sizes in ship metres; port is the mirror image of starboard but for the shaft, the walks to it and the bow end."""
import math, functools, trimesh, networkx as nx, arch_shield as SH, arch_tanks as TK, arch_plan as P, arch_fuel as FU, halls; from sheet import *; from arch_plan import adim, Tags
C, PL, XH = halls.CIST, halls.PLANT, halls.HEAT; HX, CA, CB, CF, CC = (C[k] for k in ('hx', 'y0', 'y1', 'z0', 'z1')); PF, YP = PL['low'][0], PL['y1']; HF = XH['z0']; PROP = FU.PROP
YB = -386.; SC = -300.5; FL8 = (-48.2, -49.4); ZW = -52.6; ZO = -51.4          # bulkhead with the doors; screen SC1; steel of the floor, S-133; walk, over the pipes of set M (top -52.85); bridge over the oxygen pipes and foot of the shaft
XL, WL, WV = 10., .9, 1.; YE = -327.; YX = -344.; BR = -364.; XB = 44.; YS = -325.          # walks: x of the two long ones, widths; where they end; link across; side walks and their ends; walk to the shaft
HA, HL_ = -395.3, 3.8; ST0 = HA+.2; LAND = 1.; DROP = PF-ZW; RUN = DROP+LAND          # hatch: edge at the stern, length; first step; landing half way; stairs at 45 degrees
SHF = box(60.55, -326., 62.75, -320.6); NF = 10; CABH = 2.6; BOW = [(58.6, YS), (57., -323.), (16., -303.2), (15., -303.2)]
LO, GO, ZL, INS = (13., .325), (14.2, .11), -52., .12
PIPES = [('RHV', 42., -375., .85), ('RHV', 42., -312., .85), ('RF-35', 47., -376., .57), ('RF-35', 47., -312., .57)]          # upright ones: exhaust of the reactor hall, relief of the cistern
MP = [([(-48., -382.6), (48., -382.6)], 1.1, -54.9), ([(-38., -381.), (38., -381.)], 1.1, -53.4), *[([(s*x, -382.6), (s*x, -309.)], d, -53.4) for s in (1, -1) for x, d in ((20., .7), (38., .9), (48., .7))], *[([(s*a, y), (s*b, y)], d, -53.4) for s in (1, -1) for y in SH.YC for a, b, d in ((35., 38., .35), (45., 55., .2), (5., 25., .25))]]          # nitrogen loop of set M, M-269: middle line, width, z
POST = [(x, y, .75 if abs(x) == C['heavy'] else .25) for x in SH.XC for y in SH.YC]
DOORS = [('HD-35-3', 'HD-35-4', XL, YB, ZW, 'space under the cistern'), ('HD-35-5', '', SHF.bounds[0], YS, ZO, 'foot of the shaft'), ('HD-29-7', '', SHF.bounds[2], YS, HF, 'cabin on the floor of the heat exchanger hall')]
LINES = [[(XL, YB), (XL, YE), ], [(-XL, YB), (-XL, YE)], [(-XL, YX), (XL, YX)], [(XL, BR), (XB, BR)], [(-XL, BR), (-XB, BR)], [(XL, YS-2.), (XL, YS), (SHF.bounds[0], YS)], BOW]          # middle lines of the walks
@functools.lru_cache(None)
def shell(axis, at):
    T_, _ = G.shell(); T_ = np.asarray(T_); m = trimesh.Trimesh(T_.reshape(-1, 3), np.arange(len(T_)*3).reshape(-1, 3), process=False); n = [0, 0, 0]; n[axis] = 1; o = [0, 0, 0]; o[axis] = at
    return [q[:, [i for i in range(3) if i != axis]] for q in trimesh.intersections.mesh_plane(m, n, o)]
def tank(q): return any(all(abs(math.dist(p, (t, -61.))-r) < .45 for p in q) for t in (-26., 0., 26.) for r in (11.5, 12.2))
def skin(ax, axis, at, clip):
    for q in shell(axis, at):
        if axis == 1 and tank(q): clip_ = clip.intersection(box(-99, -99, 99, -57.6))
        else: clip_ = clip
        g = LineString(q).intersection(clip_)
        for l in getattr(g, 'geoms', [g]): l.length > .01 and line(ax, list(l.coords), INK, .3, 3)
@functools.lru_cache(None)
def hull_z(x, y):
    """inner side of the hull plate under the point, read from a cut across the ship"""
    o = []
    for q in shell(1, y):
        (a, u), (b, v) = q
        if min(a, b) <= x <= max(a, b) and abs(a-b) > .01 and abs(u-v) < .7*abs(a-b) and not tank(q): o.append(float(u+(x-a)/(b-a)*(v-u)))
    return max(z for z in o if z < -49)
@functools.lru_cache(None)
def walks():
    """m on the middle lines of the walks to the next pressure door, 1.5 m added for each time up and down over the oxygen pipes"""
    g = nx.Graph(); st = .5
    def pt(p): return (round(p[0]*2)/2, round(p[1]*2)/2)
    for l in LINES:
        s = LineString(l); n = max(1, math.ceil(s.length/st)); q = [s.interpolate(i/n, normalized=True).coords[0] for i in range(n+1)]
        for a, b in zip(q, q[1:]): u, v = pt(a), pt(b); u != v and g.add_edge(u, v, w=math.dist(a, b)+(1.5 if min(abs(a[0]), abs(b[0])) < 13.5 <= max(abs(a[0]), abs(b[0])) else 0))
    g.add_edge(pt((SHF.bounds[0], YS)), pt((58.6, YS)), w=2.); assert nx.is_connected(g); D = [pt((XL, YB)), pt((-XL, YB)), pt((SHF.bounds[0], YS))]; d = [nx.single_source_dijkstra_path_length(g, k, weight='w') for k in D]
    far = lambda k, f=lambda p: True: max(min(d[i][p] for i in k) for p in g if f(p)); return dict(all=far((0, 1, 2)), side=far((0, 1, 2), lambda p: abs(p[1]-BR) < .6), bow=far((0, 1, 2), lambda p: p[1] > -323.4), lost=max(far(k) for k in ((0, 1), (0, 2), (1, 2))), shaft=(HF-ZO)*math.sqrt(2)+NF*1.1, length=sum(LineString(l).length for l in LINES))
def m_(g, s): return g if s > 0 else affinity.scale(g, -1, 1, origin=(0, 0))
def grating(): return unary_union([LineString(l).buffer((WL if i in (0, 1) else WV)/2, cap_style=2, join_style=2) for i, l in enumerate(LINES)])
def plan_(ax, T, y0):
    R = box(-HX, YB, HX, SC); draw(ax, R.buffer(.5, join_style=2), P.BWALL['W2'], 'none', 0, 1); draw(ax, R, '#e9f0f5', INK, .25, 1.2); draw(ax, box(-PL['hx'], y0, PL['hx'], YB-.3), '#f6f3ee', INK, .2, 1.1); draw(ax, box(-PL['hx'], YB-.3, PL['hx'], YB), '#59656f', 'none', 0, 2.4)
    for l, d, z in MP: draw(ax, LineString(l).buffer(d/2, cap_style=2), '#d9d2e6', '#7a4fa3', .12, 2+(z+55)/10)
    [draw(ax, box(x-h, y-h, x+h, y+h), '#59656f', INK, .15, 4) for x, y, h in POST]; draw(ax, grating(), '#e3b6e0', PROP, .3, 5)
    for s in (1, -1):
        x = s*XL; draw(ax, box(x-.45, ST0, x+.45, ST0+RUN), 'w', PROP, .3, 6); [line(ax, [(x-.45, y), (x+.45, y)], PROP, .1, 6.1) for y in (*np.linspace(ST0, ST0+DROP/2, 11), *np.linspace(ST0+DROP/2+LAND, ST0+RUN, 11))]; draw(ax, box(x-.5, HA, x+.5, HA+HL_), 'none', '#c0392b', .5, 7); draw(ax, box(x-.6, YB-.5, x+.6, YB+.2), '#c0392b', 'none', 0, 8)
        for n, a, y, r in PIPES: draw(ax, Point(s*a, y).buffer(r, 24), '#f0d9b8', INK, .2, 4.5)
        for a, r in (LO, GO): line(ax, [(s*a, -390.5), (s*a, SC)], '#2f8fd0', .6 if r > .2 else .3, 4.6)
    draw(ax, SHF, '#f7e4f4', PROP, .5, 6); draw(ax, box(60.2, YS-.5, 60.7, YS+.5), '#c0392b', 'none', 0, 8); T.put(65.4, YS+1.5, ['Shaft', 'to hall', 'at -24'], 6.5, 0, PROP, None)
def man(ax, x, z): draw(ax, unary_union([Point(x, z+1.62).buffer(.12), box(x-.2, z+.8, x+.2, z+1.46), box(x-.14, z, x+.14, z+.82)]), '#6b7580', 'none', 0, 7)
def room_x(ax, y, clip):
    """cistern, its floor and the hull in a section across the ship"""
    draw(ax, box(-HX, CF, HX, CC).buffer(.5, join_style=2).intersection(clip), '#59656f', 'none', 0, 1); draw(ax, box(-HX, CF, HX, CC).intersection(clip), 'w', INK, .2, 1.2); draw(ax, box(-HX, FL8[1], HX, CF).intersection(clip), '#c9ced2', INK, .2, 2); skin(ax, 1, y, clip.difference(box(-HX-1, FL8[1], HX+1, CC+5)))
def section_x(ax, y, z0, z1):
    clip = box(-66, z0, 66, z1); room_x(ax, y, clip); label(ax, 0, -42, 'Cistern', 2.2); label(ax, 30, -48.8, 'FL8', 1.9)
    for x in SH.XC: h = .75 if abs(x) == C['heavy'] else .25; draw(ax, box(x-h, CF, x+h, CC), '#e6e2da', '#8a959f', .1, 2); draw(ax, Polygon([(x-h, FL8[1]), (x+h, FL8[1]), (x+h, hull_z(x+h, y)), (x-h, hull_z(x-h, y))]), '#59656f', INK, .1, 2.5)
    for s in (1, -1):
        for x, d in ((20., .7), (38., .9), (48., .7)): draw(ax, Point(s*x, -53.4).buffer(d/2, 24), '#d9d2e6', '#7a4fa3', .25, 5)
        for x, r in (LO, GO): draw(ax, Point(s*x, ZL).buffer(r+INS, 24), '#cfe6f5', '#2f8fd0', .3, 6); draw(ax, Point(s*x, ZL).buffer(r, 24), '#2f8fd0', 'none', 0, 6.1)
        draw(ax, box(s*XL-WL/2, ZW-.12, s*XL+WL/2, ZW), PROP, PROP, .2, 6); man(ax, s*XL, ZW); [line(ax, [(s*XL+e*WL/2, ZW), (s*XL+e*WL/2, ZW+1.07)], PROP, .25, 6) for e in (1, -1)]
    for x, m in ((-26, 'Reserve tank'), (0, 'Reserve tank'), (26, 'Reserve tank')): label(ax, x, -60.6, m, 1.9)
def section_s(ax, y0, z0, y1, z1):
    """along the ship through hatch, stairs and door, x 10"""
    clip = box(y0, z0, y1, z1); draw(ax, box(y0, PF-1.2, YP, PF).difference(box(HA, PF-2, HA+HL_, PF+1)).intersection(clip), '#c9ced2', INK, .25, 2); draw(ax, box(YP, PF-1.2, CA, z1).intersection(clip), '#59656f', 'none', 0, 2); draw(ax, box(YP+.03, PF, CA-.03, z1).intersection(clip), 'w', 'none', 0, 2.1); draw(ax, box(CA, FL8[1], y1, FL8[0]).intersection(clip), '#c9ced2', INK, .25, 2); draw(ax, box(CA, FL8[0], y1, CF+.2), '#f0d9b8', PROP, .15, 2)
    draw(ax, box(YB-.1, hull_z(XL, YB+.1), YB+.1, PF-1.2), '#59656f', INK, .15, 3); draw(ax, box(YB-.14, ZW+.02, YB+.14, ZW+1.82), 'w', '#c0392b', .5, 5); skin(ax, 0, XL+.3, clip.intersection(Polygon([(y0, z0), (y1, z0), (y1, hull_z(XL, y1)+.12), (y0, hull_z(XL, y0)+.12)])))
    for y, z, d in ((-382.6, -54.9, 1.1), (-381., -53.4, 1.1), (-379., -53.4, .25)): y+d/2 < y1 and draw(ax, Point(y, z).buffer(d/2, 32), '#d9d2e6', '#7a4fa3', .3, 4)
    p = [(ST0, PF), (ST0+DROP/2, PF-DROP/2), (ST0+DROP/2+LAND, PF-DROP/2), (ST0+RUN, ZW)]
    for a, b in ((p[0], p[1]), (p[2], p[3])): line(ax, [a, b], PROP, .8, 6); line(ax, [(a[0], a[1]+.95), (b[0], b[1]+.95)], PROP, .3, 6); [line(ax, [(a[0]+(b[0]-a[0])*t-.13, a[1]+(b[1]-a[1])*t), (a[0]+(b[0]-a[0])*t+.13, a[1]+(b[1]-a[1])*t)], PROP, .3, 6) for t in np.linspace(.08, .92, 10)]
    line(ax, [p[1], p[2]], PROP, .8, 6); line(ax, [p[3], (y1, ZW)], PROP, .8, 6); [line(ax, [(a, ZW+1.05), (b, ZW+1.05)], PROP, .3, 6) for a, b in ((p[3][0]+.6, YB-.2), (YB+.3, y1))]; [line(ax, [(y, ZW), (y, hull_z(XL, -390.))], PROP, .2, 3.5) for y in (-389.2, -387.2, -384.4)]
    draw(ax, box(HA, PF, HA+HL_, PF+.12), '#f4c7c2', '#c0392b', .3, 6); [line(ax, [(q, PF), (q, PF+1.07)], '#c0392b', .35, 6) for q in (HA+.02, HA+HL_)]; line(ax, [(HA+HL_, PF+1.07), (HA, PF+1.07)], '#c0392b', .25, 6, ls=(0, (3, 2))); man(ax, p[1][0]+.5, p[1][1]); man(ax, YB-1.6, ZW)
    label(ax, HA+HL_/2, PF+1.5, f'Hatch 1.0 x {HL_}', 2., '#8a2b1c'); label(ax, YP+2, PF+1.2, 'Wall LW2', 1.9); label(ax, -382.4, -50.2, 'Cold space', 2.); label(ax, -388.4, -49.9, 'Air', 1.9); label(ax, -380.6, -55.9, 'Nitrogen pipes, M', 1.9, '#7a4fa3'); adim(ax, (HA-.6, ZW), (HA-.6, PF), 0, 7); adim(ax, (YB-.6, ZW), (YB-.6, ZW+1.8), 0, 6.5); adim(ax, (YB+1.3, ZW), (YB+1.3, FL8[1]), 0, 7); adim(ax, (p[1][0], p[1][1]-.7), (p[2][0], p[1][1]-.7), .01, 7)
def foot(): a, _, b, _ = SHF.bounds; return Polygon([(a, ZO), (a+1.25, ZO), (b, ZO+.55), (b, HF+CABH), (a, HF+CABH)])
def section_b(ax, x0, z0, x1, z1):
    """across the ship through the shaft at the bow end, looking to the bow"""
    clip = box(x0, z0, x1, z1); draw(ax, box(37, HF-2.4, x1, HF).intersection(clip), '#c9ced2', INK, .25, .5); room_x(ax, -324.9, clip.difference(box(37, -36, 99, 0))); draw(ax, box(x0, CC, HX+.5, CC+.5), '#59656f', 'none', 0, 1)
    a, _, b, _ = SHF.bounds; draw(ax, foot(), '#8b6fa0', PROP, .3, 4); draw(ax, foot().buffer(-.14, join_style=2), 'w', PROP, .2, 4.1); h = (HF-ZO)/NF; [line(ax, [(a+.14, ZO+(i+1)*h), (b-.14, ZO+(i+1)*h)], PROP, .3, 5) for i in range(NF)]
    draw(ax, box(a-.05, ZO+.02, a+.2, ZO+1.82), 'w', '#c0392b', .5, 6); draw(ax, box(b-.2, HF+.02, b+.05, HF+2.02), 'w', '#c0392b', .5, 6); w = [(x0, ZW), (57.6, ZW), (58.8, ZO), (a, ZO)]; line(ax, w, PROP, .8, 6); line(ax, [(x, z+1.05) for x, z in w], PROP, .3, 6); man(ax, 52., ZW); man(ax, 65., HF)
    for x, d in ((38., .9), (48., .7)): draw(ax, Point(x, -53.4).buffer(d/2, 24), '#d9d2e6', '#7a4fa3', .25, 5)
    label(ax, 50, -42, 'Cistern', 2.2); label(ax, 69.6, HF+4.6, 'Heat exchanger hall', 2.); label(ax, 68.6, -31, 'Lead drains', 2.); label(ax, 43., -51., 'Cold space', 2.); label(ax, 44, -48.8, 'FL8', 1.9); adim(ax, (b+1.4, ZO), (b+1.4, HF), 0, 7); adim(ax, (a, HF+CABH+.6), (b, HF+CABH+.6), .01, 7)
def sheet_(no, pdf):
    sc = 300; k = 1000/sc; y0 = -399.; s = Sheet(no, 'Ways into the space under the cistern', '300, 200, 100', 'Cold, full of nitrogen. Decided on 31 December, not in the 3D model yet', where=[(-56, box(-HX, YB, HX, SC))]); w, h = 136*k, (SC+2-y0)*k; x_ = 24; q = walks()
    ax = s.view(x_, 226, w, h, -68, y0, sc); T = Tags(ax); s.t(x_+8, 566, 'A  Plan at z -50, under floor FL8, 1:300. Starboard to the right', 10, w='bold'); SH.bow(s, x_+w-6, 548); plan_(ax, T, y0); T.put(27, -392, ['Under the plant, air'], 6.5, 0, INK, 'w'); T.put(-27, -392, ['Under the plant, air'], 6.5, 0, INK, 'w'); T.put(-30, -314, ['Port bow end: no walk,', 'camera on a rail'], 6.5, 0, PROP, 'w')
    for t, u, x, y, *_ in DOORS[:1]: P.side_label(T, (x, y), [t], 6.5, '#8a2b1c', reach=(6, 9, 12)); P.side_label(T, (-x, y), [u], 6.5, '#8a2b1c', reach=(6, 9, 12))
    P.side_label(T, (XL, -352.), [f'Walk, z {ZW}'], 6.5, PROP, reach=(6, 9, 12)); P.side_label(T, (32., YS), ['Walk to the shaft'], 6.5, PROP, reach=(6, 9, 12)); P.side_label(T, (42.9, -375.), ['Exhaust RHV'], 6.5, reach=(9, 12, 15)); P.side_label(T, (47.5, -312.), ['Relief RF-35'], 6.5, reach=(9, 12, 15)); P.side_label(T, (-14.2, -334.), ['Oxygen LO-31,', 'GO-35, z -52'], 6.5, '#1f6fa8', reach=(8, 11, 14)); P.side_label(T, (-48., -346.), ['Nitrogen pipes, M-269,', 'z -53.4 and -54.9'], 6.5, '#7a4fa3', reach=(10, 13, 16)); P.side_label(T, (-55, -359), ['Post on the hull,', '0.50 and 1.50'], 6.5, reach=(9, 12, 15))
    adim(ax, (-XL, YB), (-XL, YE), 3.2, 7); adim(ax, (XL, BR), (XB, BR), -3., 7)
    ax = s.view(x_, 122, w, 27*k, -68, -62., sc); s.t(x_+8, 122+27*k+1, 'B  Section at y -334, looking to the bow, 1:300', 10, w='bold'); section_x(ax, -334., -62., -35.)
    ax = s.view(494, 438, 172, 118, -396.6, -58., 100); s.t(494, 560, f'C  Hatch and door, section at x {XL:.0f}, 1:100. Bow to the right', 10, w='bold'); section_s(ax, -396.6, -58., -379.4, -46.2)
    ax = s.view(494, 232, 185, 190, 38, -58.5, 200); s.t(494, 424, f'D  Shaft at the bow end, starboard, section at y {YS:.0f}, 1:200', 10, w='bold'); section_b(ax, 38, -58.5, 75, -17.5)
    y = s.table(494, 212, [('Longest walk to a pressure door', 112, 'l'), ('m', 18, 'r')], [['Everywhere on the walks', f"{q['all']:.0f}"], ['Side walks at y -364', f"{q['side']:.0f}"], ['Walk at the bow end, starboard', f"{q['bow']:.0f}"], ['One of the three doors is lost', f"{q['lost']:.0f}"], ['Then the stairs in the shaft', f"{q['shaft']:.0f}"]], 7, head='Ways out, limit 60 m')
    y = s.table(494, y-17, [('Air before anybody goes in', 112, 'l'), ('', 18, 'r')], [['Volume, set M, m³', '38,000'], ['Fan, m³/h', '20,000'], ['Four changes of air, hours', f'{4*38/20:.0f}']], 7, head='Blowing out the nitrogen')
    s.table(32, 108, [('Mark', 34, 'l'), ('What', 88, 'l'), ('x', 18, 'r'), ('y', 18, 'r'), ('Floor z', 18, 'r'), ('Clear, m', 28, 'l')], [['HH-35-1, HH-35-2', 'Hatch in the plant floor, stairs under it', f'±{XL:.1f}', f'{HA+HL_/2:.1f}', f'{PF:.1f}', f'1.00 x {HL_:.2f}'], *[[t+(', '+u if u else ''), 'Tight door, '+n, ('±' if u else '')+f'{x:.1f}', f'{y_:.1f}', f'{z:.1f}', '0.80 x 1.80' if z < -30 else '0.90 x 2.00'] for t, u, x, y_, z, n in DOORS]], 7, head='Hatches and doors. First number starboard, second port')
    s.table(252, 108, [('At each hatch and at the cabin', 218, 'l')], [[t] for t in ('At least two people, breathing air, warm suits, a line to the watcher at the door', 'Oxygen gauge with alarm, one inside at the door and one at the far end, read outside before the door opens', 'Fan with heater, switch and hose; permit board with names and count; telephone; key of the door with the attendant', 'Lights inside from two circuits, 20 lux on the walk; handrails on both sides 1.07 m, toe board, grating safe on ice', 'Hatch cover flush and tight, two leaves with springs; posts and chain round it while it is open', 'Sign: NITROGEN. NO AIR. -44 TO -84 °C EVERY DAY, WARMER WHEN THE NITROGEN LOOP RUNS.', 'ENTRY ONLY WITH PERMIT, AIR MEASURED, NEVER ALONE. COLD BURNS THE SKIN: GLOVES AND FACE COVER')], 7, head='What stands outside and inside')
    s.notes(['#What this is', 'The space between cistern floor and hull, y -386 to -300.5. The steel there is cold every day and the space is full of dry nitrogen. People go in only to inspect or repair.', '#Way in', 'Two hatches in the floor of the lower engine plant, one a side. Straight stairs at 45° with one landing, tight door in the bulkhead at y -386. No way goes through the cistern.', '#Walks', f'Grating at z {ZW}, over the nitrogen pipes of set M and between the posts. The two long walks are joined at y {YX:.0f}. At the oxygen pipes, x ±13 to ±14.2, a bridge at z {ZO} with 2.0 m headroom.', '#Entry, decided', f'Only with all three doors free: with one lost the longest walk is {q["lost"]:.0f} m. At least two people. Each carries breathing air for the longest way of {q["lost"]:.0f} m and back, counted with double time. Warm suits. A line to a watcher at the door. The space is aired first.', '#Bow end', f'One shaft, starboard, with {NF} flights up to a cabin on the floor of the heat exchanger hall, z -24. The oxygen side is no way out. It passes the drains of hot lead: walls 2 h, insulated.', '#Port bow end', 'It is farther than 60 m from every door, so it gets a camera and no walk. The relief valve RV-35-2 of set P, at (-13, -302), stays there.', '#Stretcher', 'Aft: the stairs are straight and 0.90 m wide. The shaft turns, a stretcher does not go through it.', '#Not known', 'Frames of the hull, where the lead drains run beside the shaft, floor of the plant (taken 1.2 m deep). At the foot of the shaft only 0.1 to 1.2 m are free over the hull plate.', '#See', 'A-296, A-279, S-133, S-162, M-252, M-268, M-269, P-223'], 566)
    s.key([('#e9f0f5', INK, None, 'Cold space, nitrogen'), ('#e3b6e0', PROP, None, 'Walk of grating'), ('w', PROP, None, 'Stairs or shaft'), ('w', '#c0392b', None, 'Hatch'), ('#c0392b', '#c0392b', None, 'Tight door'), ('line', '#2f8fd0', '-', 'Oxygen pipe', .6), ('#d9d2e6', '#7a4fa3', None, 'Nitrogen pipe'), ('#f0d9b8', INK, None, 'Exhaust or relief pipe to the belly'), ('#59656f', INK, None, 'Post under a column, S-133')], 262); s.bar(36, 20, sc); s.save(pdf)
def rows():
    """for A_model_changes.csv: (place, x, y, what, size, why)"""
    q = walks(); o = [('Lower engine plant, HH-35-1 and HH-35-2', f'+-{XL:.2f}', f'{HA+HL_/2:.2f}', f'new hatch in the floor, one a side, tight, two leaves, flush, with stairs down at 45 degrees to z {ZW}', f'1.00 x {HL_:.2f} clear', 'way into the space under the cistern')]
    o += [((f'Space under the cistern, {t}' if z < -30 else f'Heat exchanger hall starboard, {t}')+(f' and {u}' if u else ''), ('+-' if u else '')+f'{x:.2f}', f'{y:.2f}', f'new tight pressure door, {n}', ('0.80 x 1.80' if z < -30 else '0.90 x 2.00')+f' clear, sill z {z:.1f}', 'space full of nitrogen at -44 to -84 degC, entry with permit only') for t, u, x, y, z, n in DOORS]
    o.append(('Heat exchanger hall starboard, shaft at the bow end', f'{SHF.centroid.x:.2f}', f'{SHF.centroid.y:.2f}', f'new closed shaft with stairs, {NF} flights, from a cabin on the hall floor down to z {ZO}, walls 2 h', f'outside {SHF.bounds[2]-SHF.bounds[0]:.1f} x {SHF.bounds[3]-SHF.bounds[1]:.1f}, cabin {CABH:.1f} high', 'no walk under the cistern over 60 m')); o.append(('Space under the cistern, walks', '', '', 'walks of grating with handrails, middle lines: '+'; '.join(' to '.join(f'({x:.1f}, {y:.1f})' for x, y in l) for l in LINES), f"{WL} and {WV} wide, z {ZW}, {q['length']:.0f} m", f"longest walk to a door {q['all']:.0f} m. Not seen from any room")); return o
def check():
    bad = []; q = walks(); bad += [f'under the cistern: {k} {q[k]:.1f} m' for k in ('all', 'side', 'bow') if q[k] > 60]; g = grating()
    for n, F, b in (*[('plant_l', PF, m_(box(XL-.5, HA, XL+.5, HA+HL_), s)) for s in (1, -1)], ('heat_s', HF, SHF)): bad += [f'under the cistern: {n} thing at {tuple(round(v, 1) for v in l.bounds)}' for h_ in np.arange(.1, 2.6, .25) for l in TK.cut(n, 2, F+h_) if l.intersects(b) and l.length < 60]
    bad += [f'walk hits post {x:.0f} {y:.0f}' for x, y, h in POST if g.distance(box(x-h, y-h, x+h, y+h)) < .1]; bad += [f'walk hits {n}' for n, x, y, r in PIPES for s in (1, -1) if g.distance(Point(s*x, y)) < r+.15]; bad += [f'nitrogen pipe over the walk {l[0]}' for l, d, z in MP if z+d/2 > ZW-.12]
    bad += [f'hull above the walk at {x:.0f}' for x, y in ((57.5, YS), (44., BR), (10., YE), (50., -319.8)) if hull_z(x, y+.03) > ZW-.3]; bad += ['hull at the foot of the shaft'] if any(hull_z(x, y) > z-.05 for x, z in foot().exterior.coords if z < -45 for y in (-325.9, -320.7)) else []
    return sorted(set(bad))
def jobs(): return [('A-296B', sheet_, ('A-296B',))]
