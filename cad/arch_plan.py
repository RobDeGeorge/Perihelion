"""How the architectural plans are drawn: walls by type, proposed furniture, stairs with true flights, and tags that are placed where they fit."""
import functools, arch_data as A, arch_layout as Y, sheet as K; from sheet import *
from matplotlib.textpath import TextPath; from matplotlib.font_manager import FontProperties
from shapely.prepared import prep
W3C, W4C, H1C, PROP = '#9c3b22', '#3f6f9c', '#11181f', '#dbe7dc'
PB1C, V0C = '#7a1fa2', '#c9c4b8'; BWALL = dict(W1='#59656f', W2=WALLC, W3=W3C, W4=W4C, H1=H1C, PB1=PB1C, V0=V0C)
@functools.lru_cache(None)
def width(m, bold=False): return TextPath((0, 0), m, size=1, prop=FontProperties(family='DejaVu Sans', weight='bold' if bold else 'normal')).get_extents().width*.3528 if m.strip() else 0
def tbox(x, y, lines, fs, an, mm, pad=.45):
    """rectangle that a centred text block takes, in view metres. mm = metres per mm of paper"""
    w = max(width(l) for l in lines)*fs/2+pad; h = len(lines)*fs*.3528*1.2/2+pad*.6; return affinity.rotate(box(x-w*mm, y-h*mm, x+w*mm, y+h*mm), an, origin=(x, y))
class Tags:
    """remembers what is taken on one view"""
    def __init__(s, ax): s.ax, s.mm, s.used, s.lost = ax, ax.mm, [], []
    def free(s, g): return not any(g.intersects(u) for u in s.used)
    def put(s, x, y, lines, fs, an=0, c=INK, bg='w', alpha=.85, z=10): s.used.append(tbox(x, y, lines, fs, an, s.mm)); s.ax.text(x, y, '\n'.join(lines), fontsize=fs, rotation=an, rotation_mode='anchor', ha='center', va='center', color=c, zorder=z, linespacing=1.12, **({'bbox': dict(fc=bg, ec='none', alpha=alpha, pad=.3)} if bg else {}))
def angles(r):
    v = t2(r.along); a = (math.degrees(math.atan2(v[1], v[0]))+90) % 180-90; e = r.fp.minimum_rotated_rectangle.exterior.coords; k = max(range(2), key=lambda i: math.dist(e[i], e[i+1])); v = t2(np.subtract(e[k+1], e[k])); b = (math.degrees(math.atan2(v[1], v[0]))+90) % 180-90
    o = lambda a: (a+90.1) % 180-90.1; q = []
    for x in ((b, o(b+90)) if r.shaped else (a, o(a+90))): x = 0 if abs(x) < 1 else -90 if abs(abs(x)-90) < 1 else x; q.append(x)
    return q
def wrap(t):
    w = t.split(); return [t] if len(w) < 2 else min(([' '.join(w[:i]), ' '.join(w[i:])] for i in range(1, len(w))), key=lambda p: max(map(len, p)))
