"""Drawing help for the M and C sheets: label placing without overlaps, duct and pipe symbols on plans, and symbols for flow and control diagrams (sheet millimetres)."""
import math, functools, collections, numpy as np, sheet as K, route as R; from sheet import *; from shapely.geometry import Polygon, Point, LineString, box; from shapely import affinity; from shapely.strtree import STRtree
SUP, RET, EXH, CHW, HHW, CON, FIRE, CTL = '#1f6fb5', '#c77700', '#4d8b3a', '#0a5c9e', '#c0392b', '#6a7d1f', '#b3261e', '#7a3e9d'
CW_ = .59                                              # mean width of a letter over its nominal size
def tw(m, mm): return len(m)*mm*1.38*CW_              # width on paper of a line set with label(..., mm)
def rect(cx, cy, w, h, an=0): return affinity.translate(affinity.rotate(box(-w/2, -h/2, w/2, h/2), an, origin=(0, 0)), cx, cy)
class Place:
    """keeps text off other text and off what is marked as busy. Everything in view metres"""
    def __init__(s, ax, frame): s.ax, s.k, s.frame, s.busy, s.soft, s.miss = ax, ax.mm, frame, [], [], []; s.bb = []
    def block(s, g):
        if not g.is_empty: s.busy.append(g); s.bb.append(g.bounds)
    def free(s, g): i = next((i for i, q in enumerate(s.busy) if q.equals(g)), None); i is not None and (s.busy.pop(i), s.bb.pop(i))
    def soften(s, g): s.soft.append((g, g.bounds))
    def hit(s, g):
        a = g.bounds
        for q, b in zip(s.busy, s.bb):
            if b[0] < a[2] and b[2] > a[0] and b[1] < a[3] and b[3] > a[1] and q.intersects(g): return True
        return False
    def cost(s, g):
        a = g.bounds; return sum(q.intersection(g).area for q, b in s.soft if b[0] < a[2] and b[2] > a[0] and b[1] < a[3] and b[3] > a[1])
    def size(s, lines, mm): return (max(tw(l, mm) for l in lines)+1.0)*s.k, (len(lines)*mm*1.62+.5)*s.k
    def put(s, lines, spots, mm=1.8, c=INK, inside=None, tip=None, colors=None, force=False, z=11):
        """first free spot (x, y, angle) wins, or the one with the least soft cover. tip = point for a leader line when the text is away from it. Returns True when placed"""
        w, h = s.size(lines, mm); best = None
        for i, (x, y, an) in enumerate(spots):
            g = rect(x, y, w, h, an)
            if not s.frame.contains(g) or inside is not None and not inside.contains(g) or s.hit(g): continue
            q = s.cost(g)/(w*h)+i*.004
            if best is None or q < best[0]: best = (q, x, y, an, g)
            if q < .02 or len(s.soft) == 0: break
        if best is None:
            s.miss.append(lines[0]); return False
        _, x, y, an, g = best; s.block(g.buffer(.15*s.k)); a = math.radians(an); up = np.array((-math.sin(a), math.cos(a))); n = len(lines); step = mm*1.62*s.k
        s.ax.add_patch(plt.Polygon(np.array(g.exterior.coords), fc='w', ec='none', alpha=.55 if colors else .86, zorder=z-.5))
        for i, l in enumerate(lines): p = np.array((x, y))+up*((n-1)/2-i)*step; s.ax.text(*p, l, fontsize=mm/.3528*1.38, rotation=an, rotation_mode='anchor', ha='center', va='center', color=(colors[i] if colors else c), zorder=z)
        if tip is not None:
            q = np.array(min(g.exterior.coords, key=lambda p: math.dist(p, tip))) if not g.contains(Point(tip)) else None
            if q is not None: s.ax.plot([q[0], tip[0]], [q[1], tip[1]], c=c, lw=.13/.3528, zorder=z-.6); s.ax.plot(*tip, 'o', ms=1.3, c=c, zorder=z-.6); 
        return True
