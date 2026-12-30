"""Drawing helpers for the plumbing and fire sheets: pipes in the lane, rooms at large scale, simple flow diagrams."""
from plumb_kit import *
import plumb_calc as PC
WET = '#2b6cb0'
FIXC = {'WC': '#6a3d9a', 'LAV': '#6fb1e8', 'SH': '#2f7fc4', 'SK': '#3cb4a0', 'GT': '#8c6d46', 'DW': '#b98bd0', 'DF': '#9fd3f0', 'EW': '#f0b400', 'HB': '#2ca25f', 'FD': '#444444', 'WM': '#d07fb0', 'MS': '#c28e5a'}
LW = lambda dn: .22+.0028*dn
def lines_of(T, sy, slot, sc, order):
    """lane distance of a system on an edge: its real place to 1:250; at smaller scales the pipes are drawn 0.7 mm apart"""
    if sc <= 250: return lambda a, b: slot.get(key(a, b), {}).get(sy, (LANE[0]+.3, 0))[0]
    k = order.index(sy)-(len(order)-1)/2; mm = min(.75, 3.6/len(order)); return lambda a, b: (LANE[0]+LANE[1])/2+k*mm*sc/1000
key = PC.key
def draw_mains(ax, pl, T, sy, dnk, uf, clip, sc, c=None, ls='-', lw=None):
    """one system of one tree in the lane -> {edge: (P, Q) in ship metres}"""
    E = lane_ends(T, uf, 'length'); out = {}
    for (a, b), (p, q) in E.items():
        dn = T.edges[a, b].get(dnk)
        if not dn or not clip.contains(Point((a[0]+b[0])/2, (a[1]+b[1])/2)): continue
        out[a, b] = (p, q); line(ax, [t2(p), t2(q)], c or COL[sy], lw or LW(dn), 6, ls)
    return out
def tags_on(ax): return ax.__dict__.setdefault('tags_', [])
def size_tags(ax, pl, T, keys, abb, clip, sc, side=.42, mm=1.8, c=INK, least=9):
    """one tag per run of constant sizes, in the corridor beside the lane. Returns runs that had no room for it"""
    runs = []; seen = set(); g = nx.DiGraph(); g.add_nodes_from(T)
    for a, b in T.edges: g.add_edge(a, b, k=tuple(T.edges[a, b].get(k) or 0 for k in keys), length=T.edges[a, b]['length'])
    left = 0; 
    for pts, e in sorted(R.runs_of(g), key=lambda q: -LineString(q[0]).length):
        if not any(e['k']): continue
        m = ' '.join(f'{ab}{v}' for ab, v in zip(abb, e['k']) if v); done = False; segs = sorted(((math.dist(a, b), a, b) for a, b in zip(pts, pts[1:])), reverse=True)
        cl = []
        for l, a, b in segs:
            if cl and cl[-1][1] == a: pass
            if clip.contains(Point((a[0]+b[0])/2, (a[1]+b[1])/2)): cl.append((l, a, b))
        L = LineString(pts)
        if not cl or L.length*1000/sc < least: left += bool(cl); continue
        sp = []
        for f in (.5, .35, .65, .2, .8, .1, .9, .05, .95):
            p = L.interpolate(f, normalized=True); i = min(range(len(pts)-1), key=lambda i: LineString(pts[i:i+2]).distance(p)); a, b = pts[i:i+2]
            for u in ((side, .1, .75) if sc <= 250 else (side*sc/250+.4, side*sc/250+1.4, -side*sc/250-2.2)): q = np.array((p.x, p.y))+R.u_side(a, b)*u; sp.append((*t2(q), text_angle(t2(a), t2(b))))
        far = [v for v in sp if not any(m == t and math.dist(v[:2], w) < 22*ax.mm for t, w in tags_on(ax))]       # not the same size twice side by side
        if not far: continue
        done = pl.put(far, m, mm, c); left += not done
        if done: tags_on(ax).append((m, tuple(ax.texts[-1].get_position())))
    return left