def room_label(T, r, items=(), detail=True, c=INK, sizes=(6.5, 6), bold=False, more=None, avoid=False):
    """finds the place in the room where the fullest version of the tag fits, least over furniture"""
    P = T2(r.fp); area = f'{r.fp.area:.0f} m²'; V = ([[r.id, r.type, area], [r.id, *wrap(r.type), area]] if detail else [])+[[r.id, r.type], [r.id, *wrap(r.type)], [f'{r.id} {r.type}'], [r.id]]
    if more: V = [[r.id, r.type, *more], [r.id, *wrap(r.type), *more], [r.id, *more], [f'{r.id} {more[0]}'], [r.id]]
    F = unary_union([T2(p) for p in items]) if items else Polygon(); c0 = P.centroid if P.contains(P.centroid) else P.representative_point(); x0, y0, x1, y1 = P.bounds; n = 15 if P.area > 25 else 21; pts = [(x0+(x1-x0)*i/n, y0+(y1-y0)*j/n) for i in range(1, n) for j in range(1, n)]+[(c0.x, c0.y)]; pts = [p for p in pts if P.contains(Point(p))]; pts.sort(key=lambda p: math.dist(p, (c0.x, c0.y))); D = math.sqrt(P.area)
    for strict, pad in ([(True, .35), (True, .02)] if avoid and not F.is_empty else [])+[(False, .35), (False, .02)]:
        inn = prep(P.buffer(-pad*T.mm))
        for v in (V if not strict else [q for q in V if len(q) > 1 or ' ' in q[0]]):
            for fs in sizes:
                best = None
                for an in angles(r):
                    for p in pts:
                        g = tbox(*p, v, fs, an, T.mm, .3)
                        if not inn.covers(g) or not T.free(g) or (strict and F.intersects(g)): continue
                        s = (F.intersection(g).area/g.area if not F.is_empty else 0)*D*1.5+math.dist(p, (c0.x, c0.y))+(an != angles(r)[0])*.3*D
                        if best is None or s < best[0]: best = (s, p, an)
                        if F.is_empty or s < .15*D: break
                if best: T.put(*best[1], v, fs, best[2], c, alpha=.8); return True
    T.lost.append(r); return False
def side_label(T, tip, lines, fs=6, c=INK, reach=(5, 8, 12, 17, 23, 30), clear=None, start=0):
    """tag with a thin line to its place, put in the nearest free spot"""
    q = T.ax.get_xlim(), T.ax.get_ylim()
    for d in reach:
        for a in sorted(range(start, start+360, 20), key=lambda a: min(a-start, start+360-a)):
            x, y = tip[0]+d*T.mm*math.cos(math.radians(a)), tip[1]+d*T.mm*math.sin(math.radians(a)); g = tbox(x, y, lines, fs, 0, T.mm, .6)
            if T.free(g) and (clear is None or not clear.intersects(g)) and q[0][0] < g.bounds[0] and g.bounds[2] < q[0][1] and q[1][0] < g.bounds[1] and g.bounds[3] < q[1][1]:
                e = g.exterior.interpolate(g.exterior.project(Point(tip))).coords[0]; l = LineString([tip, e])
                if any(u.intersects(l) and u.distance(Point(tip)) > .1*T.mm for u in T.used): continue
                T.ax.plot([tip[0], e[0]], [tip[1], e[1]], c=c, lw=.45, zorder=9.5); T.put(x, y, lines, fs, 0, c, alpha=.95); return True
    T.lost.append(lines); return False
PBC = '#7a1fa2'
def door_tags(T, d, clip, scale, c='#8a2b1c', fs=6, which=lambda e: True):
    """number of the door in the corridor in front of it. The full tag is D-<deck>-<number>"""
    hall = T2(d.hall); rh = prep(hall.buffer(-.1*T.mm))
    for e in A.doors(d.z):
        q = e['q']; p = np.array(q['p'])
        if not clip.contains(Point(p)) or not which(e): continue
        if q['kind'] == 'open' and 'CARGO BAY' in q.get('label', ''): T.put(*t2((p[0]+math.copysign(2.35, p[0]), p[1])), [e['n']], fs, 0, c, 'w'); continue
        if q['kind'] in ('open', 'sealed'): q2 = t2(p); m = [e['n'], *wrap(A.say(q['label']))] if q['kind'] == 'sealed' else [f"{e['n']} {A.say(q['label'])}"]; near = T2(d.wall.intersection(Point(p).buffer(25)).buffer(.5)); side_label(T, q2, m, fs, c, clear=near) or (T.lost.pop(), side_label(T, q2, m, fs, c)); continue
        n, t = q['n'], q['t']; ok = False
        for off in (2.0, 3.6, 5.2):
            for s in (0, .8, -.8, 1.8, -1.8, 3., -3.):
                o = t2(p-n*off*T.mm+t*s*T.mm*1.6); g = tbox(*o, [e['n']], fs, 0, T.mm, .25)
                if rh.covers(g) and T.free(g): T.put(*o, [e['n']], fs, 0, c, None); ok = True; break
            if ok: break
        if not ok: side_label(T, t2(p-n*.3), [e['n']], fs, c, (4, 6, 9, 13))
