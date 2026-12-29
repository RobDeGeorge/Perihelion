"""A1 drawing set (PDF) and one DXF per deck.   usage: python drawings.py <plan dir> <out dir> [sheet numbers...]"""
import sys, math, os, json, numpy as np, matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt; from matplotlib.backends.backend_pdf import PdfPages; from matplotlib.collections import LineCollection, PolyCollection; from matplotlib.path import Path; from matplotlib.patches import PathPatch
import ezdxf, networkx as nx, geom as G; from geom import *
plt.rcParams.update({'font.family': 'DejaVu Sans', 'pdf.fonttype': 42, 'hatch.linewidth': .3}); INK = '#1b2530'; MM = 1/25.4
G.load(sys.argv[1]); OUT = sys.argv[2]; ONLY = set(sys.argv[3:]); DK = G.DECKS; NAMES = {88: 'Bridge', 0: 'Main deck', -4: 'Lower main deck', -48: 'Pilot quarters', -52: 'Flight control', -60: 'Hangar'}
T2 = lambda g: affinity.affine_transform(g, [0, 1, -1, 0, 0, 0])          # sheets show the bow to the right: X = y, Y = -x
t2 = lambda p: (p[1], -p[0]); SHEETS = []
def path(g):
    v, c = [], []
    for p in polys(g):
        for r in [p.exterior, *p.interiors]: q = list(r.coords); v += q; c += [Path.MOVETO]+[Path.LINETO]*(len(q)-2)+[Path.CLOSEPOLY]
    return Path(v, c) if v else None
def draw(ax, g, fc='none', ec=INK, lw=.25, z=2, **k): p = path(g); p is not None and ax.add_patch(PathPatch(p, fc=fc, ec=ec, lw=lw/.3528, zorder=z, joinstyle='miter', **k))
class Sheet:
    W, H = 841, 594
    def __init__(s, no, title, scale, sub=''):
        s.no, s.title, s.scale = no, title, scale; s.f = plt.figure(figsize=(s.W*MM, s.H*MM)); s.p = s.f.add_axes([0, 0, 1, 1]); s.p.set(xlim=(0, s.W), ylim=(0, s.H)); s.p.axis('off'); s.p.patch.set_visible(False); s.p.set_zorder(5); r = lambda x, y, w, h, lw=.35, **k: s.p.add_patch(plt.Rectangle((x, y), w, h, fc='none', ec=INK, lw=lw/.3528, **k)); s.r = r
        r(12, 12, 817, 570, .7); r(689, 12, 140, 570, .5); r(689, 12, 140, 92, .5); [s.p.plot([689, 829], [y, y], c=INK, lw=.7) for y in (30, 48, 76)]; [s.p.plot([x, x], [12, 48], c=INK, lw=.7) for x in (736, 782)]
        s.t(695, 96, 'ISV PERIHELION', 15, w='bold', va='center'); s.t(695, 84, 'Length 1000 m', 8, va='center'); s.t(695, 67, title, 12, w='bold', va='center'); s.t(695, 55, sub, 8, va='center')
        for x, y, a, b in ((689, 30, 'DRAWING', no), (736, 30, 'SCALE AT A1', scale if isinstance(scale, str) else f'1:{scale}'), (782, 30, 'ISSUE', 'B'), (689, 12, 'UNITS', 'metres'), (736, 12, 'BASED ON', 'game model'), (782, 12, 'STATUS', 'Concept')): s.t(x+3, y+13.5, a, 5, c='#6b7580'); s.t(x+3, y+4.5, b, 11 if y == 30 else 8, w='bold' if y == 30 else 'normal')
        SHEETS.append((no, title, s.scale))
    def t(s, x, y, m, size=7, c=INK, w='normal', **k): return s.p.text(x, y, m, fontsize=size, color=c, weight=w, **{'va': 'bottom', **k})
    def view(s, x, y, w, h, ox, oy, scale):
        """axes placed at x, y (mm) whose lower left corner is (ox, oy) in metres, exactly to scale"""
        a = s.f.add_axes([x/s.W, y/s.H, w/s.W, h/s.H]); a.set(xlim=(ox, ox+w*scale/1000), ylim=(oy, oy+h*scale/1000)); a.axis('off'); a.patch.set_visible(False); a.mm = scale/1000; return a
    def bar(s, x, y, scale):
        u = next(q for q in (1, 2, 5, 10, 20, 50, 100) if q*1000/scale >= 14); w = u*1000/scale
        for i in range(5): s.p.add_patch(plt.Rectangle((x+i*w, y), w, 1.8, fc=INK if i % 2 == 0 else 'w', ec=INK, lw=.6)); s.t(x+i*w, y+2.6, str(i*u), 6, ha='center')
        s.t(x+5*w, y+2.6, f'{5*u} m', 6, ha='center')
    def bow(s, x, y): s.p.annotate('', (x+20, y), (x, y), arrowprops=dict(arrowstyle='-|>', lw=1.4, color=INK)); s.t(x+22, y, 'BOW', 9, w='bold', va='center')
    def notes(s, items, y=566, size=8.6, width=44):
        import textwrap
        for m in items:
            head = m.startswith('#')
            for l in textwrap.wrap(m.lstrip('#'), width if not head else 40) or ['']: s.t(695, y, l, size+2 if head else size, w='bold' if head else 'normal', va='top'); y -= size*(.62 if head else .52)
            y -= 2
        return y
    def key(s, items, y):
        for fc, ec, h, m in items: s.p.add_patch(plt.Rectangle((695, y-4), 9, 4.5, fc=fc, ec=ec, lw=.7, hatch=h)); s.t(708, y-1.8, m, 8, va='center'); y -= 8
        return y
    def save(s, pdf): pdf.savefig(s.f); plt.close(s.f)
