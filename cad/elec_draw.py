"""Drawing helpers of the electrical and telecom sheets: symbols, labels that find a free place, equipment packed along the walls of real rooms with working clearances."""
import math, numpy as np, shapely
from shapely.geometry import Polygon, Point, LineString, box
from shapely import affinity
from shapely.ops import unary_union
from shapely.strtree import STRtree
import sheet as K; from sheet import *
CA, CB_, CLS, CEQ, CTX, CDAT = '#1f5fa8', '#c2571a', '#1e8a4c', '#7a3e9d', '#8a6d1f', '#0e7c86'     # side A, side B, life safety, equipment, transformer, data
COL = {'A': CA, 'B': CB_, 'LS': CLS}
CW = .80                                                                                          # width of a letter / its height, mean
import functools
from matplotlib import font_manager as _fm
from matplotlib.ft2font import FT2Font, LoadFlags
_F = FT2Font(_fm.findfont('DejaVu Sans')); _F.set_size(100, 72)
@functools.lru_cache(None)
def _adv(ch): return _F.load_char(ord(ch), flags=LoadFlags.NO_HINTING).linearHoriAdvance/65536/100
def em(t): """width of a text / its font size"""; return max(sum(_adv(c) for c in l) for l in t.split('\n'))
class Placer:
    """keeps what is already drawn, as polygons in view metres, and finds room for new text"""
    def __init__(s, ax):
        s.ax = ax; s.mm = ax.mm; s.G = []; s.B = np.zeros((0, 4)); s.new = []; s.T = []
        for t in ax.texts: t.set_fontsize(max(7., t.get_fontsize()))                              # no text under 1.8 mm, also not from the background
        for t in ax.texts:                                                                        # words the background has written, such as STAIR
            if len(t.get_text()) > 1 and t.get_ha() == 'right' and t.get_transform() == ax.transData: x, y = t.get_position(); w, h = em(t.get_text())*t.get_fontsize()*.3528*s.mm, t.get_fontsize()*.3528*s.mm; s.add(box(x-w-.2*s.mm, y-h/2, x, y+h/2))
    def add(s, g):
        if g is None or g.is_empty: return
        s.G.append(g); s.new.append(g.bounds)
    def _near(s, b):
        if s.new: s.B = np.vstack([s.B, np.array(s.new).reshape(-1, 4)]); s.new = []
        k = np.where((s.B[:, 0] < b[2]) & (s.B[:, 2] > b[0]) & (s.B[:, 1] < b[3]) & (s.B[:, 3] > b[1]))[0]; return [s.G[i] for i in k]
    def free(s, g): return not any(g.intersects(o) for o in s._near(g.bounds))
    def size(s, lines, mm): f = mm*1.38*1.; return (max(em(l) for l in lines)*f+.5)*s.mm, (((len(lines)-1)*1.12*1.2+1.05)*f+.1)*s.mm
    def rect(s, x, y, w, h, an): return affinity.rotate(box(x-w/2, y-h/2, x+w/2, y+h/2), an, origin=(x, y))
    def draw(s, x, y, lines, mm, an=0, c=INK, w='normal', **k): return s.ax.text(x, y, '\n'.join(lines), fontsize=mm/.3528*1.38*1., rotation=an, rotation_mode='anchor', ha='center', va='center', color=c, zorder=10, linespacing=1.12, weight=w, **k)
    def put(s, lines, poly, at=None, angles=(0,), sizes=(2.2, 2.0, 1.8), c=INK, step=None, reach=1e9, w='normal', most=900):
        """puts lines inside poly (view metres) near `at` without touching anything. lines may be a list of alternatives, longest first. Returns the place, or None"""
        alts = lines if isinstance(lines[0], (list, tuple)) else [lines]; at = at or poly.representative_point().coords[0]; b = poly.bounds
        for L in alts:
            for mm in sizes:
                W, H = s.size(L, mm)
                for an in angles:
                    ca, sa = abs(math.cos(math.radians(an))), abs(math.sin(math.radians(an))); ww, hh = W*ca+H*sa, W*sa+H*ca
                    if ww*.8 > b[2]-b[0]+.1 or hh*.8 > b[3]-b[1]+.1: continue
                    st = step or max(.8*s.mm, math.sqrt(max(1e-9, (b[2]-b[0])*(b[3]-b[1])/most))); X, Y = np.meshgrid(np.arange(b[0]+st/2, b[2], st), np.arange(b[1]+st/2, b[3], st)); X = np.r_[at[0], X.ravel()]; Y = np.r_[at[1], Y.ravel()]; D_ = np.hypot(X-at[0], Y-at[1]); k = np.argsort(D_, kind='stable'); k = k[D_[k] < reach]; X, Y = X[k], Y[k]
                    c_, s_ = math.cos(math.radians(an)), math.sin(math.radians(an)); O = np.array([(-W/2, -H/2), (W/2, -H/2), (W/2, H/2), (-W/2, H/2), (-W/2, -H/2)]); O = np.c_[O[:, 0]*c_-O[:, 1]*s_, O[:, 0]*s_+O[:, 1]*c_]; V = np.stack([X, Y], -1)[:, None, :]+O[None]; R_ = shapely.polygons(V); inn = poly.buffer(-.25*s.mm); shapely.prepare(inn); ok = shapely.contains(inn, R_); near = s._near((*(np.array(b[:2])-1), *(np.array(b[2:])+1)))
                    if near and ok.any(): i_ = np.where(ok)[0]; hit = STRtree(near).query(R_[i_], predicate='intersects')[0]; ok[i_[np.unique(hit)]] = False
                    if ok.any(): k = int(np.argmax(ok)); s.draw(X[k], Y[k], L, mm, an, c, w); s.add(R_[k]); s.T.append(R_[k]); return X[k], Y[k], an, mm, L
        return None
    def out(s, lines, tip, c=INK, mm=1.8, far=60, keep=None, start=2.5):
        """outside the thing, with a leader that crosses no other text; looks in rings round the tip"""
        W, H = s.size(lines, mm); keep is not None and shapely.prepare(keep); near = s._near((tip[0]-far*s.mm-W, tip[1]-far*s.mm-W, tip[0]+far*s.mm+W, tip[1]+far*s.mm+W)); tree = STRtree(near) if near else None; txt = STRtree(s.T) if s.T else None; A = np.arange(36)*2*math.pi/36
        for r in np.arange(start, far, 1.5):
            for an in (0, 90):
                w, h = (W, H) if an == 0 else (H, W); X = tip[0]+np.cos(A)*(r*s.mm+w/2); Y = tip[1]+np.sin(A)*(r*s.mm+h/2); R_ = shapely.box(X-w/2, Y-h/2, X+w/2, Y+h/2); ok = shapely.contains(keep, R_) if keep is not None else np.ones(36, bool)
                if tree is not None and ok.any(): i_ = np.where(ok)[0]; ok[i_[np.unique(tree.query(R_[i_], predicate='intersects')[0])]] = False
                for k in np.where(ok)[0]:
                    x, y = X[k], Y[k]; e = (min(max(tip[0], x-w/2), x+w/2), min(max(tip[1], y-h/2), y+h/2)); ln = LineString([tip, e])
                    if txt is not None and len(txt.query(ln, predicate='intersects')): continue
                    s.draw(x, y, lines, mm, an, c); s.add(R_[k]); s.T.append(R_[k]); line(s.ax, [tip, e], c, .13, 9); s.add(ln.buffer(.2*s.mm)); dots(s.ax, [tip], .01, c, c, least=.6, z=9); return x, y
        return None