def draw_links(ax, z, clip, T=None, fs=6.5):
    """the doors from room to room"""
    for e in A.links():
        if e['z'] != z or not clip.contains(Point(e['p'])): continue
        g = T2(e['poly']); pd = e['type'] == 'RD1'; draw(ax, g, 'w', PBC if pd else '#c0392b', .25, 4.4); a, b = (np.array(e['p'])+e['t']*k*.55 for k in (-1, 1)); pd and line(ax, [t2(a), t2(b)], PBC, 1.1, 4.5)
        if T is not None: T.used.append(g); d = DK[z]; side_label(T, t2(e['p']), [e['tag']], fs, PBC if pd else '#8a2b1c', (6, 9, 12, 16, 21, 27), clear=T2(d.wall.intersection(Point(e['p']).buffer(20)).buffer(.3)))
def stair_geo():
    """calculated stair: see sheet A-505. -> dict(R, n, G, width, landing...)"""
    n = 20; R = PITCH/n; land = B.DOOR_CLEAR; S_W, S_L = 2.6, 4.55; go = math.floor((S_L-2*land)/(n/2-1)*100+1e-6)/100; return dict(n=n, R=R, G=go, w=(S_W-.1)/2, land=(S_L-go*(n/2-1))/2, pitch=math.degrees(math.atan(R/go)), blondel=2*R+go, W=S_W, L=S_L)
import basis as B
def stairs(ax, d, clip, scale, c=INK, T=None):
    g = stair_geo()
    for n, k, b in d.shaft:
        if not clip.contains(b.centroid): continue
        x0, y0, x1, y1 = b.bounds; draw(ax, T2(b), 'w', c, .15, 3); xc = (x0+x1)/2; P = lambda p, q, w=.35, z=3.2: ax.plot(*zip(t2(p), t2(q)), c=c, lw=w, zorder=z)
        if k == 'stair':
            for i in range(int(g['n']/2)): u = y0+g['land']+g['G']*i; P((x0, u), (x1, u))
            draw(ax, T2(box(xc-.05, y0+g['land'], xc+.05, y1-g['land'])), INK, 'none', 0, 3.4); T and T.used.append(T2(b))
        else: P((x0, y0), (x1, y1)); P((x0, y1), (x1, y0)); T and T.used.append(T2(b))