def readable(an): an = (an+180) % 360-180; return an-180 if an > 90.5 else an+180 if an <= -89.5 else an
def around(p, k, an=0, rad=(6, 10, 15, 21, 28, 36, 46, 58, 72, 90)):
    """spots round a point, near ones first; k = m per mm"""
    return [(p[0]+r*k*math.cos(t), p[1]+r*k*.8*math.sin(t), an) for r in rad for t in np.linspace(0, 2*math.pi, 16, endpoint=False)]
def grid_in(g, k, an, n=9):
    """spots inside a polygon, the middle first"""
    e = g.minimum_rotated_rectangle; c = e.centroid; q = affinity.rotate(g, -an, origin=c); x0, y0, x1, y1 = q.bounds; P = [(x0+(x1-x0)*(i+.5)/n, y0+(y1-y0)*(j+.5)/n) for i in range(n) for j in range(n)]; P.sort(key=lambda p: abs(p[0]-c.x)/(x1-x0)+abs(p[1]-c.y)/(y1-y0)); o = []
    for p in P: v = affinity.rotate(Point(p), an, origin=c); o.append((v.x, v.y, readable(an)))
    return o
# ---------------------------------------------------------------- symbols on a plan, in view metres
def strip(a, b, w, off=0.):
    a, b = np.array(a, float), np.array(b, float); d = (b-a)/np.linalg.norm(b-a); n = np.array((-d[1], d[0])); return Polygon([a+n*(off-w/2), b+n*(off-w/2), b+n*(off+w/2), a+n*(off+w/2)])
def damper(ax, p, d, w, c=FIRE, kind='FSD', z=8.5):
    """across a duct at p running along d, w wide. FSD: fire and smoke damper; BID: airtight isolation damper; TD: tie damper"""
    m = ax.mm; d = np.array(d, float)/np.linalg.norm(d); n = np.array((-d[1], d[0])); w = max(w, 1.6*m); t = .8*m; q = [p+n*w/2-d*t/2, p+n*w/2+d*t/2, p-n*w/2+d*t/2, p-n*w/2-d*t/2]; ax.add_patch(plt.Polygon(q, fc='w' if kind == 'FSD' else '#ffe08a' if kind == 'TD' else '#f6b0aa', ec=c, lw=.18/.3528, zorder=z)); ax.plot([q[0][0], q[2][0]], [q[0][1], q[2][1]], c=c, lw=.18/.3528, zorder=z+.1)
    if kind != 'FSD': ax.plot([q[1][0], q[3][0]], [q[1][1], q[3][1]], c=c, lw=.18/.3528, zorder=z+.1)
def diffuser(ax, p, an, a=.55, z=7):
    g = rect(*p, a, a, an); draw(ax, g, 'w', SUP, .13, z); e = list(g.exterior.coords); [ax.plot([e[i][0], e[i+2][0]], [e[i][1], e[i+2][1]], c=SUP, lw=.09/.3528, zorder=z+.1) for i in (0, 1)]; return g
