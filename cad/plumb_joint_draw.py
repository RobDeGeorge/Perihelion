"""Sheet P-236: the joint of every deck main with its riser, plan of all wet riser rooms"""
import plumb_types
from plumb_draw import *
import plumb_joint as J
from plumb_stores import keys
def sheet(jo, no, runs, pdf):
    """jo: joints of plumb_joint.joints(); no {deck: floor}; runs: P and F, for the risers"""
    s = Sheet('P-236', 'Deck mains to the risers, all decks', '1:40', 'Wet riser rooms forward and aft, plans under the ceiling'); M = J.other('M'); inv = {v: k for k, v in NAME.items()}; T = []; dk = lambda q: int(q[2].split('-')[1][:2]); aft = lambda q: q[3][-1][1] < 0; sc = 40; vw, vh = 74, 138
    for end in ('fwd', 'aft'): T += [(end, d) for d in sorted({dk(q) for q in jo if aft(q) == (end == 'aft')})]
    for n, (end, d) in enumerate(T):
        x0, x1, y0, y1 = J.ROOMS[end]; z = no[d]; X0, Y0 = 24+n % 7*94, 408-n//7*171; ax = s.view(X0, Y0, vw, vh, x0-.10, y0-.12, sc, z=0); mine = sorted((q for q in jo if dk(q) == d and aft(q) == (end == 'aft')), key=lambda q: max(p[2] for p in q[3]))
        s.t(X0+2, Y0+vh+4, f"Deck {d}{', aft' if end == 'aft' else ''}", 9, w='bold'); d != 38 and (draw(ax, box(x0-.1, y1, x1+.1, y1+.3), '#c9cfd4', 'none', 0, 1), draw(ax, box(x0, y0, x1, y1), '#fbfbf9', INK, .35, 1.1)); clip = box(x0-.1, y0, x1+.1, y1+.46)
        for m in M:
            for a, b in zip(m['pts'], m['pts'][1:]):
                if m['sys'].startswith(('chilled', 'heating')) and max(a[2], b[2]) > z+2.2 and min(a[2], b[2]) < z+3.7 and min(a[0], b[0]) < x1 and max(a[0], b[0]) > x0-.1 and y0 < max(a[1], b[1]) and min(a[1], b[1]) < y1: g = Point(a[:2]).buffer(m['d']/2) if math.dist(a[:2], b[:2]) < .02 else LineString([a[:2], b[:2]]).buffer(m['d']/2, cap_style=2); draw(ax, g.intersection(clip), '#e4e7ea', '#a3acb3', .13, 2)
        for q in runs:
            for a, b in zip(q['pts'], q['pts'][1:]):
                if q['tag'].endswith('riser') and math.dist(a[:2], b[:2]) < .02 and min(a[2], b[2]) < z+3 and max(a[2], b[2]) > z+1 and x0 < a[0] < x1 and y0 < a[1] < y1: draw(ax, Point(a[:2]).buffer(max(q['d'], .04)/2), 'w', COL[inv.get(q['sys'], 'fil')], .5, 6)
        for k, (st, nm, tag, P, dd) in enumerate(mine):
            sy = inv[nm]; ln = [p[:2] for i, p in enumerate(P) if i == 0 or math.dist(p[:2], P[i-1][:2]) > .004]; g = LineString(ln).buffer(max(dd, .025)/2, cap_style=2, join_style=2) if len(ln) > 1 else Point(ln[0]).buffer(dd/2); draw(ax, g.intersection(clip), COL[sy], 'w', .25, 5)
            a, b = max(zip(P, P[1:]), key=lambda e: abs(e[0][1]-e[1][1])); top, bot = min(max(a[1], b[1]), y1-.1), min(a[1], b[1]); yv = top-.35-.68*(k % 5)
            yv > bot and ax.text(a[0], yv, f'{ABB[sy].strip()} {a[2]-z:.2f}', fontsize=6.2, rotation=90, ha='center', va='center', color=INK, zorder=9, bbox=dict(fc='w', ec='none', pad=.2, alpha=.85))
    y = s.notes(['#What it shows', f'{len(jo)} joints. In every deck the mains run along the corridor in front of the riser room. Each one gets a branch through the wall over the door, runs under the ceiling and ends on the axis of its riser.', '#Figures', 'Letters: system. Number: height of the pipe axis over the floor, m, in the long part of the way.', '#Room under it', f'Lowest underside {J.LOW:.2f} m in the room and {J.LOWC:.2f} m in the corridor, so the door (2.10 m) and the way to the valves stay free. Top at most {J.HIGH:.2f} m, under the slab.', '#Free space', f'{J.FREE*1000:.0f} mm between two pipes with their insulation. Beside the rows of mains it can be less, at least {J.NEAR*1000:.0f} mm: the rows are that tight.', '#Valves', 'One stop valve in each joint in the riser room, over 2.2 m: reached from a step. Sprinklers: the deck valve set of F-501 with a chain wheel.', '#Holes for Structure', f'{sum(q[4] != "no wall" for q in rows(jo, no)[1:])} sleeves in the wall between corridor and riser room, y {J.ROOMS["fwd"][3]:.1f} forward and {J.ROOMS["aft"][3]:.1f} aft: list P_joints.csv.', '#Deck 38', 'No riser room: the risers end in the Ready room. The vacuum main ends in the station VS-38, its pump sends the soil up SD to VS-36 (P-209).', '#Not checked', 'Deck beams in these rooms: no list gives their places. Weight on the wall sleeves.', '#See also', 'P-210 riser rooms, P-401, P-402, F-401'], size=8)
    keys(s, [('line', COL[k], '-', f'{ABB[k].strip()}  {NAME[k]}') for k in ('cw', 'hw', 'hwr', 'vac', 'cond', 'air', 'o2', 'n2', 'irr', 'prod', 'feed', 'soil', 'spr')]+[('#e4e7ea', '#a3acb3', None, 'Pipes of set M')], y-3); s.bar(40, 34, 40); s.t(170, 36, 'Bow at the top, starboard to the right', 8); finish(s, pdf)
def rows(jo, no):
    """sleeves in the wall of the riser rooms: tag, set, deck, x, y, z, outside mm, sleeve mm, length of the joint m"""
    o = [('tag', 'set', 'system', 'deck', 'x', 'y', 'z', 'outside mm', 'sleeve mm', 'length m')]
    for st, nm, tag, P, d in jo:
        y1 = J.ROOMS['aft' if P[-1][1] < 0 else 'fwd'][3]+.15; e = next(((a, b) for a, b in zip(P, P[1:]) if min(a[1], b[1]) <= y1 <= max(a[1], b[1])), None); a = e and e[0]
        o.append((tag, st, nm, int(tag.split('-')[1][:2]), *((round(a[0], 3), round(y1, 2), round(a[2], 3)) if a else ('no wall', '', '')), round(d*1000), math.ceil((d*1000+40)/10)*10, round(sum(math.dist(a, b) for a, b in zip(P, P[1:])), 2)))
    return o