def plan(ax, d, clip, scale, labels=True, furn=True):
    """replaces sheet.plan on architectural sheets"""
    cl = lambda g: T2(g.intersection(clip)); h = cl(G.hull(d.z)); draw(ax, h, '#f6f3ee', '#8a8f94', .35, 1); free = h.difference(T2(d.plate)); draw(ax, free, 'none', '#d8d0c4', .0, 1.1, hatch='///'); draw(ax, cl(d.duct), DUCTC, '#8a8175', .1, 1.4); draw(ax, cl(d.space), 'w', 'none', 0, 1.5); draw(ax, cl(d.hall), HALLC, 'none', 0, 1.6); cutters = unary_union(d.cut+d.glaz)
    for k, g in A.walls(d.z).items(): draw(ax, cl(g.difference(cutters)), BWALL[k], 'none', 0, 4)
    draw(ax, cl(unary_union(d.glaz).intersection(unary_union([d.plate, d.bay_walls]))) if d.glaz else Polygon(), '#cfe8f7', GLAZ, .13, 4.1); T = ax.tags = Tags(ax); __import__('arch_holes').reserve(T, d.z, clip); L = Y.everything(); items = {}
    for r in d.rooms:
        if not clip.contains(r.fp.centroid): continue
        if r.area == 'Hangar' and r.h > 7: draw(ax, T2(r.fp), '#fbfaf6', INK, .35, 2)
        if furn and scale <= 250:
            W_, F = G.items(r); items[r.id] = F; [draw(ax, T2(p), FURN, '#8d979f', .09, 3) for p in F]; [draw(ax, T2(p), WALLC, 'none', 0, 3.5) for p in W_]
            for o in L.get(r.id, ([], []))[0]: draw(ax, T2(o['poly']), PROP, '#7f9a86', .09, 3); items[r.id] = items.get(r.id, [])+[o['poly']]
    for q in d.doors:
        if not clip.contains(Point(q['p'])) or q['poly'] is None: continue
        draw(ax, T2(q['poly']), 'w', '#c0392b', .13, 4.2); a, b = np.array(q['p'])-q['t']*q['w']/2+q['n']*.06, np.array(q['p'])+q['t']*q['w']/2+q['n']*.06; ax.plot(*zip(t2(a), t2(b)), c='#c0392b', lw=.9, zorder=4.3, solid_capstyle='butt'); T.used.append(T2(q['poly']))
    draw_links(ax, d.z, clip, T)
    if d.z == 0:
        import arch_garden as Q
        if clip.intersects(Q.ROOM): Q.draw_garden(ax, clip); [T.put(*t2(p), l, 7, bg=Q.LAWN) for p, l in (((33, 221), ['Garden, park']), ((Q.POND[0], Q.POND[1]), ['Pond']), ((-32, 245), ['Garden, crops']), ((-7.4, 246), ['Ridge', f'+{Q.RIDGE:.1f}'])) if clip.contains(Point(p))]
    if d.z in (0, -4): import arch_halls as HL; HL.draw_deck(ax, d.z, clip, T); import arch_fab as FB; FB.draw_deck(ax, d.z, clip, T, out=False)
    if d.z == -24: import arch_veh as VE; VE.draw_deck(ax, d.z, clip, T)
    [line(ax, [t2(p) for p in l.coords], PBC, 1.1, 4.65) for _, l in A.bulk_steps(d.z) if clip.contains(l)]
    for nm, l in A.bulkheads(d.z):
        l = l.intersection(clip); l = max(getattr(l, 'geoms', [l]), key=lambda q: q.length)
        if l.length < 1: continue
        line(ax, [t2(p) for p in l.coords], PBC, .8, 4.6, (0, (10, 2.5, 2, 2.5))); e = max(l.coords, key=lambda p: (p[1] if nm[3:] else -p[0])); T.put(*t2(np.add(e, (0, 5) if nm[3:] else (-6, 3.2))), [nm], 7, 0, PBC)
    stairs(ax, d, clip, scale, T=T)
    if labels:
        R = sorted([r for r in d.rooms if clip.contains(r.fp.centroid)], key=lambda r: r.fp.area); [room_label(T, r, items.get(r.id, ())) for r in R]; lost = [r for r in T.lost]; T.lost = []; door_tags(T, d, clip, scale)
        for n, k, b in d.shaft:
            if clip.contains(b.centroid): x0, y0, x1, y1 = b.bounds; shaft_label(T, d, b, 'Stairs '+A.STAIRS[n] if k == 'stair' else k.capitalize())
        for r in lost:
            if not side_label(T, t2(r.c.coords[0]), [r.id, r.type], clear=T2(d.wall)): T.lost.pop(); side_label(T, t2(r.c.coords[0]), [r.id], reach=(5, 8, 12, 17, 23, 30, 38, 46))
        T.lost and print('NO PLACE FOR A TAG', d.no, [getattr(q, 'id', q) for q in T.lost])
    if d.z == 0: import arch_fab as FB; FB.outline(ax, clip, T.used)
    if d.z == -4 and clip.intersects(A.POND):
        lab = [f'Pond above, ceiling {min(r.h for r in A.under_pond()):.2f}']; x0, y0, x1, y1 = T2(A.POND).bounds; q = sorted(((x, y) for x in np.arange(x0, x1, .5) for y in np.arange(y0, y1, .5)), key=lambda p: math.dist(p, ((x0+x1)/2, (y0+y1)/2)))
        p = next((p for p in q for g in [tbox(*p, lab, 6, 0, ax.mm, .3)] if T.free(g) and not g.intersects(T2(d.wall))), None); p and T.put(*p, lab, 6, 0, '#2b6f94', bg=None)
        e = T2(A.POND).exterior.difference(unary_union([u.buffer(.15) for u in T.used])); [line(ax, list(g.coords), '#2b6f94', .5, 5, (0, (5, 2.5))) for g in getattr(e, 'geoms', [e])]