# ---------------------------------------------------------------- diagram symbols, in sheet mm (s.p axes)
class Dia:
    """flow and control diagrams on a sheet. Coordinates in mm from the lower left of the sheet"""
    def __init__(s, sh):
        s.s = sh; s.a = sh.p; s.boxes = []; t = sh.t; sh.t = lambda *a, **k: t(*a, **{'zorder': 9, **k})   # words stay in front of the boxes
    def line(s, pts, c=INK, lw=.35, ls='-', z=3, arrow=None):
        s.a.plot(*zip(*pts), c=c, lw=lw/.3528, ls=ls, zorder=z, solid_capstyle='butt', solid_joinstyle='miter')
        if arrow is not None:
            for f in (arrow if isinstance(arrow, (list, tuple)) else [arrow]):
                L = LineString(pts); p = np.array(L.interpolate(f, normalized=True).coords[0]); q = np.array(L.interpolate(max(0, f-.001), normalized=True).coords[0]); d = p-q; d = d/np.linalg.norm(d); n = np.array((-d[1], d[0])); s.a.add_patch(plt.Polygon([p+d*1.4, p-d*1.0+n*.9, p-d*1.0-n*.9], fc=c, ec='none', zorder=z+.1))
    def text(s, x, y, m, size=6.5, c=INK, ha='center', va='center', w='normal', bg=False, rot=0, z=9): return s.a.text(x, y, m, fontsize=size, color=c, ha=ha, va=va, weight=w, rotation=rot, zorder=z, linespacing=1.15, **({'bbox': dict(fc='w', ec='none', pad=.6)} if bg else {}))
    def box(s, x, y, w, h, m='', c=INK, fc='w', lw=.35, size=6.5, ls='-', z=4, w_='normal'): s.a.add_patch(plt.Rectangle((x, y), w, h, fc=fc, ec=c, lw=lw/.3528, ls=ls, zorder=z)); m and s.text(x+w/2, y+h/2, m, size, w=w_)
    def fan(s, x, y, r=6, c=INK, right=True, z=5):
        s.a.add_patch(plt.Circle((x, y), r, fc='w', ec=c, lw=.35/.3528, zorder=z)); k = 1 if right else -1; s.a.plot([x-k*r*.5, x+k*r, x-k*r*.5], [y+r*.86, y, y-r*.86], c=c, lw=.35/.3528, zorder=z+.1)
    def pump(s, x, y, r=4.5, c=INK, right=True, z=5, up=None):
        """up: True or False for a pump in a pipe that runs along y"""
        if up is None: return s._pump(x, y, r, c, right, z)
        k = 1 if up else -1; s.a.add_patch(plt.Circle((x, y), r, fc='w', ec=c, lw=.35/.3528, zorder=z)); s.a.add_patch(plt.Polygon([(x, y+k*r), (x-r*.88, y-k*r*.45), (x+r*.88, y-k*r*.45)], fc=c, ec='none', zorder=z+.1))
    def _pump(s, x, y, r, c, right, z): s.a.add_patch(plt.Circle((x, y), r, fc='w', ec=c, lw=.35/.3528, zorder=z)); k = 1 if right else -1; s.a.add_patch(plt.Polygon([(x+k*r, y), (x-k*r*.45, y+r*.88), (x-k*r*.45, y-r*.88)], fc=c, ec='none', zorder=z+.1))
    def coil(s, x, y, w, h, m, c=CHW): s.box(x, y, w, h, '', c); s.a.plot([x, x+w], [y, y+h], c=c, lw=.35/.3528, zorder=5); s.text(x+w/2, y+h+1.5, m, 6, c)
    def filt(s, x, y, w, h, m): s.box(x, y, w, h); n = max(3, int(h/6)); q = [(x+(w if i % 2 else 0), y+h*i/n) for i in range(n+1)]; s.a.plot(*zip(*q), c=INK, lw=.25/.3528, zorder=5); s.text(x+w/2, y+h+1.5, m, 6)
    def damp(s, x, y, h, c=INK, vert=True):
        """damper blades in a duct running along x (vert) or along y"""
        n = 3
        for i in range(n):
            u = (i+.5)*h/n-h/2; s.a.plot(*(((x-1.6, x+1.6), (y+u-1.4, y+u+1.4)) if vert else ((x+u-1.4, x+u+1.4), (y-1.6, y+1.6))), c=c, lw=.5/.3528, zorder=6)
    def valve(s, x, y, c=INK, v=False, act='M', r=2.4, three=False):
        q = [(x-r, y-r*.7), (x-r, y+r*.7), (x+r, y-r*.7), (x+r, y+r*.7)] if not v else [(x-r*.7, y-r), (x+r*.7, y-r), (x-r*.7, y+r), (x+r*.7, y+r)]; s.a.add_patch(plt.Polygon(q, fc='w', ec=c, lw=.3/.3528, zorder=6))
        if act: X, Y = (x, y+r*2.2) if not v else (x+r*2.2, y); s.a.plot([x, X], [y, Y], c=c, lw=.25/.3528, zorder=5.9); s.a.add_patch(plt.Circle((X, Y), r*.75, fc='w', ec=c, lw=.3/.3528, zorder=6)); s.text(X, Y, act, 4.6, c)
    def hx(s, x, y, w, h, m='', c=INK): s.box(x, y, w, h, '', c); n = 4; q = [(x+w*i/n, y+(h*.25 if i % 2 else h*.75)) for i in range(n+1)]; s.a.plot(*zip(*q), c=c, lw=.3/.3528, zorder=5); m and s.text(x+w/2, y-3, m, 6)
    def bub(s, x, y, m, n, to=None, kind='AI', c=None, r=4.4):
        """instrument bubble: function letters over the point number. kind colours the ring; to = where it senses or acts"""
        c = c or {'AI': '#1f6fb5', 'AO': '#b3261e', 'DI': '#2e7d32', 'DO': '#c77700', 'network': '#7a3e9d', 'HW': '#111111'}[kind]
        if to is not None: s.a.plot([x, to[0]], [y, to[1]], c=c, lw=.2/.3528, ls=(0, (3, 2)) if kind != 'HW' else '-', zorder=4.5)
        s.a.add_patch(plt.Circle((x, y), r, fc='w', ec=c, lw=.35/.3528, zorder=7)); s.a.plot([x-r, x+r], [y, y], c=c, lw=.2/.3528, zorder=7.1); s.text(x, y+r*.42, m, 5.2, c, z=8); s.text(x, y-r*.45, n, 5.2, INK, z=8)