def ang(v):
    """angle in the view of a ship direction, readable"""
    q = t2(v); a = math.degrees(math.atan2(q[1], q[0])); return (a+90) % 180-90
def rects(ax, P, w, h, an, fc, ec, lw=.13, z=6, least=1.2):
    """many rectangles at once (view metres, an = angle in the view); at least `least` mm on paper"""
    m = ax.mm; w, h = max(w, least*m), max(h, .45*least*m); a = math.radians(an); u, v = np.array((math.cos(a), math.sin(a)))*w/2, np.array((-math.sin(a), math.cos(a)))*h/2; V = [[np.add(p, q) for q in (-u-v, u-v, u+v, v-u)] for p in P]; V and ax.add_collection(PolyCollection(V, facecolors=fc, edgecolors=ec, linewidths=lw/.3528, zorder=z)); return [Polygon(q) for q in V]
def dots(ax, P, d, fc, ec, lw=.13, z=6, least=1.2, n=16):
    m = ax.mm; r = max(d, least*m)/2; t = np.linspace(0, 2*math.pi, n, endpoint=False); V = [np.c_[p[0]+r*np.cos(t), p[1]+r*np.sin(t)] for p in P]; V and ax.add_collection(PolyCollection(V, facecolors=fc, edgecolors=ec, linewidths=lw/.3528, zorder=z)); return [Polygon(q) for q in V]