def shaft_label(T, d, b, m, c=INK):
    """name of a stair or lift: inside at the middle if it fits, else on a line"""
    x0, y0, x1, y1 = b.bounds; T.used = [u for u in T.used if u.symmetric_difference(T2(b)).area > .01]; P = T2(b)
    for l in ([m], m.split(' ')):
        for an in (0, -90):
            g = tbox(P.centroid.x, P.centroid.y, l, 6, an, T.mm, .3)
            if P.contains(g): T.put(P.centroid.x, P.centroid.y, l, 6, an, c, alpha=1.); T.used.append(P); return
    T.used.append(P); side_label(T, (P.centroid.x, P.centroid.y), [m], 6, c, clear=T2(d.wall), start=180, reach=(5, 8, 12, 17, 23, 30, 38, 46)) or (T.lost.pop(), side_label(T, (P.centroid.x, P.centroid.y), [m], 6, c, start=180, reach=(3, 4, 5, 6, 8, 10, 12, 15, 18, 22)))
def adim(ax, a, b, off, size=6, txt=None):
    """as sheet.dim, with a white ground under the number and room for short lengths"""
    a, b = np.array(a, float), np.array(b, float); n = len(ax.texts); dim(ax, a, b, off, size, txt); t = ax.texts[-1]; t.set_bbox(dict(fc='w', ec='none', alpha=.9, pad=.2)); L = math.dist(a, b)/ax.mm
    if width(t.get_text())*size > L-1.5: d = (b-a)/np.linalg.norm(b-a); x, y = t.get_position(); s = np.sign(d @ np.array((1, .3))) or 1; t.set_position((x+d[0]*(L/2+width(t.get_text())*size/2+1.6)*ax.mm, y+d[1]*(L/2+width(t.get_text())*size/2+1.6)*ax.mm))
    return t
def lobby_view(s, d, kind):
    """the aft lift lobby of deck 23 again, 1:150, in the free corner of the sheet that is drawn at 1:1000"""
    c = box(-13, -285, 16, -254); b = T2(c).bounds; k = 150; x, y = VX+364, 372; w, h = (b[2]-b[0])*1000/k, (b[3]-b[1])*1000/k; s.white(x-3, y-3, w+6, h+18) if hasattr(s, 'white') else None; ax = s.view(x, y, w, h, b[0], b[1], k, z=d.z); draw(ax, T2(c), 'w', INK, .25, .5); plan(ax, d, c, k); s.t(x, y+h+4, 'Aft lift lobby and stairs R, 1:150', 9, w='bold')
    return ax
def deck_view(no, title, z, nm, c, extra):
    """as sheet.deck_view for the full plan, on a frame that also shows extra"""
    d = DK[z]; con = unary_union([d.plate, *[r.fp for r in d.rooms]]).intersection(c); fr = unary_union([con, extra]); b = T2(fr).bounds; sc = pick(b[2]-b[0]+8, b[3]-b[1]+8); s = Sheet(no, title, sc, f'Deck {d.no}, floor level {z:+.2f} m, {nm}', where=(z, unary_union([con.buffer(1.5).buffer(-1.5).simplify(.5), extra]))); ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc, z=z); grid(ax, s, VX, VY, VW, VH, ox, oy, sc); plan(ax, d, unary_union([c, extra.buffer(8, join_style=2)]), sc); s.con = con; s.bar(36, 22, sc); s.bow(200, 24); return s, ax, sc
K.plan = plan
_bar, _bow = Sheet.bar, Sheet.bow          # the bow arrow keeps clear of a long scale bar
def _bar2(s, x, y, scale): u = next(q for q in (.1, .2, .5, 1, 2, 5, 10, 20, 50, 100) if q*1000/scale >= 14); s.bar_end = x+5*u*1000/scale; _bar(s, x, y, scale)
def _bow2(s, x, y): _bow(s, max(x, getattr(s, 'bar_end', 0)+14), y)
Sheet.bar, Sheet.bow = _bar2, _bow2