def dim(ax, a, b, off, size=6, txt=None):
    """dimension line from a to b in sheet metres, off mm to the left of the direction a to b"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b-a); d = (b-a)/L; n = np.array((-d[1], d[0])); m = ax.mm; p, q = a+n*off*m, b+n*off*m; ln = lambda u, v, w=.35: ax.plot([u[0], v[0]], [u[1], v[1]], c=INK, lw=w/.3528*.5, zorder=8, clip_on=False)
    ln(p, q); sg = np.sign(off); [ln(e+n*sg*1.2*m, f+n*sg*1.4*m, .2) for e, f in ((a, p), (b, q))]; k = (d+n)*1.1*m; [ln(e-k, e+k, .7) for e in (p, q)]; an = math.degrees(math.atan2(d[1], d[0])); an = an-180 if an > 90.1 else an+180 if an <= -89.9 else an
    u = np.array((-math.sin(math.radians(an)), math.cos(math.radians(an)))); c = (p+q)/2+u*1.6*m; ax.text(*c, txt or f'{L:.2f}', fontsize=size, rotation=an, ha='center', va='center', rotation_mode='anchor', color=INK, zorder=9, clip_on=False)
GLAZ, WALLC, FURN, HALLC, DUCTC = '#2f8fd0', '#27323d', '#e3e6e9', '#f3efe2', '#d9d2c4'
def plan(ax, d, clip, scale, labels=True, furn=True):
    m = ax.mm; cl = lambda g: T2(g.intersection(clip)); h = cl(G.hull(d.z)); draw(ax, h, '#f4f0ea', '#8a8f94', .35, 1); free = h.difference(T2(d.plate)); draw(ax, free, 'none', '#c9bfae', .0, 1.1, hatch='////'); draw(ax, cl(d.duct), DUCTC, '#8a8175', .1, 1.4); draw(ax, cl(d.space), 'w', 'none', 0, 1.5); draw(ax, cl(d.hall), HALLC, 'none', 0, 1.6)
    draw(ax, cl(d.wall_cut), WALLC, 'none', 0, 4); draw(ax, cl(unary_union(d.glaz).intersection(unary_union([d.plate, d.bay_walls]))) if d.glaz else Polygon(), '#cfe8f7', GLAZ, .13, 4.1)
    for r in d.rooms:
        if not clip.contains(r.fp.centroid): continue
        if r.area == 'Hangar' and r.h > 7: draw(ax, T2(r.fp), '#fbfaf6', INK, .35, 2)
        if furn and scale <= 250:
            W_, F = G.items(r); [draw(ax, T2(p), FURN, '#8d979f', .09, 3) for p in F]; [draw(ax, T2(p), WALLC, 'none', 0, 3.5) for p in W_]
        if labels:
            c = t2(r.fp.centroid.coords[0]); v = t2(r.along); an = math.degrees(math.atan2(v[1], v[0])); an = (an+90) % 180-90; wide = math.dist(*[r.fp.exterior.coords[i] for i in (0, 1)])/m if r.area not in ('Hangar', 'Bridge') else 90; fs = min(6.5, max(3.6, wide/7.2))
            ax.text(*c, f'{r.id}\n{r.type}\n{r.fp.area:.0f} m²' if scale <= 300 else f'{r.id}\n{r.type}', fontsize=fs, rotation=an, rotation_mode='anchor', ha='center', va='center', color=INK, zorder=10, linespacing=1.15, bbox=dict(fc='w', ec='none', alpha=.8, pad=.6))
    for q in d.doors:
        if not clip.contains(Point(q['p'])): continue
        if q['kind'] == 'open': continue
        if q['poly'] is None: ax.text(*t2(q['p']), q['label'], fontsize=4.5, ha='center', va='bottom', color='#8a3b2a', zorder=10); continue
        draw(ax, T2(q['poly']), 'w', '#c0392b', .13, 4.2)                    # sliding leaf shown shut
        a, b = np.array(q['p'])-q['t']*q['w']/2+q['n']*.06, np.array(q['p'])+q['t']*q['w']/2+q['n']*.06; ax.plot(*zip(t2(a), t2(b)), c='#c0392b', lw=.9, zorder=4.3, solid_capstyle='butt')
    for n, k, b in d.shaft:
        if not clip.contains(b.centroid): continue
        x0, y0, x1, y1 = b.bounds; stop = n in d.stops; draw(ax, T2(b), 'w', INK, .2, 3)
        if k == 'stair':
            for i in range(1, 12): u = y0+(y1-1.2-y0)*i/11; ax.plot(*zip(t2((x0, u)), t2((x1, u))), c=INK, lw=.35, zorder=3.2)
            ax.plot(*zip(t2(((x0+x1)/2, y0)), t2(((x0+x1)/2, y1-1.2))), c=INK, lw=.7, zorder=3.3)
        else: [ax.plot(*zip(t2(a), t2(c)), c=INK, lw=.35, zorder=3.2) for a, c in (((x0, y0), (x1, y1)), ((x0, y1), (x1, y0)))]
        scale <= 300 and ax.text(*t2(((x0+x1)/2, y0-.5)), 'STAIR' if k == 'stair' else k.upper().replace('LIFT', 'L'), fontsize=5, ha='right', va='center', color=INK, zorder=9)
def grid(ax, s, x, y, w, h, ox, oy, scale):
    """10 m or 20 m setting-out grid, numbered from the middle of the ship"""
    st = 10 if scale <= 250 else 20 if scale <= 500 else 50
    for u in range(math.ceil(ox/st)*st, int(ox+w*scale/1000)+1, st): ax.plot([u, u], [oy, oy+h*scale/1000], c='#b8c2ca', lw=.35, ls=(0, (12, 4, 2, 4)), zorder=.5); s.t(x+(u-ox)*1000/scale, y+h+1, f'{u:+d}', 6, ha='center', c='#5d6a75')
    for u in range(math.ceil(oy/st)*st, int(oy+h*scale/1000)+1, st): ax.plot([ox, ox+w*scale/1000], [u, u], c='#b8c2ca', lw=.35, ls=(0, (12, 4, 2, 4)), zorder=.5); s.t(x-1, y+(u-oy)*1000/scale, f'{abs(u)}{"S" if u < 0 else "P" if u > 0 else ""}', 6, ha='right', va='center', c='#5d6a75')
VX, VY, VW, VH = 30, 46, 645, 520
def pick(w, h): return next(k for k in (50, 75, 100, 125, 150, 200, 250, 300, 400, 500, 750, 1000, 1250, 1500, 2000) if w*1000/k <= VW-26 and h*1000/k <= VH-26)
def walk(d):
    """[(furthest walk from any room door to the nearest stair, that room, stairs)] for each block of the deck"""
    if d.hall.is_empty: return None
    from shapely.prepared import prep; g = nx.Graph(); st = .5; pr = prep(d.hall.buffer(-.35)); x0, y0, x1, y1 = d.hall.bounds; I = {(i, j) for i in range(int((x1-x0)/st)+1) for j in range(int((y1-y0)/st)+1) if pr.contains(Point(x0+i*st, y0+j*st))}
    for i, j in I:
        for a, b in ((1, 0), (0, 1), (1, 1), (1, -1)):
            if (i+a, j+b) in I: g.add_edge((i, j), (i+a, j+b), weight=st*math.hypot(a, b))
    A = np.array(list(I)); near = lambda p: tuple(A[np.argmin(((A*st+(x0, y0)-np.array(p))**2).sum(1))]); src = {near(q['p']) for q in d.doors if q['kind'] == 'stair'}
    if not src: return None
    D = nx.multi_source_dijkstra_path_length(g, src); out = []
    for c in nx.connected_components(g):                                            # one entry per block that can be walked round without leaving the deck
        v = [(D[k], q['room']) for q in d.doors if q['kind'] == 'room' for k in [near(q['p'])] if k in c and k in D]; n = sum(q['kind'] == 'stair' and near(q['p']) in c for q in d.doors)
        if v and n: out.append((*max(v), n))
    return sorted(out, reverse=True) or None
STATS = {}
def stats():
    for z in range(-72, 132, 4):
        h = G.hull(z); d = DK.get(z); u = d.plate if d else Polygon(); zs = {}
        if z == -60: h = unary_union([h, *[r.fp for r in d.rooms]]); u = unary_union([u, *[r.fp for r in d.rooms]])
        fr = h.difference(u) if not u.is_empty else h
        for n, b in G.zone_boxes(z): a = fr.intersection(b).area; a > 1 and zs.__setitem__(n, a)
        STATS[z] = dict(hull=h.area, rooms=sum(r.fp.area for r in d.rooms) if d else 0, halls=d.hall.area if d else 0, cores=sum(b.area for _, _, b in d.shaft) if d else 0, free=fr.area, duct=d.duct.area if d else 0, zones=zs, walk=walk(d) if d else None)
def deck_sheets():
    J = []; 
    for z in sorted(DK, reverse=True):
        d = DK[z]; parts = [('', box(-200, -600, 200, 600))]
        if z == 0: parts = [('forward', box(-200, 142, 200, 600)), ('spine and aft lifts', box(-24, -290, 24, 160))]
        elif 66 < z < 84: parts = [('command tower', box(-200, 0, 200, 600)), ('reactor housing', box(-200, -600, 200, 0))]
        elif 38 < z < 66: parts = [('command tower', box(-200, 0, 200, 600))]
        elif z == -4: parts = [('forward', box(-200, 142, 200, 600))]
        for i, (nm, c) in enumerate(parts): J.append((f'A-1{d.no:02d}'+('' if len(parts) == 1 else 'AB'[i]), z, nm, c))
    return J
def deck_sheet(no, z, nm, c, pdf):
    d = DK[z]; con = unary_union([d.plate, *[r.fp for r in d.rooms]]).intersection(c); b = T2(con).bounds; w, h = b[2]-b[0]+8, b[3]-b[1]+8; sc = pick(w, h); s = Sheet(no, f'Deck {d.no}'+(f': {NAMES[z]}' if z in NAMES else ''), sc, f'Floor level {z:+.2f} m'+(f', {nm}' if nm else '')); ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc); grid(ax, s, VX, VY, VW, VH, ox, oy, sc); vis = affinity.affine_transform(box(ox, oy, ox+VW*sc/1000, oy+VH*sc/1000), [0, -1, 1, 0, 0, 0]); plan(ax, d, c.intersection(vis) if z != 0 or 'spine' not in nm else c, sc)
    b2 = T2(con).bounds; dim(ax, (b2[0], b2[1]), (b2[2], b2[1]), -9, 7); dim(ax, (b2[2], b2[1]), (b2[2], b2[3]), -9, 7)
    for q in ('S', 'A', 'F', 'P'):                                                    # room widths along each wall
        for r in d.rooms:
            if r.area in ('Hangar', 'Bridge') or r.id[3] != q or not c.contains(r.fp.centroid) or sc > 250: continue
            f = [np.array(p)+r.out*SKIN for p in list(r.fp.exterior.coords)[:2]]; a, e = map(t2, f); o = t2(r.out); v = np.subtract(e, a); off = 3.5 if (-v[1]*o[0]+v[0]*o[1]) > 0 else -3.5; dim(ax, a, e, off, 5)
    s.bar(36, 22, sc); s.bow(200, 24); n = [r for r in d.rooms if c.contains(r.fp.centroid)]; from collections import Counter; k = Counter(r.type for r in n); q = STATS[z]; wk = q['walk']
    y = s.notes([f'#Deck {d.no} rooms']+[f'{b_} x {a}' for a, b_ in k.most_common()]+[f'{sum(r.fp.area for r in n):,.0f} m² in {len(n)} rooms on this sheet']); y = s.key([(WALLC, WALLC, None, 'Wall'), ('#cfe8f7', GLAZ, None, 'Window, 0.90 wide, sill 1.25, head 2.60'), ('w', '#c0392b', None, 'Sliding door, shown shut'), (HALLC, '#b9b39f', None, 'Corridor, 2.60 high'), (FURN, '#8d979f', None, 'Furniture (scales to 1:250)'), *([(DUCTC, '#8a8175', None, 'Closed duct shaft, empty for now')] if d.duct.area > 1 else []), ('#f4f0ea', '#c9bfae', '////', 'Inside the hull, nothing designed yet')], y-4)
    L_ = ['#Whole deck', f"Hull {q['hull']:,.0f} m²", f"Rooms {q['rooms']:,.0f} m², corridors {q['halls']:,.0f} m²", f"Nothing designed yet {q['free']:,.0f} m² ({100*q['free']/q['hull']:.0f}%)"]
    by = {r.id: r for r in d.rooms}; wk = [w for w in wk or [] if c.contains(by[w[1]].fp.centroid)]
    if q['duct'] > 1: L_.append(f"Of that, closed duct shafts {q['duct']:,.0f} m²")
    if wk: L_ += ['#Way out', f'Furthest walk from a room door to the nearest stair: {wk[0][0]:.0f} m, from {wk[0][1]}', f'Stairs: {wk[0][2]}'+(' (a building would need at least two)' if wk[0][2] < 2 else '')]
    s.notes(L_, y-4); s.save(pdf)
def shade(ax, axis, sg, col='#dfe3e6'):
    T, N = G.shell(); n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None]+1e-12; k = n[:, axis]*sg > .02; T, n = T[k], n[k]; o = np.argsort(T[..., axis].mean(1)*sg); T, n = T[o], n[o]; lt = np.array((.45, .35, .82)); lt = lt/np.linalg.norm(lt); g = .60+.38*np.clip(np.abs(n[:, axis])*.75+n@lt*.25, 0, 1)
    xy = {0: lambda t: np.stack([t[..., 1], t[..., 2]], -1), 2: lambda t: np.stack([t[..., 1], -t[..., 0]], -1), 1: lambda t: np.stack([t[..., 0]*(-sg), t[..., 2]], -1)}[axis](T); ax.add_collection(PolyCollection(xy, facecolors=np.stack([g, g, g*1.01], 1).clip(0, 1), edgecolors='face', linewidths=.15, rasterized=True, zorder=1))
def ga(pdf):
    k = 2000; s = Sheet('A-010', 'General arrangement', k, 'Side, top and front, outside views'); X = 90
    a = s.view(X, 425, 540, 135, -520, -110, k); shade(a, 0, 1); dim(a, (-500, -73.2), (500, -73.2), -8, 8); dim(a, (500, -73.2), (500, 132.25), -6, 8); s.t(24, 548, 'Starboard side', 11, w='bold')
    a = s.view(X, 190, 540, 222, -520, -222, k); shade(a, 2, 1); dim(a, (-500, -195.75), (-500, 195.75), 7, 8); s.t(24, 400, 'Top', 11, w='bold')
    a = s.view(X+150, 48, 240, 130, -240, -100, k); shade(a, 1, 1); dim(a, (-195.75, -73.2), (195.75, -73.2), -7, 8); s.t(24, 165, 'Front', 11, w='bold'); s.bar(36, 22, k); s.bow(250, 24)
    s.notes(['#Overall size', 'Length 1000.0 m', 'Width over nacelles 391.5 m', 'Height, keel to mast 205.4 m', f'{len(G.D["rooms"])} rooms on {len(DK)} decks']); s.save(pdf)
def section(pdf):
    s = Sheet('A-020', 'Long section', 1000, 'On the centre line, looking to port. Decks 4.00 m apart'); k = 1000
    for (ox, oy, y0, h, lo, hi, nm) in ((130, -82, 330, 235, 130, 400, 'Forward half'), (-500, -90, 60, 235, -500, 130, 'Aft half')):
        a = s.view(20, y0, 664, h, ox, oy, k); hl = G.outline(G.cut(0, .37)); draw(a, hl, '#f4f0ea', '#8a8f94', .35, 1); draw(a, hl, 'none', '#d2c8b6', 0, 1.1, hatch='////')
        for z in range(-72, 100, 4): lv = z in DK and (y0 > 200 or z in (80, 76, 72, 68, 0)); a.plot([ox, ox+664*k/1000], [z, z], c='#9aa6af' if lv else '#d5dbdf', lw=.4 if lv else .2, ls=(0, (6, 3)), zorder=1.2); lv and s.t(23, y0+(z-oy)*1000/k+.2, f'Deck {DK[z].no}  {z:+d}', 5.5, bbox=dict(fc='w', ec='none', pad=.4))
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
    s.bar(36, 22, 1000); s.bow(200, 24); y = s.key([('#bcd3ea', INK, None, 'Room cut by the section'), (HALLC, INK, None, 'Corridor'), ('#e8b9ae', INK, None, 'Stairs'), ('#f1d6a8', INK, None, 'Lift shaft'), ('#f4f0ea', '#c9bfae', '////', 'Inside the hull, nothing designed yet')], 566); s.notes(['#How the zones join', 'Stairs A and lifts: bridge to flight control, decks 1 to 36.', 'Stairs B: decks 3 to 13, 23 and 24. Stairs C: decks 7 to 13, 23 and 24.', 'Spine: 414 m walk on deck 23 from the bow half to the aft lifts.', 'Aft stairs and lifts: deck 23 up to the reactor housing, decks 3 to 6.', 'Hangar stairs: decks 35, 36 and 38.', 'Decks 14 to 22 and 25 to 34 have no floors, corridors or rooms. The shafts pass straight through them.'], y-6); s.save(pdf)
def zoning(pdf):
    s = Sheet('A-030', 'Use of space, proposed', 'No scale', 'What could fill the hull. Nothing here is modelled'); Z = [-72, -64, -48, -32, -20, -8, 0, 8, 20, 32, 40, 52, 64, 76, 88]; k = 4700; w, h = 217, 100
    for i, z in enumerate(Z):
        x, y = 16+(i % 3)*224, 470-(i//3)*111; a = s.view(x, y, w, h, -505, -230, k); hl = G.hull(z); [draw(a, T2(hl.intersection(b)), G.ZONES[n][1], '#7a7f85', .05, 2) for n, b in G.zone_boxes(z)]; draw(a, T2(hl), 'none', INK, .13, 3)
        if z in DK: draw(a, T2(DK[z].plate), '#1f4e79', '#1f4e79', .05, 4)
        s.t(x+3, y+h-6, f'Deck {round((92-z)/4)}, level {z:+d}', 8, w='bold')
    tot = {}; [tot.__setitem__(n, tot.get(n, 0)+a) for q in STATS.values() for n, a in q['zones'].items()]; y = 566; s.t(695, y, 'Proposed zones', 10, w='bold', va='top'); y -= 9; import textwrap
    for n, (m, c, u) in enumerate(G.ZONES):
        s.p.add_patch(plt.Rectangle((695, y-4.5), 8, 4.5, fc=c, ec=INK, lw=.5)); s.t(706, y, f'{m}: {tot.get(n, 0):,.0f} m²', 7.5, w='bold', va='top'); y -= 4.6
        for l in textwrap.wrap(u, 56): s.t(706, y, l, 6.5, va='top'); y -= 3.4
        y -= 3.4
    s.p.add_patch(plt.Rectangle((695, y-4.5), 8, 4.5, fc='#1f4e79', ec=INK, lw=.5)); s.t(706, y, 'Designed and modelled', 7.5, w='bold', va='top'); s.notes(['Areas are floor area if every 4 m level had a floor. Tanks and engine rooms would have far fewer.'], y-12); s.bow(20, 22); s.save(pdf)
def rooms_sheets(pdf):
    seen = {}
    for z in sorted(DK, reverse=True):
        for r in DK[z].rooms: r.at and r.area != 'Hangar' and seen.setdefault(r.type, r)
    for i, (kind, r) in enumerate(sorted(seen.items(), key=lambda q: q[0])):
        no = f'A-2{i+1:02d}'; n = sum(q['type'] == kind for q in G.D['rooms'])
        if ONLY and no not in ONLY: continue
        a = r.at; inv = lambda g: affinity.rotate(affinity.translate(g, -a['at'][0], a['at'][2]), -math.degrees(a['yaw']), origin=(0, 0)); d = r.deck; fp = inv(r.fp); b = fp.bounds; w, h = b[2]-b[0], b[3]-b[1]; sc = next(k for k in (20, 25, 50, 75, 100) if (w+2.2)*1000/k < 628 and (h+3)*1000/k < 440); s = Sheet(no, kind, sc, f'Typical of {n}. Drawn from {r.id}' if n > 1 else r.id)
        ox, oy = (b[0]+b[2])/2-VW*sc/2000, (b[1]+b[3])/2-VH*sc/2000; ax = s.view(VX, VY, VW, VH, ox, oy, sc); near = r.fp.buffer(1.7, join_style=2); draw(ax, inv(d.hall.intersection(near)), HALLC, 'none', 0, 1); draw(ax, inv(d.wall_cut.intersection(near)), WALLC, 'none', 0, 4); [draw(ax, inv(g), '#cfe8f7', GLAZ, .18, 4.1) for g in d.glaz if g.intersects(r.fp.buffer(.3))]; draw(ax, inv(r.fp), 'w', 'none', 0, 1.2)
        low = b[1]; W_, F = G.items(r); [draw(ax, inv(p), FURN, '#66727c', .18, 3) for p in sorted(F, key=lambda p: -p.area)]; [draw(ax, inv(p), WALLC, 'none', 0, 3.5) for p in W_]
        for q in d.doors:
            if q.get('poly') is not None and q.get('room') == r.id: g = inv(q['poly']); draw(ax, g, 'w', '#c0392b', .25, 4.2); gb = g.bounds; low = min(low, gb[1]); dim(ax, (gb[0], gb[1]), (gb[2], gb[1]), -8, 7)
        dim(ax, (b[0], low), (b[2], low), -19, 9); dim(ax, (b[2], b[1]), (b[2], b[3]), -16, 9)
        if kind != 'Bridge':
            xs = sorted(inv(Point(p)).x for p in r.wins); xs = [b[0], *xs, b[2]]; [dim(ax, (p, b[3]+SKIN), (q, b[3]+SKIN), 6, 6.5) for p, q in zip(xs, xs[1:]) if r.wins and q-p > .15]
        s.t(VX, 572, 'Windows are dimensioned to their centres', 7, c='#5d6a75') if kind != 'Bridge' and r.wins else None; s.bar(36, 22, sc)
        s.notes([f'#{kind}', f'Floor area {r.fp.area:.1f} m²', f'Clear size {w:.2f} x {h:.2f} m', f'Room height {r.h:.2f} m' if kind != 'Bridge' else f'Ceiling height {r.h:.2f} m', f'Windows {len(r.wins)}, each 0.90 x 1.35 m, sill at 1.25 m' if r.wins else 'No windows: this room is inside the ship' if kind != 'Bridge' else 'Glazing is one continuous band', f'Door {r.door[1]:.2f} m wide, {DOOR_H} m high' if r.door else '', 'Furniture is drawn from the shapes players bump into, so rounded items look square.', 'Loose items with no collision are left out.', 'Rooms: '+', '.join(q['id'] for q in G.D['rooms'] if q['type'] == kind)], size=8.6, width=44); s.save(pdf)
def cover(pdf):
    s = Sheet('A-000', 'Cover, areas and open points', 'No scale', 'Issue B'); s.t(30, 545, 'ISV PERIHELION', 34, w='bold'); s.t(30, 531, 'Concept drawing set, issue B', 16); H_ = sum(q['hull'] for q in STATS.values()); R_ = sum(q['rooms'] for q in STATS.values()); C_ = sum(q['halls']+q['cores'] for q in STATS.values()); F_ = sum(q['free'] for q in STATS.values())
    s.t(30, 512, 'Floor area by deck (m²)', 12, w='bold'); y = 503; X = (30, 62, 105, 137, 169, 201, 245, 285)
    for x, m in zip(X, ('Deck', 'Level', 'Hull', 'Rooms', 'Corridors', 'Not designed', 'Longest walk', 'Stairs')): s.t(x, y, m, 7, w='bold')
    y -= 5
    for z in sorted(DK, reverse=True):
        q = STATS[z]; wk = q['walk']; v = (f'{DK[z].no}  {NAMES.get(z, "")}', '', f"{q['hull']:,.0f}", f"{q['rooms']:,.0f}", f"{q['halls']:,.0f}", f"{q['free']:,.0f}", f'{wk[0][0]:.0f} m' if wk else '-', ' + '.join(str(w[2]) for w in wk) if wk else '-'); [s.t(x, y, m, 7) for x, m in zip(X, v)]; s.t(80, y, f'{z:+d}', 7); y -= 5.2
    y -= 2; o = [q for z, q in STATS.items() if z not in DK]; [s.t(x, y, m, 7) for x, m in zip(X, (f'{len(o)} other levels', '', f"{sum(q['hull'] for q in o):,.0f}", '0', '0', f"{sum(q['free'] for q in o):,.0f}"))]; y -= 6; [s.t(x, y, m, 7.5, w='bold') for x, m in zip(X, ('Total', '', f'{H_:,.0f}', f'{R_:,.0f}', f"{sum(q['halls'] for q in STATS.values()):,.0f}", f'{F_:,.0f}'))]; y -= 12
    s.t(30, y, f'Rooms, corridors, stairs and lifts fill {100*(R_+C_)/H_:.1f}% of the floor area the hull could hold.', 11, w='bold', c='#a8321f'); y -= 14; s.t(30, y, 'Before this could be built', 12, w='bold'); y -= 9
    wm = max((q['walk'][0][0], z) for z, q in STATS.items() if q['walk']); import textwrap
    for m in ('No structure is designed: no frames, beams, floor build-up or hull thickness beyond a 0.6 m allowance.', f'The reactor housing (decks 3 to 6) and the bridge have only one stair each. A building this size needs at least two, far apart. The furthest door is {wm[0]:.0f} m from a stair (deck {DK[wm[1]].no}).', 'Decks 14 to 22 and 25 to 34 have no floors. The proposed use on A-030 is a suggestion only.', 'No air, water, power, waste or fire systems are drawn. The 0.6 m above each ceiling is all they have.', 'The hull is a surface made for a game. It is accurate to look at, but it is not a sealed solid.', 'Gaps between corridors and rooms are drawn as solid wall, over 1 m thick in places. They should become ducts or cupboards.', 'The duct shafts between the tower rooms are empty. Nothing is routed through them yet.', 'Corridors are 2.60 m high and rooms 3.40 m. Stairs are drawn as shafts; steps need detailing.'):
        for j, l in enumerate(textwrap.wrap(m, 112)): s.t(30 if j else 30, y, ('•  ' if j == 0 else '    ')+l, 8); y -= 4.8
        y -= 1.6
    s.t(370, 512, 'Drawings', 12, w='bold'); y = 503; n = 0
    for a, b, c in SHEETS[:-1]: cx = 370+155*(n//62); s.t(cx, y, a, 7.5, w='bold'); s.t(cx+18, y, b, 7.5); s.t(cx+112, y, c if isinstance(c, str) else f'1:{c}', 7.5); y -= 7.2; n += 1
    s.notes(['#How to read these', 'All sizes are in metres. Print at A1 for the scales to be true.', 'Bow is to the right on every plan. Grid lines give metres from the middle of the ship: + is towards the bow, S is starboard, P is port.', 'Deck n has its floor at 92 - 4n metres.', 'Everything is drawn from the same plan the game uses, so the drawings, the game and the CAD files agree.']); s.save(pdf)
def dxf(z):
    d = DK[z]; doc = ezdxf.new('R2010', setup=True); doc.units = ezdxf.units.M; ms = doc.modelspace(); [doc.layers.add(n, color=c) for n, c in (('S-HULL', 8), ('A-WALL', 7), ('A-DOOR', 1), ('A-GLAZ', 4), ('A-FURN', 9), ('A-ROOM', 5), ('A-CORR', 3), ('A-DUCT', 33), ('A-STAIR', 6), ('A-ANNO', 2), ('A-ZONE', 30))]
    def put(g, l):
        for p in polys(g): [ms.add_lwpolyline([(x, y) for x, y in list(r.coords)[:-1]], close=True, dxfattribs=dict(layer=l)) for r in [p.exterior, *p.interiors]]
    txt = lambda p, m, h, l, a=0: ms.add_text(m, height=h, rotation=a, dxfattribs=dict(layer=l)).set_placement(p, align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    put(T2(G.hull(z)), 'S-HULL'); put(T2(d.wall_cut), 'A-WALL'); put(T2(d.hall), 'A-CORR'); put(T2(d.duct), 'A-DUCT'); [put(T2(g), 'A-GLAZ') for g in d.glaz]; [put(T2(q['poly']), 'A-DOOR') for q in d.doors if q['poly'] is not None]; [put(T2(b), 'A-STAIR') for _, _, b in d.shaft]
    for r in d.rooms:
        put(T2(r.fp), 'A-ROOM'); W_, F = G.items(r); [put(T2(p), 'A-WALL') for p in W_]; [put(T2(p), 'A-FURN') for p in F]; c = t2(r.fp.centroid.coords[0]); v = t2(r.along); an = (math.degrees(math.atan2(v[1], v[0]))+90) % 180-90; txt(c, f'{r.id} {r.type}', .35, 'A-ANNO', an)
    for n, b in G.zone_boxes(z): g = G.hull(z).intersection(b).difference(d.plate); [(put(T2(p), 'A-ZONE'), txt(t2(p.representative_point().coords[0]), 'PROPOSED: '+G.ZONES[n][0].upper(), 1.2, 'A-ZONE')) for p in polys(g) if p.area > 300]
    doc.saveas(f'{OUT}/dxf/deck_{d.no:02d}.dxf'); a = doc.audit(); return len(ms), len(a.errors)
def job(a):
    k, nos = a; global ONLY; ONLY = set(nos); SHEETS.clear(); f = f'{OUT}/part{k}.pdf'
    with PdfPages(f) as pdf:
        for n, fn in (('A-010', ga), ('A-020', section), ('A-030', zoning)): n in ONLY and fn(pdf)
        [deck_sheet(*j, pdf) for j in deck_sheets() if j[0] in ONLY]; any(n.startswith('A-2') for n in ONLY) and rooms_sheets(pdf)
    return f, list(SHEETS)
if __name__ == '__main__':
    import multiprocessing as mp, pymupdf; os.makedirs(OUT+'/dxf', exist_ok=True); stats(); kinds = len({r['type'] for r in G.RJ['rooms']}); al = ['A-010', 'A-020', 'A-030']+[j[0] for j in deck_sheets()]+[f'A-2{i+1:02d}' for i in range(kinds)]; al = [n for n in al if not ONLY or n in ONLY]; N = 3
    with mp.get_context('fork').Pool(N) as pool: res = pool.map(job, [(i, al[i::9]) for i in range(9)], chunksize=1); dx = pool.map(dxf, sorted(DK)) if not ONLY or 'dxf' in ONLY else []
    pages = {n[0]: (f, i, n) for f, sh in res for i, n in enumerate(sh)}; SHEETS[:] = [pages[n][2] for n in sorted(pages)]
    with PdfPages(f'{OUT}/cover.pdf') as pdf: cover(pdf)
    o = pymupdf.open(f'{OUT}/cover.pdf'); src = {f: pymupdf.open(f) for f, _ in res}; toc = [[1, 'A-000 Cover', 1]]
    for n in sorted(pages): f, i, t = pages[n]; o.insert_pdf(src[f], from_page=i, to_page=i); toc.append([1, f'{n} {t[1]}', len(o)])
    o.set_toc(toc); o.save(f'{OUT}/perihelion_drawings.pdf', garbage=3, deflate=True); [os.remove(f) for f in [*src, f'{OUT}/cover.pdf']]; print(len(o), 'sheets', 'dxf (entities, errors)', dx)
    T = {k: sum(q[k] for q in STATS.values()) for k in ('hull', 'rooms', 'halls', 'cores', 'free')}; print({k: round(v) for k, v in T.items()}); print({DK[z].no: [(round(w[0]), w[2]) for w in q['walk']] for z, q in STATS.items() if q['walk']}, 'duct shafts', round(sum(q['duct'] for q in STATS.values())))