def wall_sym(ax, P, kind, c, size=1.3, z=7):
    """symbols on walls. P = [(ship point, ship normal into the room)]. kind: 'socket' half disc, 'data' triangle, 'reader' square, 'button' ring"""
    m = ax.mm*size; out = []; V = []; F = c if kind != 'reader' else 'w'
    for p, n in P:
        p, n = np.array(t2(p)), np.array(t2(n)); t = np.array((-n[1], n[0]))
        if kind == 'socket': q = [p+t*m*.5*math.cos(a)+n*m*.75*math.sin(a) for a in np.linspace(0, math.pi, 9)]
        elif kind == 'data': q = [p-t*m*.55+n*m*.05, p+t*m*.55+n*m*.05, p+n*m*.95]
        else: q = [p-t*m*.45, p+t*m*.45, p+t*m*.45+n*m*.9, p-t*m*.45+n*m*.9]
        V.append(q); out.append(Polygon(q))
    V and ax.add_collection(PolyCollection(V, facecolors=F, edgecolors=c, linewidths=.13/.3528, zorder=z)); return out
def tile(ax, p, txt, c=INK, fc='w', size=2.6, shape='sq', z=8, mm=1.8):
    """a letter in a square or a circle, centred at a view point"""
    m = ax.mm; w = max(size, len(txt)*mm*CW+.8)*m/2; h = size*m/2
    if shape == 'sq': ax.add_patch(plt.Rectangle((p[0]-w, p[1]-h), 2*w, 2*h, fc=fc, ec=c, lw=.25/.3528, zorder=z)); g = box(p[0]-w, p[1]-h, p[0]+w, p[1]+h)
    else: ax.add_patch(plt.Circle(p, max(w, h), fc=fc, ec=c, lw=.25/.3528, zorder=z)); g = Point(p).buffer(max(w, h))
    ax.text(p[0], p[1], txt, fontsize=mm/.3528*1.38, ha='center', va='center', color=c, zorder=z+.5); return g