def wrap_text(s, x, y, items, width, size=6.8, step=None, low=16, col=None):
    """running text on the drawing area: '#' heading. Returns the y it ends at. width in mm; col = (x step, top y) to go on in a next column"""
    step = step or size*.52; y0 = y; n = int(width/(size*.3528*.565))
    for m in items:
        head = m.startswith('#'); q = textwrap.wrap(m.lstrip('#'), n if not head else int(n*.85)) or ['']
        if y-step*len(q)*(1.2 if head else 1) < low+(12 if head else 0):
            if col: x += col[0]; y = col[1]
            else: print('TEXT TOO LONG', s.no, m[:40])
        for l in q: s.t(x, y, l, size+(1.6 if head else 0), w='bold' if head else 'normal', va='top'); y -= step*(1.25 if head else 1)
        y -= step*(.25 if head else .35)
    return y
def blocks(s, x, y, cols, rows, size=6.2, gap=8, head=None, low=22, maxw=668, more=False):
    """a long table set in several columns of blocks -> rows that did not fit (only allowed with more=True)"""
    W = sum(c[1] for c in cols); row = size*.62; per = int((y-low-row*1.25)/row); i = 0
    head and s.t(x, y+3, head, size+3.5, w='bold')
    while i < len(rows) and x+W <= 18+maxw+1: s.table(x, y, cols, rows[i:i+per], size=size); i += per; x += W+gap
    if rows[i:] and not more: raise ValueError(f'{len(rows)-i} rows of a table do not fit on {s.no}')
    return rows[i:]
def pages(s_no, cols, rows, size=6.2, gap=8, top=556, low=22, maxw=668):
    W = sum(c[1] for c in cols); per = int((top-low-size*.62*1.25)/(size*.62)); nb = int((maxw-3+gap)//(W+gap)); return max(1, math.ceil(len(rows)/(per*nb))), per*nb
__all__ = [n for n in globals() if n[0] != '_' and n != 'MM']