def fixture(ax, k, g, z=7, lab=None, tf=T2):
    draw(ax, tf(g), FIXC[k], INK, .1, z); c = g.centroid
    if k in ('SH', 'EW'): b = polys(tf(g))[0].exterior.coords; ax.plot([b[0][0], b[2][0]], [b[0][1], b[2][1]], c=INK, lw=.3, zorder=z+.1); ax.plot([b[1][0], b[3][0]], [b[1][1], b[3][1]], c=INK, lw=.3, zorder=z+.1)
    if k == 'WC': m = tf(c.buffer(min(FIX_W/2, .16) if False else .13)); draw(ax, m, 'w', INK, .1, z+.1)
def branch(r, start, c, off):
    """points from the lane through the corridor wall, along it and into the room to c; off = place of this pipe beside the others"""
    p, n, t = entry(r); e = p+n*(.30+off)+t*off; k = float(np.dot(np.subtract(c, e), t)); b = np.array(on_near(start, p, n)); return [tuple(np.array(start)+t*0), tuple(p+t*off+n*0), tuple(e), tuple(e+t*k), tuple(c)]
def on_near(s, p, n): return s
def nearest_on(E, p):
    """closest point of the drawn main to p"""
    best = None
    for a, b in E.values(): q = on_line(p, a, b); d = math.dist(p, q); best = (d, q) if best is None or d < best[0] else best
    return best[1] if best and best[0] < 6 else None
# ---- one room, big
class RoomView:
    """a room drawn level on the sheet, whatever its angle on the ship. rv.t maps ship metres to view metres"""
    def __init__(s, sh, r, x, y, w, h, sc, title=None, furn=True, margin=3.1, extra=(), center=None, turn=None):
        o, u, v, lu, lv = axes(r); a = -math.degrees(math.atan2(u[1], u[0])) if turn is None else turn; s.r, s.sh = r, sh; c = center or tuple(np.array(r.fp.minimum_rotated_rectangle.centroid.coords[0])); s.c = c; s.a = a
        if r.door is not None and turn is None:
            q = affinity.rotate(affinity.translate(Point(R.door_point(r)), -c[0], -c[1]), a, origin=(0, 0)); s.a = a+180 if q.y > .3 or (abs(q.y) < .3 and q.x > 0) else a
        if r.door is not None and center is None: s.c = c = tuple(np.array(c)-entry(r)[1]*1.35)
        s.ax = sh.view(x, y, w, h, -w*sc/2000, -h*sc/2000, sc, kind='room'); s.sc = sc; d = r.deck; near = unary_union([r.fp, *extra]).buffer(margin, join_style=2); s.near = near; ax = s.ax
        draw(ax, s.t(d.hall.intersection(near)), HALLC, 'none', 0, 1); draw(ax, s.t(d.wall_cut.intersection(near)), '#7b858d', 'none', 0, 4); [draw(ax, s.t(g), '#cfe8f7', GLAZ, .18, 4.1) for g in d.glaz if g.intersects(near) and g.centroid.within(near)]; draw(ax, s.t(r.fp), 'w', 'none', 0, 1.2)
        for q in d.doors:
            if q.get('poly') is not None and q['kind'] != 'open' and q['poly'].centroid.within(near): draw(ax, s.t(q['poly']), 'w', '#c0392b', .2, 4.2)
        if furn:
            W_, F = G.items(r); [draw(ax, s.t(p), FURN, '#a3acb3', .12, 2.4) for p in sorted(F, key=lambda p: -p.area)]; [draw(ax, s.t(p), '#7b858d', 'none', 0, 3.5) for p in W_]
        s.box = (x, y, w, h); sh.t(x, y+h+1, (title or f'{r.id} {r.type}')+f', 1:{sc}', 10, w='bold')
    def t(s, g): return affinity.rotate(affinity.translate(g, -s.c[0], -s.c[1]), s.a, origin=(0, 0))
    def p(s, p): q = s.t(Point(p)); return (q.x, q.y)
    def line(s, pts, c, lw=.35, ls='-', z=6): line(s.ax, [s.p(q) for q in pts], c, lw, z, ls)