def legend(s, items, y, x=695):
    """legend with the real symbols: (kind, colour, text) -> y below"""
    a = s.p
    for k, c, m in items:
        yy = y-1.9
        if k == 'panel': a.add_patch(plt.Rectangle((x+3, yy-1.2), 2.4, 2.4, fc='w', ec=c, lw=.7))
        elif k == 'panel*': a.add_patch(plt.Rectangle((x+3, yy-1.2), 2.4, 2.4, fc=c, ec=c, lw=.7))
        elif k == 'bar': a.add_patch(plt.Rectangle((x+1.2, yy-.5), 6, 1.0, fc='w', ec=c, lw=.7))
        elif k == 'bar*': a.add_patch(plt.Rectangle((x+1.2, yy-.5), 6, 1.0, fc=c, ec=c, lw=.7))
        elif k == 'dot': a.add_patch(plt.Circle((x+4.2, yy), 1.1, fc='w', ec=c, lw=.7))
        elif k == 'dot*': a.add_patch(plt.Circle((x+4.2, yy), 1.1, fc=c, ec=c, lw=.7))
        elif k == 'big': a.add_patch(plt.Circle((x+4.2, yy), 1.7, fc='w', ec=c, lw=.9))
        elif k == 'socket': t = np.linspace(0, math.pi, 12); a.add_patch(plt.Polygon(np.c_[x+4.2+1.1*np.cos(t), yy-.8+1.6*np.sin(t)], fc=c, ec=c)); a.plot([x+2, x+6.4], [yy-.8]*2, c=INK, lw=.6)
        elif k == 'data': a.add_patch(plt.Polygon([(x+3, yy-.8), (x+5.4, yy-.8), (x+4.2, yy+1.3)], fc=c, ec=c)); a.plot([x+2, x+6.4], [yy-.8]*2, c=INK, lw=.6)
        elif k.startswith('['): a.add_patch(plt.Rectangle((x+4.2-1.7, yy-1.4), 3.4, 2.8, fc='w', ec=c, lw=.7)); s.t(x+4.2, yy, k[1:], 7, c=c, ha='center', va='center')
        elif k.startswith('('): a.add_patch(plt.Circle((x+4.2, yy), 1.8, fc='w', ec=c, lw=.7)); s.t(x+4.2, yy, k[1:], 7, c=c, ha='center', va='center')
        elif k.startswith('line'): a.plot([x, x+8.6], [yy, yy], c=c, lw=(float(k[4:]) if k[4:] else .35)/.3528)
        elif k == 'dash': a.plot([x, x+8.6], [yy, yy], c=c, lw=.35/.3528, ls=(0, (5, 2, 1, 2)))
        elif k == 'line': a.plot([x, x+8.6], [yy, yy], c=c, lw=.18/.3528)
        elif k == 'bus2': a.add_patch(plt.Rectangle((x, yy-.7), 8.6, 1.4, fc=c, ec=INK, lw=.7))
        elif k == 'bus': a.add_patch(plt.Rectangle((x, yy-.7), 8.6, 1.4, fc='w', ec=c, lw=.9))
        elif k == 'band': a.add_patch(plt.Rectangle((x, yy-1.2), 8.6, 2.4, fc=c, ec='none', alpha=.55))
        elif k == 'sign': a.add_patch(plt.Rectangle((x+.4, yy-1.6), 7.6, 3.2, fc=CLS, ec=CLS)); s.t(x+4.2, yy, 'EXIT', 7, c='w', ha='center', va='center')
        s.t(x+12, yy, m, min(7.6, 7.6*62/max(62, len(m))), va='center'); y -= 5.2
    return y
# ---------------------------------------------------------------- equipment along the walls
def door_zone(r, deep=1.2):
    if r.door is None: return Polygon()
    p, w = np.array(r.door[0]), r.door[1]; i = r.fp.exterior; q = np.array(i.interpolate(i.project(Point(p))).coords[0]); c = np.array(r.c.coords[0]); n = None
    for a, b in r.edges:
        if LineString([a, b]).distance(Point(q)) < .02: t = (b-a)/np.linalg.norm(b-a); n = np.array((-t[1], t[0])); n = n if r.fp.buffer(.01).contains(Point(q+n*.2)) else -n; break
    if n is None: return Point(q).buffer(1.)
    return Polygon([q-t*w/2-n*.1, q+t*w/2-n*.1, q+t*w/2+n*deep, q-t*w/2+n*deep])
def pack(r, items, gap=.0, poly=None, bodies=(), zones=(), wall=None, k0=0., door=None):
    """places items along the walls of a room, biggest first. item = dict(tag, w along the wall, d deep, h, clear = free depth in front, off = gap behind). -> (placed: item + body, zone, dir), (not placed)
    The working space in front (at least .762 wide) may overlap other working spaces and the door zone, never equipment."""
    P = poly or r.fp; dz = door_zone(r) if door is None else door; bodies = list(bodies); zones = list(zones); done = []; left = []; E = [(np.array(a), np.array(b)) for a, b in zip(P.exterior.coords, list(P.exterior.coords)[1:]) if math.dist(a, b) > .5]; In = P.buffer(.005)
    for it in items:
        best = None; w, d, cl, off = it['w'], it['d'], it['clear'], it.get('off', .02); zw = max(w, .762)
        for a, b in (E if wall is None else E[wall:wall+1]):
            L = math.dist(a, b); t = (b-a)/L; n = np.array((-t[1], t[0])); n = n if P.contains(Point((a+b)/2+n*.05)) else -n
            for flip in ((0, 1) if it.get('turn') else (0,)):
                ww, dd = (w, d) if not flip else (d, w); zw = max(ww, .762)
                for k in np.arange(k0, L-ww+1e-6, .1):
                    o = a+t*(k+.01); body = Polygon([o+n*off, o+t*ww+n*off, o+t*ww+n*(off+dd), o+n*(off+dd)])
                    if not In.contains(body) or body.intersects(dz) or any(body.intersects(q) for q in bodies) or any(body.buffer(-.001).intersects(q) for q in zones): continue
                    okz = None
                    for sh in ((ww-zw)/2, 0, ww-zw):
                        z0 = o+t*sh; zone = Polygon([z0+n*(off+dd), z0+t*zw+n*(off+dd), z0+t*zw+n*(off+dd+cl), z0+n*(off+dd+cl)])
                        if In.contains(zone.buffer(-.01)) and not any(zone.buffer(-.001).intersects(q) for q in bodies): okz = zone; break
                    if okz is None: continue
                    near = min((q.distance(body) for q in bodies), default=0); score = (near, k)
                    if best is None or score < best[0]: best = (score, body, okz, t, n)
        if best: bodies.append(best[1].buffer(.0)); zones.append(best[2]); done.append({**it, 'body': best[1], 'zone': best[2], 't': best[3], 'n': best[4]})
        else: left.append(it)
    return done, left
