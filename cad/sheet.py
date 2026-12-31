"""The drawing kit: everything a discipline needs to make A1 sheets. All linework is true vector; never call imshow or rasterized=True.
    import sheet as K; from sheet import *
    K.load(<plan dir>)
    def my_sheet(pdf): s = Sheet('M-101', 'Air supply, deck 12', 200, 'sub-title', where=(44, clip)); ... s.save(pdf)
    if __name__ == '__main__': K.run('M', 'Mechanical', [(number, function, args)...])      -> cad/pdf/M.pdf and cad/pdf/M.json
Sheet space is mm from the lower left corner. Plans put the bow to the right: X = y (metres towards the bow), Y = -x (starboard is DOWN)."""
import sys, os, math, json, csv, textwrap, functools, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.collections import LineCollection, PolyCollection; from matplotlib.path import Path; from matplotlib.patches import PathPatch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../source')]
import geom as G; from geom import *
plt.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'hatch.linewidth': .3, 'path.simplify': False}); INK = '#1b2530'; SOFT = '#5d6a75'; MM = 1/25.4; ISSUE = 'C'
DISC = {'G': 'General', 'A': 'Architectural', 'S': 'Structural', 'M': 'Mechanical', 'P': 'Plumbing', 'F': 'Fire protection', 'E': 'Electrical', 'T': 'Telecom', 'C': 'Building automation'}
NAMES = {88: 'Bridge', 0: 'Main deck', -4: 'Lower main deck', -48: 'Pilot quarters', -52: 'Flight control', -60: 'Hangar'}
GLAZ, WALLC, FURN, HALLC, DUCTC = '#2f8fd0', '#27323d', '#e3e6e9', '#f3efe2', '#d9d2c4'
PLAN_DIR = os.path.join(HERE, '../bevy_demo/assets/ships'); OUT = os.path.join(HERE, 'pdf'); DK = {}; SHEETS = []
def load(src=PLAN_DIR):
    if not DK: G.load(src); DK.update(G.DECKS)
    return DK
T2 = lambda g: affinity.affine_transform(g, [0, 1, -1, 0, 0, 0])          # ship (x, y) -> sheet metres (X = y, Y = -x)
t2 = lambda p: (p[1], -p[0])
def path(g):
    v, c = [], []
    for p in polys(g):
        for r in [p.exterior, *p.interiors]: q = list(r.coords); v += q; c += [Path.MOVETO]+[Path.LINETO]*(len(q)-2)+[Path.CLOSEPOLY]
    return Path(v, c) if v else None
def draw(ax, g, fc='none', ec=INK, lw=.25, z=2, **k):
    """polygon(s) in view metres; lw is the line width in mm on paper"""
    p = path(g); p is not None and ax.add_patch(PathPatch(p, fc=fc, ec=ec, lw=lw/.3528, zorder=z, joinstyle='miter', **k))
def line(ax, pts, c=INK, lw=.25, z=5, ls='-', **k): ax.plot(*zip(*pts), c=c, lw=lw/.3528, zorder=z, ls=ls, solid_capstyle='butt', solid_joinstyle='miter', **k)
def label(ax, x, y, m, mm=2.0, c=INK, z=10, box_=True, **k):
    """text in a view; mm = letter height on paper. Nothing below 1.8 mm: it must be readable in print"""
    return ax.text(x, y, m, fontsize=mm/.3528*1.38, color=c, zorder=z, **{'ha': 'center', 'va': 'center', 'clip_on': False, **k}, **({'bbox': dict(fc='w', ec='none', alpha=.85, pad=.5)} if box_ else {}))

# ---- key plan: where on the ship this sheet is
@functools.lru_cache(None)
def _outline():
    f = os.path.join(HERE, 'keyplan.json')
    if os.path.exists(f): q = json.load(open(f)); return [[np.array(r) for r in q[k]] for k in ('top', 'side')]
    r = []
    for ax_ in (2, 0):
        T, _ = G.shell(); t = T[..., [1, 0]]*(1, -1) if ax_ == 2 else T[..., [1, 2]]; e, f_ = t[:, 1]-t[:, 0], t[:, 2]-t[:, 0]; a = np.abs(e[:, 0]*f_[:, 1]-e[:, 1]*f_[:, 0]); g = unary_union([Polygon(p).buffer(.4) for p in t[a > .3]]).buffer(1.5).buffer(-1.9).simplify(.6); r.append([np.array(p.exterior.coords).round(1) for p in polys(g) if p.area > 60])
    json.dump(dict(top=[p.tolist() for p in r[0]], side=[p.tolist() for p in r[1]]), open(f, 'w')); return r