def cut_walls(sh, rv): return rv
def flow_box(s, x, y, w, h, title, sub='', fc='#eef3f7', ec=INK, size=7.5):
    s.p.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec=ec, lw=.9, zorder=3)); L = textwrap.wrap(title, max(6, int(w/(size*.215)))); S_ = [q for l in sub.split('\n') if l for q in textwrap.wrap(l, max(6, int(w/((size-1)*.205))))]; n = len(L)*size*.42+len(S_)*(size-1)*.42; yy = y+h/2+n/2
    for l in L: s.t(x+w/2, yy, l, size, w='bold', ha='center', va='top', zorder=5); yy -= size*.42
    for l in S_: s.t(x+w/2, yy, l, size-1, ha='center', va='top', zorder=5); yy -= (size-1)*.42
    if n > h: print('BOX TEXT TOO TALL', s.no, title, round(n), h)
    return (x, y, w, h)
def flow_line(s, pts, c=INK, lw=1.3, txt=None, at=None, arrow=True, ls='-', size=6.5, ha='center', va='bottom'):
    s.p.plot(*zip(*pts), c=c, lw=lw, ls=ls, zorder=2, solid_joinstyle='miter')
    if arrow: s.p.annotate('', pts[-1], pts[-2], arrowprops=dict(arrowstyle='-|>', lw=lw, color=c, shrinkA=0, shrinkB=0, mutation_scale=9), zorder=4)
    if txt: q = at or ((pts[0][0]+pts[1][0])/2, (pts[0][1]+pts[1][1])/2+1); s.t(*q, txt, size, c=c, ha=ha, va=va, bbox=dict(fc='w', ec='none', pad=.3, alpha=.9), zorder=6)
def symbol(s, kind, x, y, r=2.2, c=INK):
    """valve and pump symbols on diagrams, in sheet mm"""
    P = s.p; L = lambda q, **k: P.add_patch(plt.Polygon(q, closed=True, fc='w', ec=c, lw=.9, zorder=5, **k))
    if kind == 'valve': L([(x-r, y-r*.6), (x-r, y+r*.6), (x+r, y-r*.6), (x+r, y+r*.6)])
    elif kind == 'valve_v': L([(x-r*.6, y-r), (x+r*.6, y-r), (x-r*.6, y+r), (x+r*.6, y+r)])
    elif kind == 'prv': L([(x-r*.6, y-r), (x+r*.6, y-r), (x-r*.6, y+r), (x+r*.6, y+r)]); P.plot([x, x+r*1.6], [y, y], c=c, lw=.9, zorder=5); s.t(x+r*1.8, y, 'PRV', 5.5, va='center', zorder=6)
    elif kind == 'pump': P.add_patch(plt.Circle((x, y), r, fc='w', ec=c, lw=.9, zorder=5)); L([(x-r*.6, y-r*.75), (x-r*.6, y+r*.75), (x+r*.95, y)])
    elif kind == 'pump_v': P.add_patch(plt.Circle((x, y), r, fc='w', ec=c, lw=.9, zorder=5)); L([(x-r*.75, y-r*.6), (x+r*.75, y-r*.6), (x, y+r*.95)])
    elif kind == 'meter': P.add_patch(plt.Circle((x, y), r*.9, fc='w', ec=c, lw=.9, zorder=5)); s.t(x, y, 'M', 5.5, ha='center', va='center', zorder=6)
    elif kind == 'check': L([(x-r, y-r*.6), (x-r, y+r*.6), (x+r, y)]); P.plot([x+r]*2, [y-r*.6, y+r*.6], c=c, lw=.9, zorder=5)
def columns(s, x, y, cols, rows, n, gap=6, **k):
    """a long table in several columns side by side, n rows each"""
    W = sum(c[1] for c in cols)
    for i in range(0, len(rows), n): s.table(x+(i//n)*(W+gap), y, cols, rows[i:i+n], **k)
def title(s, x, y, m, size=10): s.t(x, y, m, size, w='bold')