# ---------------------------------------------------------------- the sheets of a deck, for the electrical and telecom sets
import halls as HL
QUARTERS = [('forward: aft part, port', box(-200, 142, -1.45, 262.95)), ('forward: aft part, starboard', box(-1.45, 142, 200, 262.95)), ('forward: fore part, port', box(-200, 262.95, -1.45, 600)), ('forward: fore part, starboard', box(-1.45, 262.95, 200, 600))]
def deck_sheets(prefix, base=100, lobbies=False):
    """as sheet.deck_sheets, but the forward parts of decks 23 and 24 (160 rooms and more) on four sheets at 1:250 each, or no tag could be read"""
    out = []
    for no, z, nm, c in K.deck_sheets(prefix, base, lobbies):
        if z in K.LOBBIES: x0, y0, x1, y1 = DK[z].hall.bounds; out.append((no, z, 'corridor lobby of stairs P', box(x0-14, y0-10, x1+14, y1+10)))      # only the lobby: light, exit sign, socket and fire alarm panel
        elif z in (0, -4) and c.bounds[3] > 300: out += [(no[:5]+'ABCD'[i], z, n, q) for i, (n, q) in enumerate(QUARTERS)]
        else:
            aft = box(-300, -700, 300, 0); hall = getattr(DK[z], 'hall', None)
            if nm == 'forward' and z and hall is not None and hall.intersection(aft).area > 3: out += [(no+'A', z, nm, c), (no+'B', z, 'way to the engine plant', aft)]      # a short corridor at the other end of the ship has its own sheet
            else: out.append((no[:5]+'E' if z == 0 else no, z, nm, c))
    return out
VEH_BAYS = {'rover': [(52, 184.6+8.6*i) for i in range(4)], 'buggy': [(25.8, 181.6+3.7*i) for i in range(5)], 'crawler': [(52, 247), (52, 255.6)], 'loader': [(12.4, 209.5+4.2*i) for i in range(3)]}      # as parked in source/build_vehicle_hold.py
def hold_view(no, title):
    """deck 29: the lift lobby and, round it, the vehicle hold and the freight lift -> (sheet, axes, scale, halls)"""
    V = HL.VEH; z = int(V['z0']); d = DK[z]; H = [box(V['x0'], V['y0'], V['x1'], V['y1']), box(-V['x1'], V['y0'], -V['x0'], V['y1'])]; road = box(-V['x0'], V['cross'][0], V['x0'], V['cross'][1]); x0, x1, y0, y1 = V['lift']; shaft = box(x0, y0, x1, y1); lob = box(x0, V['y1'], x1, y0)
    con = unary_union([d.plate, *H, road, shaft, lob]).intersection(box(-300, 100, 300, 700)); b = T2(con).bounds; sc = pick(b[2]-b[0]+8, b[3]-b[1]+8); s = K.Sheet(no, title, sc, f'Deck {d.no}, vehicle hold and lift lobby, floor level {z:+.2f} m', where=(z, con)); ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc, z=z); K.grid(ax, s, VX, VY, VW, VH, ox, oy, sc)
    for g in H+[road, lob]: draw(ax, T2(g), 'none', '#8d979f', .35, 1.4)
    draw(ax, T2(shaft), '#eceff1', '#8d979f', .3, 1.4); K.background(ax, d, box(-200, 100, 200, 600), 400, False); s.con = con; s.bar(36, 22, sc); s.bow(200, 24); return s, ax, sc, H