class Sheet:
    W, H = 841, 594
    def __init__(s, no, title, scale, sub='', where=None, status='Concept'):
        """where: what the key plan marks. None, or (z, polygon in ship x,y or None), or a list of them; ('line', (x0, y0), (x1, y1)) marks a section cut"""
        s.no, s.title, s.scale, s.sub = no, title, scale, sub; s.where = where if isinstance(where, list) else [where] if where else []; s.views = []; s.f = plt.figure(figsize=(s.W*MM, s.H*MM)); s.p = s.f.add_axes([0, 0, 1, 1]); s.p.set(xlim=(0, s.W), ylim=(0, s.H)); s.p.axis('off'); s.p.patch.set_visible(False); s.p.set_zorder(5); r = lambda x, y, w, h, lw=.35, **k: s.p.add_patch(plt.Rectangle((x, y), w, h, fc='none', ec=INK, lw=lw/.3528, **k)); s.r = r
        r(12, 12, 817, 570, .7); r(689, 12, 140, 570, .5); r(689, 12, 140, 92, .5); [s.p.plot([689, 829], [y, y], c=INK, lw=.7) for y in (30, 48, 76)]; [s.p.plot([x, x], [12, 48], c=INK, lw=.7) for x in (736, 782)]
        s.t(695, 96, 'ISV PERIHELION', 15, w='bold', va='center'); s.t(695, 84, DISC.get(no[0], ''), 8, va='center'); s.t(824, 84, 'Length 1000 m', 8, va='center', ha='right'); s.t(695, 67, title, min(12, 12*46/max(46, len(title))), w='bold', va='center'); s.t(695, 55, sub, min(8, 8*70/max(70, len(sub))), va='center')
        for x, y, a, b in ((689, 30, 'DRAWING', no), (736, 30, 'SCALE AT A1', scale if isinstance(scale, str) else f'1:{scale}'), (782, 30, 'ISSUE', ISSUE), (689, 12, 'UNITS', 'metres'), (736, 12, 'BASED ON', 'game model'), (782, 12, 'STATUS', status)): s.t(x+3, y+13, a, 7, c='#6b7580'); s.t(x+3, y+4.5, b, 11 if y == 30 else 8, w='bold' if y == 30 else 'normal')
        for i in range(8): s.t(12+(i+.5)*84.6, 584, str(i+1), 7, ha='center', c=SOFT); s.t(12+(i+.5)*84.6, 9, str(i+1), 7, ha='center', va='center', c=SOFT)      # sheet zones, so a comment can say "C4"
        for i, q in enumerate('FEDCBA'): s.t(8, 12+(i+.5)*95, q, 7, ha='center', va='center', c=SOFT); s.t(833, 12+(i+.5)*95, q, 7, ha='center', va='center', c=SOFT)
        s.keyplan(); SHEETS.append(s)
    def keyplan(s):
        """small side view and top view of the ship with this sheet's place marked in red"""
        k = 1000/8200; cx = 759; Y1, Y2 = 180.5, 129.5; X = lambda y: cx+y*k; s.r(689, 104, 140, 92, .5); s.t(695, 192.5, 'KEY PLAN', 7, c='#6b7580', va='center'); s.t(824, 192.5, 'bow to the right', 7, c='#6b7580', va='center', ha='right'); top, side = _outline(); RED_ = '#d0301c'; vec = lambda q, o: s.p.add_patch(plt.Polygon(np.c_[cx+q[:, 0]*k, o+q[:, 1]*k], fc='#e6eaee', ec='#8a959f', lw=.45, zorder=1))
        [vec(q, Y1-6) for q in side]; [vec(q, Y2) for q in top]
        for w in s.where:
            if w[0] == 'line': (x0, y0), (x1, y1) = w[1:]; s.p.plot([X(y0), X(y1)], [Y2-x0*k, Y2-x1*k], c=RED_, lw=1.4, zorder=3); (abs(y1-y0) < 1) and s.p.plot([X(y0)]*2, [Y1-6-9, Y1-6+13], c=RED_, lw=1.4, zorder=3); continue
            z, g = w; g = g if g is not None and not g.is_empty else None; h = G.hull(z) if z in DK or g is None else g; m = (T2(g) if g is not None else T2(h)); b = m.bounds; s.p.add_patch(plt.Rectangle((X(b[0]), Y1-6+z*k), (b[2]-b[0])*k, max(.9, 4*k), fc=RED_, ec=RED_, lw=.3, zorder=3))
            for p in polys(m): q = np.array(p.exterior.coords); s.p.add_patch(plt.Polygon(np.c_[cx+q[:, 0]*k, Y2+q[:, 1]*k], fc=RED_, ec=RED_, lw=.6, alpha=.75, zorder=3))
    def t(s, x, y, m, size=7, c=INK, w='normal', **k): return s.p.text(x, y, m, fontsize=size, color=c, weight=w, **{'va': 'bottom', **k})
    def view(s, x, y, w, h, ox, oy, scale, z=None, kind=None):
        """axes placed at x, y (mm) whose lower left corner is (ox, oy) in metres, exactly to scale. Give z (deck height) for a plan: the website then follows it on the map"""
        a = s.f.add_axes([x/s.W, y/s.H, w/s.W, h/s.H]); a.set(xlim=(ox, ox+w*scale/1000), ylim=(oy, oy+h*scale/1000)); a.axis('off'); a.patch.set_visible(False); a.mm = scale/1000
        if z is not None or kind: s.views.append(dict(mm=[x, y, w, h], o=[round(ox, 3), round(oy, 3)], k=scale/1000, kind=kind or 'plan', **({'z': z} if z is not None else {})))
        return a
    def bar(s, x, y, scale):
        u = next(q for q in (.1, .2, .5, 1, 2, 5, 10, 20, 50, 100) if q*1000/scale >= 14); w = u*1000/scale
        for i in range(5): s.p.add_patch(plt.Rectangle((x+i*w, y), w, 1.8, fc=INK if i % 2 == 0 else 'w', ec=INK, lw=.6)); s.t(x+i*w, y+2.6, f'{i*u:g}', 7, ha='center')
        s.t(x+5*w, y+2.6, f'{5*u:g} m', 7, ha='center'); s.bar_ = (x+5*w, y)
    def bow(s, x, y):
        e, h = getattr(s, 'bar_', (0, -99)); x = e+14 if abs(h-y) < 6 and x-14 < e < x+45 else x          # keeps clear of the end of the scale bar
        s.p.annotate('', (x+20, y), (x, y), arrowprops=dict(arrowstyle='-|>', lw=1.4, color=INK)); s.t(x+22, y, 'BOW', 9, w='bold', va='center')
    LOW = 200                                                # notes stop here: the key plan is below
    def notes(s, items, y=566, size=8.6, width=44):
        """text down the right-hand column; '#' starts a heading. Shrinks to fit above the key plan. Returns the y it ends at"""
        while True:
            q = []; yy = y; n = int(width*8.6/size)
            for m in items:
                head = m.startswith('#')
                for l in textwrap.wrap(m.lstrip('#'), n if not head else int(n*.9)) or ['']: q.append((yy, l, head)); yy -= size*(.62 if head else .52)
                yy -= 2*size/8.6
            if yy >= s.LOW-2 or size < 5.2: break
            size *= .94
        if yy < s.LOW-6: print('NOTES TOO LONG', s.no, round(yy))
        [s.t(695, a, l, size+(2 if h else 0), w='bold' if h else 'normal', va='top') for a, l, h in q]; return yy
    def key(s, items, y):
        """legend: (fill, edge, hatch, text) or ('line', colour, linestyle, text[, width mm])"""
        for it in items:
            if it[0] == 'line': s.p.plot([695, 704], [y-1.8]*2, c=it[1], ls=it[2] or '-', lw=(it[4] if len(it) > 4 else .5)/.3528)
            else: s.p.add_patch(plt.Rectangle((695, y-4), 9, 4.5, fc=it[0], ec=it[1], lw=.7, hatch=it[2]))
            s.t(708, y-1.8, it[3], min(8, 8*56/max(56, len(it[3]))), va='center'); y -= 7
        return y
    def table(s, x, y, cols, rows, size=6.5, row=None, head=None):
        """schedule. cols = [(heading, width mm, 'l'|'c'|'r')]; y = top edge. Returns the y of its lower edge; raises if text is wider than its column"""
        row = row or size*.62; W_ = sum(c[1] for c in cols); y0 = y
        if head: s.t(x, y+1.5, head, size+3, w='bold')
        s.p.add_patch(plt.Rectangle((x, y-row*1.25), W_, row*1.25, fc='#e6eaee', ec='none', zorder=0))
        use = s.no[:2] == 'S-' and cols[-1][0] == 'Use'; full = lambda r: use and str(r[-1]).endswith('%') and float(r[-1][:-1]) >= 80; RD = '#c0392b'
        def put(vals, y, h, w='normal', col=None):
            q = x
            for v, (n, cw, al) in zip(vals, cols):
                v = '' if v is None else str(v); f = size; est = len(v)*size*.3528*(.64 if w == 'bold' else .59)
                if est > cw-1.6: f = size*max(.72, (cw-1.6)/est)
                if est*f/size > (cw-1.6)*1.12: print('TABLE TEXT TOO WIDE', s.no, n, repr(v))
                s.t(q+(1 if al == 'l' else cw/2 if al == 'c' else cw-1), y-h/2, v, f, w=w, va='center', ha={'l': 'left', 'c': 'center', 'r': 'right'}[al], **({'c': col} if col else {})); q += cw
        put([c[0] for c in cols], y, row*1.25, 'bold'); y -= row*1.25; s.p.plot([x, x+W_], [y, y], c=INK, lw=.8)
        for r in rows: put(r, y, row, col=RD if full(r) else None); y -= row; s.p.plot([x, x+W_], [y, y], c='#b8c2ca', lw=.35)
        s.p.add_patch(plt.Rectangle((x, y), W_, y0-y, fc='none', ec=INK, lw=.9)); q = x
        for c in cols[:-1]: q += c[1]; s.p.plot([q, q], [y0, y], c='#8a959f', lw=.35)
        if y < 14: print('TABLE OFF THE SHEET', s.no, round(y))
        if any(map(full, rows)): s.t(x, y-1, 'Red, 80 % or more: only in an accident, or by a limit of sag or swing. No further load on these parts.', 6, RD, va='top')
        return y
    def save(s, pdf): pdf.savefig(s.f); plt.close(s.f); s.f = s.p = s.r = None