def hall_view(s, rects, x, y, w, h, sc, z):
    """a plan of a big hall made of rectangles in ship metres, in its own frame on the sheet -> (axes, placer)"""
    g = unary_union([box(*r) for r in rects]); b = T2(g).bounds; mm = sc/1000; ox, oy = (b[0]+b[2])/2-w*mm/2, (b[1]+b[3])/2-h*mm/2; ax = s.view(x, y, w, h, ox, oy, sc, z=z); K.grid(ax, s, x, y, w, h, ox, oy, sc); P = Placer(ax)
    for r in rects: draw(ax, T2(box(*r)), 'none', '#59656f', .5, 1.4)
    columns(ax, P, z, g); return ax, P
def hall_cols(g=None): import basis as B; return [(k*x, y) for q in B.HALL_COLS.values() for k in (1, -1) for x in q['x'] for y in q['y'] if g is None or g.contains(Point(k*x, y))]      # the columns of the big halls of deck 29, sheet S-130
def columns(ax, P, z, g=None):
    """columns in plan, as black squares nothing else may cover"""
    import basis as B; D = B.HALL_COL/2
    for x, y in hall_cols(g) if z == int(HL.VEH['z0']) else []: q = T2(box(x-D, y-D, x+D, y+D)); draw(ax, q, '#39454f', '#39454f', .13, 3); P.add(q)
COL_LIGHT = dict(lm=3000, w=25, h=4.0)                                                             # emergency floodlight on a column, two on each, on the sides towards the hall
def column_lights(ax, P, g=None):
    """emergency lights on both sides of every column -> their number"""
    import basis as B; D = B.HALL_COL/2; mm = ax.mm; C = hall_cols(g)
    for x, y in C:
        for k in (1, -1): q = T2(Point(x+k*(D+.35), y).buffer(.1)).centroid; e = box(q.x-.55*mm, q.y-.55*mm, q.x+.55*mm, q.y+.55*mm); draw(ax, e, CLS, CLS, .1, 5); P.add(e)
    return 2*len(C)
def column_lux(r):
    """(share of a hall at 1 lx or more, average) with only the lights on the columns, counted downwards from 4 m"""
    I = COL_LIGHT['lm']*.7/math.pi; h = COL_LIGHT['h']; X, Y = np.meshgrid(np.arange(r[0]+.5, r[2]), np.arange(r[1]+.5, r[3])); E = sum(2*I*h*h/((X-a)**2+(Y-b)**2+h*h)**2 for a, b in hall_cols(box(*r))); return float((E >= 1).mean()), float(E.mean())
def marks(ax, P, z, c):
    """the pond of the garden over deck 24 and the freight lift shaft"""
    x0, x1, y0, y1 = HL.VEH['lift']; g = box(x0, y0, x1, y1); mm = ax.mm
    V = HL.VEH; columns(ax, P, z, box(-V['x1'], V['y0'], V['x1'], V['y1']))
    if z in (0, -4) and c.contains(g.centroid): draw(ax, T2(g), '#eceff1', '#8d979f', .25, 2.2); P.put([['Freight lift'], ['Lift']], T2(g), sizes=(2.0, 1.8), c='#59656f')
    V = HL.FAB
    for q in (1, -1):
        g = box(min(q*V['px0'], q*V['px1']), V['py'][0], max(q*V['px0'], q*V['px1']), V['py'][1])
        if z == 0 and c.contains(g.centroid): draw(ax, T2(g), '#eceff1', '#8d979f', .25, 2.2); P.put([['Entry pit of the', 'fabrication hall'], ['Entry pit']], T2(g), sizes=(2.0, 1.8), c='#59656f')
    a = HL.GARDEN['pond']; g = box(*a)
    if z == -4 and g.intersects(c): draw(ax, T2(g.intersection(c)), 'none', '#2b7bba', .35, 5.6, ls=(0, (6, 3))); P.add(T2(g.exterior.intersection(c)).buffer(.2*mm))