def dim(ax, a, b, off, size=7, txt=None):
    """dimension line from a to b in view metres, off mm to the left of the direction a to b"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); d = (b-a)/L; n = np.array((-d[1], d[0])); m = ax.mm; p, q = a+n*off*m, b+n*off*m; ln = lambda u, v, w=.35: ax.plot([u[0], v[0]], [u[1], v[1]], c=INK, lw=w/.3528*.5, zorder=8, clip_on=False)
    ln(p, q); sg = np.sign(off); [ln(e+n*sg*1.2*m, f+n*sg*1.4*m, .2) for e, f in ((a, p), (b, q))]; k = (d+n)*1.1*m; [ln(e-k, e+k, .7) for e in (p, q)]; an = math.degrees(math.atan2(d[1], d[0])); an = an-180 if an > 90.1 else an+180 if an <= -89.9 else an
    u = np.array((-math.sin(math.radians(an)), math.cos(math.radians(an)))); c = (p+q)/2+u*1.6*m; ax.text(*c, txt or f'{L:.2f}', fontsize=size, rotation=an, ha='center', va='center', rotation_mode='anchor', color=INK, zorder=9, clip_on=False)
def leader(ax, tip, at, m, mm=2.0, c=INK, ha=None):
    """arrow from a note to the thing it is about, in view metres"""
    ax.annotate(m, tip, at, fontsize=mm/.3528*1.38, color=c, ha=ha or ('left' if at[0] >= tip[0] else 'right'), va='center', zorder=11, annotation_clip=False, arrowprops=dict(arrowstyle='-|>', lw=.6, color=c, shrinkA=1, shrinkB=0, mutation_scale=6), bbox=dict(fc='w', ec='none', alpha=.9, pad=.6))
def grid(ax, s, x, y, w, h, ox, oy, scale):
    """10 m or 20 m setting-out grid, numbered from the middle of the ship"""
    st = 10 if scale <= 250 else 20 if scale <= 500 else 50
    for u in range(math.ceil(ox/st)*st, int(math.floor(ox+w*scale/1000))+1, st): ax.plot([u, u], [oy, oy+h*scale/1000], c='#b8c2ca', lw=.35, ls=(0, (12, 4, 2, 4)), zorder=.5); s.t(x+(u-ox)*1000/scale, y+h+1, f'{u:+d}', 7, ha='center', c=SOFT)
    for u in range(math.ceil(oy/st)*st, int(math.floor(oy+h*scale/1000))+1, st): ax.plot([ox, ox+w*scale/1000], [u, u], c='#b8c2ca', lw=.35, ls=(0, (12, 4, 2, 4)), zorder=.5); s.t(x-1, y+(u-oy)*1000/scale, f'{abs(u)}{"S" if u < 0 else "P" if u > 0 else ""}', 7, ha='right', va='center', c=SOFT)
VX, VY, VW, VH = 30, 46, 645, 520                             # the drawing area of a plan sheet, mm
SCALES = (20, 25, 50, 75, 100, 125, 150, 200, 250, 300, 400, 500, 750, 1000, 1250, 1500, 2000)
def pick(w, h, lo=50): return next(k for k in SCALES if k >= lo and w*1000/k <= VW-26 and h*1000/k <= VH-26)
def deck_parts(z):
    """[(name, clip polygon)]: how one deck is divided over sheets"""
    if z == 0: return [('forward', box(-200, 142, 200, 600)), ('spine and aft lifts', box(-24, -310, 24, 160))]
    if 62 < z < 84: return [('command tower', box(-200, 0, 200, 600)), ('reactor housing', box(-200, -600, 200, 0))]
    if 34 < z < 62: return [('command tower', box(-200, 0, 200, 600))]
    if z in (4, -4, -8, -24, -48): return [('forward', box(-200, 142, 200, 600))]
    if z in (32, -28): return [('engine halls', box(-200, -600, 200, 0))]
    return [('', box(-200, -600, 200, 600))]
LOBBIES = (24, 8, -36)          # decks 17, 21 and 32: nothing but the lobby of stairs P at a lock of the oxygen rooms, 13.5 m2. On A-297; plan sheets of their own only in set E (light, exit signs, socket, fire alarm panel), deck_sheets(lobbies=True)
def deck_sheets(prefix, base=100, lobbies=False):
    """one entry per plan sheet: [(number, deck height, part name, clip)], e.g. A-112, A-106A, A-106B. lobbies: also the decks that are only a lobby, for a set that has devices there (light, exit sign, socket, fire alarm panel)"""
    assert all(z in DK and not DK[z].rooms and DK[z].hall.area < 20 for z in LOBBIES), 'a lobby deck has more now: draw it'
    return [(f'{prefix}-{base+DK[z].no}'+('' if len(P) == 1 else 'AB'[i]), z, nm, c) for z in sorted(DK, reverse=True) if lobbies or z not in LOBBIES for P in [deck_parts(z)] for i, (nm, c) in enumerate(P)]
def deck_view(no, title, z, nm, c, scale=None, back=True, tags=True):
    """a plan sheet of one deck, ready to draw services on -> (sheet, axes, scale). back = grey background instead of the full architectural plan. Draw in sheet metres: t2((x, y))"""
    d = DK[z]; con = unary_union([d.plate, *[r.fp for r in d.rooms]]).intersection(c); b = T2(con).bounds; w, h = b[2]-b[0]+8, b[3]-b[1]+8; sc = scale or pick(w, h)
    s = Sheet(no, title, sc, f'Deck {d.no}'+(f', {NAMES[z]}' if z in NAMES else '')+f', floor level {z:+.2f} m'+(f', {nm}' if nm else ''), where=(z, con.buffer(1.5).buffer(-1.5).simplify(.5))); ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc, z=z); grid(ax, s, VX, VY, VW, VH, ox, oy, sc); (background if back else plan)(ax, d, c, sc, tags); s.con = con; s.bar(36, 22, sc); s.bow(200, 24); return s, ax, sc
def room_tag(ax, r, scale, detail=True, c=INK, dy=0.):
    m = ax.mm; q = t2(r.c.coords[0]); v = t2(r.along); an = math.degrees(math.atan2(v[1], v[0])); an = (an+90) % 180-90; e = r.fp.minimum_rotated_rectangle.exterior.coords; L = sorted((math.dist(e[0], e[1]), math.dist(e[1], e[2])))
    if r.shaped: k = max(range(2), key=lambda i: math.dist(e[i], e[i+1])); v = t2(np.subtract(e[k+1], e[k])); an = (math.degrees(math.atan2(v[1], v[0]))+90) % 180-90
    n = max(len(r.type), 8); fs = min(6.5, max(2.6, L[1]/m/(n*.23)/1.05), max(2.6, L[0]/m/(1.45 if detail else 1.0))) if r.area not in ('Hangar', 'Bridge') else 6.5
    ax.text(*q, f'{r.id}\n{r.type}\n{r.fp.area:.0f} m²' if detail else f'{r.id}\n{r.type}', fontsize=fs, rotation=an, rotation_mode='anchor', ha='center', va='center', color=c, zorder=10, linespacing=1.12, bbox=dict(fc='w', ec='none', alpha=.8, pad=.4))
def stairs(ax, d, clip, scale, c=INK):
    for n, k, b in d.shaft:
        if not clip.contains(b.centroid): continue
        x0, y0, x1, y1 = b.bounds; draw(ax, T2(b), 'w', c, .2, 3)
        if k == 'stair':
            for i in range(1, 12): u = y0+(y1-1.2-y0)*i/11; ax.plot(*zip(t2((x0, u)), t2((x1, u))), c=c, lw=.35, zorder=3.2)
            ax.plot(*zip(t2(((x0+x1)/2, y0)), t2(((x0+x1)/2, y1-1.2))), c=c, lw=.7, zorder=3.3)
        else: [ax.plot(*zip(t2(a), t2(q)), c=c, lw=.35, zorder=3.2) for a, q in (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)))]
        if k == 'stair' and scale <= 300 and any(r.fp.intersects(LineString([((x0+x1)/2, y0-.5), ((x0+x1)/2, y0-.5-.0056*scale)])) for r in d.rooms): ax.text(*t2(((x0+x1)/2, (y0+y1)/2)), 'STAIR', fontsize=5, ha='center', va='center', color=c, zorder=9, bbox=dict(fc='w', ec='none', pad=.3)); continue          # a room beside the stair: the word goes on the stair
        scale <= 300 and ax.text(*t2(((x0+x1)/2, y0-.5)), 'STAIR' if k == 'stair' else k.upper().replace('LIFT', 'L'), fontsize=5, ha='right', va='center', color=c, zorder=9)
def background(ax, d, clip, scale, tags=True):
    """the deck in pale grey, for services to be drawn over"""
    cl = lambda g: T2(g.intersection(clip)); draw(ax, cl(G.hull(d.z)), 'none', '#aab2b9', .18, 1); draw(ax, cl(d.wall_cut), '#c3cad0', 'none', 0, 1.5); d.glaz and draw(ax, cl(unary_union(d.glaz).intersection(unary_union([d.plate, d.bay_walls]))), '#dcebf5', '#9fc4de', .1, 1.6)
    for r in d.rooms: r.area == 'Hangar' and r.h > 7 and clip.contains(r.fp.centroid) and draw(ax, T2(r.fp), 'none', '#aab2b9', .25, 1.5)
    for q in d.doors: q['poly'] is not None and q['kind'] != 'open' and clip.contains(Point(q['p'])) and draw(ax, T2(q['poly']), 'w', '#aab2b9', .1, 1.7)
    stairs(ax, d, clip, scale, '#9aa4ac')
    if tags:
        for r in d.rooms:
            if clip.contains(r.fp.centroid): room_tag(ax, r, scale, False, '#77838d')
def plan(ax, d, clip, scale, labels=True, furn=True):
    """the full architectural plan"""
    cl = lambda g: T2(g.intersection(clip)); h = cl(G.hull(d.z)); draw(ax, h, '#f4f0ea', '#8a8f94', .35, 1); free = h.difference(T2(d.plate)); draw(ax, free, 'none', '#c9bfae', .0, 1.1, hatch='////'); draw(ax, cl(d.duct), DUCTC, '#8a8175', .1, 1.4); draw(ax, cl(d.space), 'w', 'none', 0, 1.5); draw(ax, cl(d.hall), HALLC, 'none', 0, 1.6)
    draw(ax, cl(d.wall_cut), WALLC, 'none', 0, 4); draw(ax, cl(unary_union(d.glaz).intersection(unary_union([d.plate, d.bay_walls]))) if d.glaz else Polygon(), '#cfe8f7', GLAZ, .13, 4.1)
    for r in d.rooms:
        if not clip.contains(r.fp.centroid): continue
        if r.area == 'Hangar' and r.h > 7: draw(ax, T2(r.fp), '#fbfaf6', INK, .35, 2)
        if furn and scale <= 250:
            W_, F = G.items(r); [draw(ax, T2(p), FURN, '#8d979f', .09, 3) for p in F]; [draw(ax, T2(p), WALLC, 'none', 0, 3.5) for p in W_]
        if labels: room_tag(ax, r, scale, scale <= 300)
    for q in d.doors:
        if not clip.contains(Point(q['p'])) or q['kind'] == 'open': continue
        if q['poly'] is None: ax.text(*t2(q['p']), q['label'], fontsize=4.5, ha='center', va='bottom', color='#8a3b2a', zorder=10); continue
        draw(ax, T2(q['poly']), 'w', '#c0392b', .13, 4.2)                    # sliding leaf shown shut
        a, b = np.array(q['p'])-q['t']*q['w']/2+q['n']*.06, np.array(q['p'])+q['t']*q['w']/2+q['n']*.06; ax.plot(*zip(t2(a), t2(b)), c='#c0392b', lw=.9, zorder=4.3, solid_capstyle='butt')
    stairs(ax, d, clip, scale)

def write_csv(name, head, rows):
    """a schedule as a spreadsheet file: cad/schedules/<name>.csv"""
    os.makedirs(f'{HERE}/schedules', exist_ok=True)
    with open(f'{HERE}/schedules/{name}.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
def _job(a):
    i, jobs, d = a; SHEETS.clear(); f = f'{OUT}/_{d}{i}.pdf'
    with PdfPages(f) as pdf: [fn(*args, pdf) for no, fn, args in jobs]
    return f, [(s.no, s.title, s.sub, s.scale, s.views) for s in SHEETS]
def run(d, name, jobs, procs=3):
    """draws the sheets in parallel -> pdf/<d>.pdf + pdf/<d>.json. jobs = [(sheet number, function, args)]; function(*args, pdf) makes and saves that sheet. Arguments on the command line pick sheets"""
    import multiprocessing as mp, pymupdf; os.makedirs(OUT, exist_ok=True); load(); _outline(); only = set(sys.argv[1:]); jobs = [j for j in jobs if not only or j[0] in only]; n = min(len(jobs), procs*3)
    with mp.get_context('fork').Pool(procs) as pool: res = pool.map(_job, [(i, jobs[i::n], d) for i in range(n)], chunksize=1)
    pages = sorted((s, f, i) for f, sh in res for i, s in enumerate(sh)); nos = [p[0][0] for p in pages]; assert len(set(nos)) == len(nos), 'two sheets share a number'
    src = {f: pymupdf.open(f) for f, _ in res}; o = pymupdf.open(); toc = []
    for s, f, i in pages: o.insert_pdf(src[f], from_page=i, to_page=i); toc.append([1, f'{s[0]} {s[1]}', len(o)])
    bad = [s[0] for s, f, i in pages if any(b['type'] == 1 for b in src[f][i].get_text('dict')['blocks'])]
    if bad: print('PICTURES ON SHEETS (must be vector)', bad)
    fn = f'{OUT}/{d}{"_part" if only else ""}'; o.set_toc(toc); o.save(fn+'.pdf', garbage=3, deflate=True); [x.close() for x in src.values()]; [os.remove(f) for f in src]
    json.dump(dict(id=d, name=name, sheets=[dict(page=k+1, no=s[0], title=s[1], sub=s[2], scale=s[3] if isinstance(s[3], str) else f'1:{s[3]}', views=s[4]) for k, (s, f, i) in enumerate(pages)]), open(fn+'.json', 'w'), separators=(',', ':')); print(name, len(pages), 'sheets', f'{os.path.getsize(fn+".pdf")/1e6:.1f} MB')
