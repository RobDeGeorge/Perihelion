"""The electrical sheets that are not deck plans: general, enlarged rooms, risers, details, schedules, one-line diagrams, load flow, and the checks. Called by elec.py"""
import sheet as K; from sheet import *
import basis as B, route as R, elec_light as L, elec_model as EM, collections
from elec_draw import *; from elec_model import name, Z, room, SQ3, WI, WIRE
model = EM.model
MIN = 7.                                                                                            # pt: capital letters of 1.80 mm. No text of this set is smaller
class Sheet(K.Sheet):
    """no text under 1.8 mm. Tables make their columns as wide as the text needs"""
    def t(s, x, y, m, size=7, *a, **k): return super().t(x, y, m, max(MIN, size), *a, **k)
    def table(s, x, y, cols, rows, size=7, row=None, head=None):
        size = max(MIN, size); rows = [[('' if v is None else str(v)) for v in r] for r in rows]; cols = fit_cols(cols, rows, size); row = max(row or 4.4, 3.9 if size < 7.2 else size*.58); W_ = sum(c[1] for c in cols); y0 = y; head and s.t(x, y+1.5, head, size+2.5, w='bold'); s.p.add_patch(plt.Rectangle((x, y-row*1.25), W_, row*1.25, fc='#e6eaee', ec='none', zorder=0))
        def put(vals, y, h, w='normal'):
            q = x
            for v, (n, cw, al) in zip(vals, cols): v and s.t(q+(1 if al == 'l' else cw/2 if al == 'c' else cw-1), y-h/2, v, size, w=w, va='center', ha={'l': 'left', 'c': 'center', 'r': 'right'}[al]); q += cw
        put([c[0] for c in cols], y, row*1.25, 'bold'); y -= row*1.25; s.p.plot([x, x+W_], [y, y], c=INK, lw=.8)
        for r in rows: put(r, y, row); y -= row; s.p.plot([x, x+W_], [y, y], c='#b8c2ca', lw=.35)
        s.p.add_patch(plt.Rectangle((x, y), W_, y0-y, fc='none', ec=INK, lw=.9)); q = x
        for c in cols[:-1]: q += c[1]; s.p.plot([q, q], [y0, y], c='#8a959f', lw=.35)
        if y < 14: print('TABLE OFF THE SHEET', s.no, round(y))
        if x+W_ > 687 and x < 687: print('TABLE TOO WIDE', s.no, head, round(x+W_))
        s.right = x+W_; return y
    def notes(s, items, y=566, size=8.6, width=44): r = super().notes(items, y, size, width); f = min((t.get_fontsize() for t in s.p.texts if abs(t.get_position()[0]-695) < .1), default=9); f < MIN-.01 and print('NOTES UNDER 1.8 mm', s.no, round(f, 1)); return r
def fit_cols(cols, rows, size=MIN):
    """columns as wide as their longest text, but not narrower than their share of the space the caller gave"""
    k = size*.3528; w = [max([EMW(c[0])*k*1.08]+[EMW(str(r[i]))*k for r in rows if i < len(r) and r[i] is not None])+2.4 for i, c in enumerate(cols)]; free = sum(c[1] for c in cols)-sum(w); return [(c[0], v+max(0, free)*c[1]/sum(q[1] for q in cols), c[2]) for c, v in zip(cols, w)]
from elec_draw import em as EMW
K.Sheet = Sheet                                                                                     # the plans of this set use it too
# ================================================================ equipment sizes, m (w along the wall, d deep, h, free depth in front)
def equip_of(rid):
    """everything electrical that stands in a room -> items for elec_draw.pack, biggest first"""
    M = model(); Q, S, U, TX = M['Q'], M['S'], M['U'], M['TX']; it = []; add = lambda tag, w, d, h, clear, kind, **k: it.append(dict(tag=tag, w=w, d=d, h=h, clear=clear, kind=kind, **k))
    for s, rm in EM.MSG.items():
        if rm == rid: add(f'MSG-{s}', 8*.70, 1.35, 2.3, 1.5, 'mv', n=8)
    for s, rm in EM.TSG.items():
        if rm == rid: add(f'TSG-{s}', 8*.70, 1.35, 2.3, 1.5, 'mv', n=8)
    for t, u in S.items():
        if u.room == rid:
            k = {750: (1.9, 1.3), 1000: (2.0, 1.35), 1500: (2.2, 1.45), 2000: (2.4, 1.5), 2500: (2.6, 1.6), 3000: (2.8, 1.7), 3750: (3.0, 1.8)}[u.rating]; add(t.replace('USS', 'TX'), *k, 2.4, .9, 'tx', off=.3, turn=True); add(t, (2+math.ceil((3+2*len(u.feeds))/4))*.76, 1.5 if u.rating > 1000 else 1.2, 2.3, 1.07, 'lv')
    for g, u in U.items():
        for s, rm in u.rooms.items():
            if rm == rid: add(f'UPS-{g}-{s}', 1.2 if u.unit <= 200 else 1.6 if u.unit <= 400 else 2.4, .9, 2.0, 1.07, 'ups'); add(f'UO-{g}-{s}', .9, .6, 2.1, 1.07, 'lv'); [add(f'BAT-{g}-{s}{i+1}', 1.1, .9, 2.2, 1.07, 'bat') for i in range(u.cabinets)]
    for t, p in Q.items():
        if p.get('loc'): continue                                                                       # stands in a closet of the corridor wall: sheet E-505
        if p.room == rid: a = p.bus; w, d, h = (.51, .20, 1.5) if a <= 400 else (.61, .30, 1.9) if a <= 600 else (.92, .60, 2.3); add(t, w*p.sections, d, h, 1.07 if p.v == 480 else .915, 'panel', v=p.v)
        if p.room == rid and p.kind in ('CB', 'LM', 'AX') or p.room == rid and p.kind in ('UB', 'LS') and p.parent.startswith('UO'): add(('STS-' if p.kind in ('UB', 'LS') else 'ATS-')+t, .51 if p.main <= 200 else .66, .33, 1.2 if p.main <= 200 else 1.8, 1.07, 'ats')
    for t, x in TX.items():
        if x.room == rid and not Q[x.panel].get('loc'): w, d = (.45, .40) if x.kva <= 15 else (.52, .47) if x.kva <= 30 else (.66, .56) if x.kva <= 75 else (.75, .65) if x.kva <= 112.5 else (.86, .75) if x.kva <= 150 else (1.05, .9) if x.kva <= 225 else (1.15, 1.); add(t, w, d, .7+x.kva/300, .3, 'dry', off=.15, turn=True)
    for k, rm in {**{f'SSTG-{k}': v for k, v in EM.GEN.items()}}.items():
        if rm == rid: add(k, 6.8, 2.2, 2.6, 1.5, 'gen', off=.9)
    for s, rm in EM.EPU.items():
        if rm == rid: n = math.ceil(M['MV'].epu/200); [add(f'EPU-{s}/{i+1}', 1.21, .74, 2.2, 1.0, 'fc') for i in range(n)]; add(f'TX-EPU-{s}', 2.8, 1.7, 2.4, .9, 'tx', off=.3, turn=True); add(f'INV-{s}', 3.0, .9, 2.2, 1.07, 'lv')
    order = {'gen': 0, 'mv': 1, 'tx': 2, 'lv': 3, 'ups': 4, 'fc': 5, 'bat': 5, 'panel': 6, 'ats': 7, 'dry': 8}; return sorted(it, key=lambda q: (order[q['kind']], -q['w']*q['d'], q['tag']))
def side_of(q):
    """half of an electrical room an item stands in: side A with the critical boards, side B with the UPS boards"""
    t = q['tag'].replace('ATS-', '').replace('STS-', ''); p = model()['Q'].get(t) or model()['Q'].get(model()['TX'][t].panel if t in model()['TX'] else ''); return None if p is None else 'A' if p.side == 'A' or p.kind in ('CB', 'DC') else 'B'
WALL2 = .20                                                                                        # wall of 2 h between the halves
def shared(rid):
    """does this room hold both sides of a load centre?"""
    return len({p.side for p in model()['Q'].values() if p.room == rid and p.kind == 'HB'}) == 2
_sp = {}
def split(rid):
    """a wall of 2 h through a shared electrical room, with a door to each half -> dict(wall, half {side: outline}, new = door that has to be added (outline, half), left) or None. Every position on both axes is tried until both halves hold their boards with working space"""
    if rid in _sp: return _sp[rid]
    r = room(rid); it = [q for q in equip_of(rid)]; S_ = {s: [q for q in it if side_of(q) in (s, None)] for s in 'AB'}; u, v = L.frame(r); c0 = np.array(r.c.coords[0]); big = 60.; best = None; hall = r.deck.hall.buffer(.45); a0 = {s: sum(q['w']*(q['d']+q['clear']) for q in S_[s]) for s in 'AB'}
    for t, n in ((u, v), (v, u)):
        k = [float(np.dot(np.subtract(p, c0), t)) for p in r.fp.exterior.coords]; lo, hi = min(k), max(k)
        for fr in (.5, .45, .55, .4, .6, .36, .64, .32, .68, .28, .72):
            m = c0+t*(lo+(hi-lo)*fr); W = Polygon([m-t*WALL2/2-n*big, m+t*WALL2/2-n*big, m+t*WALL2/2+n*big, m-t*WALL2/2+n*big]).intersection(r.fp); hs = [g for g in getattr(r.fp.difference(W), 'geoms', [r.fp.difference(W)]) if g.area > 1]
            if len(hs) != 2: continue
            hs = [g.simplify(.01) for g in hs]; dz = door_zone(r); has = [dz.is_empty is False and g.intersection(dz).area > .9*r.fp.intersection(dz).area for g in hs]
            if sum(has) != 1: continue                                                             # the wall may not run into the door
            for o in (0, 1):
                new = hs[1-has.index(True)]; nd = None; w = 1.1                                     # the second door: where the other half meets the corridor
                for a, b in sorted(((np.array(a), np.array(b)) for a, b in zip(new.exterior.coords, new.exterior.coords[1:])), key=lambda e: -math.dist(*e)):
                    ln_ = math.dist(a, b); d_ = (b-a)/max(ln_, 1e-9); nn = np.array((-d_[1], d_[0])); nn = nn if new.contains(Point((a+b)/2+nn*.05)) else -nn
                    if ln_ < w+.3 or nd is not None: continue
                    ks = [.15, ln_-w-.15, (ln_-w)/2]
                    for k_ in ks:
                        p, q = a+d_*k_, a+d_*(k_+w)
                        if all(hall.contains(Point(x-nn*.3)) for x in (p, q)): nd = (Polygon([p-nn*.2, q-nn*.2, q, p]), Polygon([p-nn*.1, q-nn*.1, q+nn*1.2, p+nn*1.2])); break
                if nd is None: continue
                half = {('A', 'B')[o]: hs[0], ('A', 'B')[1-o]: hs[1]}; left = 0; pl = {}
                for s, g in half.items():
                    done, lf = pack(r, S_[s], poly=g, door=nd[1] if g is new else dz); lf2 = [q for q in lf if not (q['kind'] == 'dry' and q['w'] <= .66)]; left += len(lf2); pl[s] = (done, lf)
                    if best and left >= best['left']: break
                else:
                    if best is None or left < best['left']: best = dict(wall=W, half=half, new=nd[0], new_side=next(s for s in half if half[s] is new), left=left, pl=pl)
                    if left == 0: _sp[rid] = best; return best
    if best is None and r.fp.area > 200:                                                           # a hall: the two sides stand at its two ends instead
        k = [float(np.dot(np.subtract(p, c0), u)) for p in r.fp.exterior.coords]; lo, hi = min(k), max(k); st = lambda a, b: Polygon([c0+u*a-v*big, c0+u*b-v*big, c0+u*b+v*big, c0+u*a+v*big]).intersection(r.fp); half = {'A': st(lo, lo+3.), 'B': st(hi-3., hi)}; pl = {s: pack(r, S_[s], poly=half[s]) for s in 'AB'}; left = sum(not (q['kind'] == 'dry' and q['w'] <= .66) for s in 'AB' for q in pl[s][1]); best = dict(wall=Polygon(), half=half, new=Polygon(), new_side=None, left=left, pl=pl, apart=hi-lo-3.)
    _sp[rid] = best; return best
def not_split():
    """[(room, why)]: rooms with both sides of a load centre where no wall fits"""
    o = []
    for i in elec_rooms():
        if shared(i): q = split(i); q is None and o.append((i, 'no place for a second door to a corridor, or for the wall')); q and q['left'] and o.append((i, f"{q['left']} boards find no place with their working space"))
    return o
_pk = {}
def pack_fc(r, items):
    """fuel cell room: boards and inverters keep 1.0 m from the modules, out of the hazardous zone"""
    a = [q for q in items if q['kind'] in ('fc', 'tx')]; b = [q for q in items if q not in a]; d1, l1 = pack(r, a); keep = [q['body'].buffer(1.) if q['kind'] == 'fc' else q['body'] for q in d1]; d2, l2 = pack(r, b, zones=[q['zone'] for q in d1]+keep, bodies=[q['body'] for q in d1]); return d1+d2, l1+l2
def packed(rid):
    """floor and wall places first; dry transformers to 75 kVA that find none hang from the ceiling over a panel's working space at 2.30 (allowed above 2.00)"""
    if rid not in _pk:
        r = room(rid); sp = split(rid) if shared(rid) else None; sp = sp if sp and not sp['left'] else None; done, left = pack_fc(r, equip_of(rid)) if rid in EM.EPU.values() else pack(r, equip_of(rid)) if sp is None else [sum((sp['pl'][s][i] for s in 'AB'), []) for i in (0, 1)]; hang = [q for q in left if q['kind'] == 'dry' and q['w'] <= .66]; left = [q for q in left if q not in hang]; used = []
        for q in hang:
            w, d = q['w'], q['d']; ok = None; x0, y0, x1, y1 = r.fp.bounds; u, v = L.frame(r); c0 = np.array(r.c.coords[0])
            for i in np.arange(-6, 6, .15):
                for j in np.arange(-6, 6, .15):
                    c = c0+u*i+v*j; g = Polygon([c-u*w/2-v*d/2, c+u*w/2-v*d/2, c+u*w/2+v*d/2, c-u*w/2+v*d/2])
                    if (r.fp if sp is None else sp['half'][side_of(q)]).buffer(-.1).contains(g) and not any(g.buffer(.25).intersects(o) for o in used) and not any(g.buffer(.05).intersects(o['body']) for o in done if o['h'] > 2.2): ok = g; break
                if ok is not None: break
            if ok is None: left.append(q)
            else: used.append(ok); done.append({**q, 'body': ok, 'zone': Polygon(), 't': u, 'n': v, 'hang': True})
        _pk[rid] = (done, left)
    return _pk[rid]
KC = {'mv': '#f3c9c0', 'tx': '#f1e2b0', 'lv': '#cfe0f3', 'ups': '#d9efdf', 'bat': '#e6f3d2', 'panel': '#cfe0f3', 'ats': '#e5d6ee', 'dry': '#f1e2b0', 'gen': '#f3c9c0', 'fc': '#d9efdf'}
KN = {'mv': '13.8 kV switchgear', 'tx': 'Power transformer, dry type', 'lv': '480 V switchboard', 'ups': 'UPS', 'bat': 'Battery cabinet, 110 kWh', 'panel': 'Panelboard', 'ats': 'Transfer switch', 'dry': 'Transformer 480 to 208Y/120 V', 'gen': 'Turbine generator', 'fc': 'Fuel cell module, 200 kW'}
def elec_rooms():
    M = model(); ids = {p.room for p in M['Q'].values() if not p.get('loc')} | {u.room for u in M['S'].values()} | {x for u in M['U'].values() for x in u.rooms.values()} | set(EM.EPU.values()) | set(EM.GEN.values()); return sorted(ids)
def fire_wall(ax, rid, T_=None):
    """the 2 h wall between the halves of a shared electrical room and the door it needs; both are new. Returns the split or None"""
    sp = split(rid) if shared(rid) else None; T_ = T_ or T2
    if sp and not sp['left'] and sp.get('apart'): return sp
    if sp and not sp['left']: draw(ax, T_(sp['wall']), '#d98a7f', '#8e2a1e', .25, 4.5); draw(ax, T_(sp['new']), 'w', '#8e2a1e', .5, 4.6); return sp
def room_view(s, rid, x, y, w, h, scale, dims=True):
    """one room turned so that its long side lies along the sheet. A tag that does not fit into its box becomes a number with a list under the plan"""
    r = room(rid); a = L.frame(r)[0]; v = t2(a); an = math.degrees(math.atan2(v[1], v[0])); c0 = r.fp.centroid.coords[0]; T_ = lambda g: affinity.rotate(affinity.translate(T2(g), -c0[1], c0[0]), -an, origin=(0, 0)); fp = T_(r.fp); b = fp.bounds; done, left = packed(rid); mm = scale/1000; ls, num = {}, []
    for q in sorted(done, key=lambda q: q['tag']):
        g = T_(q['body']); ga = math.degrees(math.atan2(*np.subtract(T_(Point(q['t'])).coords[0], T_(Point((0, 0))).coords[0])[::-1])); ga = (ga+90) % 180-90; short = q['tag'] if q['kind'] not in ('bat', 'fc') else q['tag'].split('-')[-1].split('/')[-1]; e = g.minimum_rotated_rectangle.exterior.coords; sd = sorted((math.dist(e[0], e[1]), math.dist(e[1], e[2]))); fits = sd[1] > EMW(short)*MIN*.3528*mm+.6*mm and sd[0] > 2.6*mm and not q.get('hang')
        fits or num.append(q['tag']); ls[id(q)] = (g, short if fits else str(len(num)), ga if fits else 0)
    k = MIN*.3528; cw = max([EMW(f'{i+1}  {t}') for i, t in enumerate(num)], default=0)*k+4; nc = max(1, int((w-8)//cw)) if num else 1; nr = math.ceil(len(num)/nc); hl = nr*3.2+(6 if num else 2); mid = (hl+h-12)/2; ox, oy = (b[0]+b[2])/2-w*mm/2, (b[1]+b[3])/2-(mid+2)*mm; ax = s.view(x, y, w, h, ox, oy, scale); ax.T_ = T_; d = r.deck; near = r.fp.buffer(1.2, join_style=2); draw(ax, T_(d.hall.intersection(near)), HALLC, 'none', 0, 1); draw(ax, T_(d.wall_cut.intersection(near)), '#c3cad0', 'none', 0, 2); draw(ax, fp, 'w', 'none', 0, 1.5)
    if (b[3]-b[1])/mm+10 > h-12-hl: print('ROOM VIEW TOO HIGH', s.no, rid, round((b[3]-b[1])/mm), round(h-12-hl))
    for q in d.doors:
        if q.get('poly') is not None and q.get('room') == rid: draw(ax, T_(q['poly']), 'w', '#c0392b', .2, 4)
    sp = fire_wall(ax, rid, T_)
    for q in done:
        if not q.get('hang'): draw(ax, T_(q['zone']), 'none', '#c0392b', .1, 3, ls=(0, (4, 2)))
    for q in done: g, t, ga = ls[id(q)]; hg = q.get('hang'); draw(ax, g, 'none' if hg else KC[q['kind']], CTX if hg else INK, .25, 5, ls='--' if hg else '-'); ax.text(*g.centroid.coords[0], t, fontsize=MIN, rotation=ga, rotation_mode='anchor', ha='center', va='center', zorder=9, color=CTX if hg else INK)
    for i, t in enumerate(num): s.t(x+4+(i//nr)*(w-8)/nc, y+hl-4-(i % nr)*3.2, f'{i+1}  {t}', MIN, va='center')
    if dims: dim(ax, (b[0], b[1]), (b[2], b[1]), -4, 7); dim(ax, (b[2], b[1]), (b[2], b[3]), -4, 7)
    s.t(x+w/2, y+h-3.5, f'{rid}  {r.type}, {r.fp.area:.0f} m²', 8, w='bold', ha='center', va='center'); m = f'{len(done)} items'+(f', NO ROOM FOR {len(left)}: '+', '.join(q['tag'] for q in left[:3])+(' ...' if len(left) > 3 else '') if left else ', all with working space')+(f". Side A and side B {sp['apart']:.0f} m apart" if sp and sp.get('apart') else '. 2 h wall between A and B' if sp else '. NO ROOM FOR A WALL' if shared(rid) else ''); s.t(x+w/2, y+h-8, m, 7, ha='center', va='center', c='#c0392b' if left or shared(rid) and not sp else SOFT); return ax, done, left
def grid_rooms():
    """Electrical rooms sorted into sheets: [(ids, scale, columns, rows)]"""
    big = [i for i in elec_rooms() if room(i).fp.area > 70]; small = [i for i in elec_rooms() if room(i).fp.area <= 70]; out = []
    def long(i): e = room(i).fp.minimum_rotated_rectangle.exterior.coords; return max(math.dist(e[0], e[1]), math.dist(e[1], e[2]))
    fit = lambda sc, cols: (664/cols-3-24)*sc/1000                                                     # longest room that fits a frame with its walls, tags and dimensions
    wide = [i for i in small if long(i) > fit(50, 3)]; mid = [i for i in small if i not in wide and (long(i) > fit(50, 4) or room(i).fp.area > 32)]; sm = [i for i in small if i not in mid+wide]
    out += [('Electrical rooms', sm[i:i+12], 50, 4, 3) for i in range(0, len(sm), 12)]+[('Electrical rooms', mid[i:i+6], 50, 3, 2) for i in range(0, len(mid), 6)]+[('Electrical rooms', wide[i:i+4], 75, 2, 2) for i in range(0, len(wide), 4)]; pw = [i for i in big if room(i).type == 'Power room']; ot = [i for i in big if i not in pw]; rem = []; big3 = sorted([i for i in ot if i not in rem], key=lambda i: (room(i).type == 'Battery room', i))
    out += [('Power rooms', pw[i:i+6], 50, 3, 2) for i in range(0, len(pw), 6)]+[(big_title(g[i:i+4]), g[i:i+4], sc, 2, 2) for sc, g in ((75, [i for i in big3 if long(i) <= fit(75, 2)]), (100, [i for i in big3 if long(i) > fit(75, 2)])) for i in range(0, len(g), 4)]+[('Large rooms with boards', rem[i:i+4], 100, 2, 2) for i in range(0, len(rem), 4)]; return out
def big_title(ids):
    bat = {x for u in model()['U'].values() for x in u.rooms.values()}; t = [m for m, k in (('switchgear', set(EM.MSG.values())|set(EM.TSG.values())|{u.room for u in model()['S'].values()}), ('generators', set(EM.GEN.values())), ('batteries and UPS', bat), ('fuel cells', set(EM.EPU.values())), ('boards of the hangar', {'38HC03'})) if set(ids) & k]; t = t or ['electrical rooms']; m = ', '.join(t[:-1])+(' and ' if len(t) > 1 else '')+t[-1]; return m[0].upper()+m[1:]
def enlarged(no, title, ids, sc, cols, rows, pdf):
    s = Sheet(no, title, sc, ', '.join(ids[:8])+(' ...' if len(ids) > 8 else ''), where=[(Z(i), room(i).fp) for i in ids]); w, h = 664/cols, 552/rows; bad = []
    for k, i in enumerate(ids): ax, done, left = room_view(s, i, 18+(k % cols)*w, 24+(rows-1-k//cols)*h, w-3, h-3, sc); bad += [(i, len(left))] if left else []; s.p.add_patch(plt.Rectangle((18+(k % cols)*w, 24+(rows-1-k//cols)*h), w-3, h-3, fc='none', ec='#aab2b9', lw=.6))
    kinds = {q['kind'] for i in ids for q in packed(i)[0]}; y = 566; s.t(695, y, 'Legend', 10, w='bold', va='top'); y -= 8
    y = s.key([(KC[k], INK, None, KN[k]) for k in KN if k in kinds]+[('w', '#c0392b', None, 'Working space kept free (dashed)')]+([('#d98a7f', '#8e2a1e', None, 'New wall of 2 h between side A and side B'), ('w', '#8e2a1e', None, 'New door to the second half')] if any(shared(i) and split(i) and not split(i)['left'] and not split(i).get('apart') for i in ids) else [])+([('w', CTX, None, 'Hung from the ceiling at 2.30, dashed')] if any(q.get('hang') for i in ids for q in packed(i)[0]) else []), y)
    s.notes(['#Working space (NEC 110.26 and 110.34 as the pattern)', '480 V: 1.07 deep. 208 V: 0.92 deep. 13.8 kV: 1.50 deep. Width: the equipment, at least 0.76. Height 2.00, or the equipment if taller.', 'Working spaces may overlap each other and the way to the door. No equipment stands in them. Transformers stand 0.15 off the wall, power transformers 0.30.', 'The doors of the ship slide. Rooms with 13.8 kV gear or 1,200 A need doors that open outward with a panic bar, and two ways out: open point on E-002.', *(['#Two halves', 'Each half is a fire area of its own. In half A: side A and the critical board. In half B: side B and the UPS boards. The wall and the second door are not on the A sheets yet.'] if any(shared(i) for i in ids) else []), '#Heat', *([f'{i}: {q[0]:.1f} kW lost here, basis {q[1]:.1f} kW' for i in ids for q in [heat(i)] if q[0] > .8][:14] or ['Under 0.8 kW in each of these rooms.'] if not any(i in EM.EPU.values() for i in ids) else []), *([f'Generator windings and bearings: {100*EM.GEN_LOSS:.0f} % of the power, assumed; the turbine casing comes on top. See E-002.'] if any(i in EM.GEN.values() for i in ids) else []), *([f"In an emergency the fuel cells in one room give off about {model()['MV'].epu_need/2*(1/EM.FC_EFF-1):,.0f} kW at {100*EM.FC_EFF:.0f} % efficiency, assumed, into a water circuit. See E-002."] if any(i in EM.EPU.values() for i in ids) else []), *(['#Does not fit', *[f'{i}: {n} items without a legal place' for i, n in bad]] if bad else [])], y-4); s.save(pdf)
def heat(rid):
    """kW given off in a room by its own electrical equipment, in normal operation; and what basis.TYPES allows"""
    M = model(); q = sum(x.loss for x in M['TX'].values() if x.room == rid)+sum(u.loss for u in M['S'].values() if u.room == rid)+sum(u.loss/2 for u in M['U'].values() if rid in u.rooms.values())+sum(.0015*p.kva+.05 for p in M['Q'].values() if p.room == rid)+sum(EM.GEN_LOSS*M['MV'].total/4 for i in EM.GEN.values() if i == rid); return q, B.room(room(rid))['equip']*room(rid).fp.area/1000
# ================================================================ schedules
def rows_sheet(no, title, head, cols, rows, notes, pdf, size=6.2, row=3.95, sub='', n_col=1, gap=6):
    """a long table over several columns of one sheet; returns what did not fit"""
    s = Sheet(no, title, 'No scale', sub); cols = fit_cols([(a, 1., c) for a, _, c in cols], rows); W = sum(c[1] for c in cols); per = int((566-26-row*1.25-6)/row); x = 18
    for k in range(n_col):
        part = rows[k*per:(k+1)*per]
        if part: s.table(x, 566, cols, part, size=size, row=row, head=head if k == 0 else None)
        x += W+gap
    s.notes(notes); s.save(pdf); return rows[n_col*per:]
def paged(no0, title, head, cols, rows, notes, size=6.2, row=3.95, sub=''):
    """[(number, function, args)] for a table that needs several sheets"""
    row = max(row, 3.95); W = sum(c[1] for c in fit_cols([(a, 1., c) for a, _, c in cols], rows)); n = max(1, int((668+6)//(W+6))); per = int((566-26-row*1.25-6)/row)*n; out = []
    for i in range(0, max(1, len(rows)), per): no = f'E-{no0+len(out)}' if isinstance(no0, int) else f'{no0[0]}-{no0[1]+len(out)}'; out.append((no, rows_sheet, (no, title+(f', {len(out)+1}' if len(rows) > per else ''), head, cols, rows[i:i+per], notes, size, row, sub, n)))
    return [(a, _rs, (b,)) for a, f, b in out]
def _rs(a, pdf): no, title, head, cols, rows, notes, size, row, sub, n = a; rows_sheet(no, title, head, cols, rows, notes, pdf, size, row, sub, n)
PW = 163.; PCOL = [('No', 6), ('Load', 41.5), ('kVA', 9.5), ('A', 10.5), ('Wire', 11)]
def clip(t, w, size):
    """cut a text to a column; a full stop shows that it goes on"""
    if EMW(t)*size*.3528 <= w-1.6: return t
    while EMW(t+'.')*size*.3528 > w-1.6: t = t[:-1]
    return t.rstrip()+'.'
tapped = lambda p: [c for c in p.circuits if c.get('tap')]
def panel_h(p): n = len(tapped(p)); return 24+p.poles/2*3.5+(3.5*(1+math.ceil(n/2)) if n else 0)
def panel_table(s, x, y, p):
    """a panel schedule as an American one: odd poles left, even poles right"""
    M = model(); v = '480Y/277 V' if p.v == 480 else '208Y/120 V'; W = PW; t = s.t; row = 3.5; h = panel_h(p); r_ = lambda a, b, c, d, **k: s.p.add_patch(plt.Rectangle((a, b), c, d, **{'fc': 'none', 'ec': INK, 'lw': .6, **k})); r_(x, y-10.5, W, 10.5, fc='#e6eaee', ec='none'); t(x+1.5, y-3.2, p.tag, 9, w='bold', va='center'); f = p.get('feed'); src = p.parent if p.kind != 'HB' or p.parent.startswith('HB') else 'BW-'+p.parent[4:]; src = src if not p.get('tx') else p.tx; bd = M['BD'].get('BD-'+p.tag[3:]) if p.kind == 'HB' else None; tn = next((c.no for c in M['Q'][p.parent].circuits if c.get('tap') and c.sub == p.tag), None) if p.parent in M['Q'] else None; src = f'BD-{p.parent[3:]}, tap {tn}' if tn else src; pl_ = f'closet EC-{p.loc} at {p.room}' if p.get('loc') else p.room
    t(x+W-1.5, y-3.2, f'{v}, 3 phase, 4 wire, {p.bus} A bus, main {p.main} A', 7, va='center', ha='right'); t(x+1.5, y-7.9, f'{CN[p.cls]}. In {pl_}, from {src}'+(' or '+other(p) if other(p) else ''), 7, va='center'); t(x+W-1.5, y-7.9, f'Fault {p.isc:.1f} kA, breakers {p.aic} kA. Drop to here {p.vdf:.1f} %', 7, va='center', ha='right'); y0 = y; y -= 10.5
    by = {}
    for c in p.circuits:
        for i, n in enumerate(c.pole): by[n] = (c, i)
    def head(X, rev):
        q = X
        for n, w in (PCOL if not rev else PCOL[::-1]): t(q+w/2, y-row/2, n, 7, w='bold', ha='center', va='center'); q += w
    hw = sum(c[1] for c in PCOL); head(x, False); head(x+W-hw, True); t(x+W/2, y-row/2, 'Ph', 7, w='bold', ha='center', va='center'); y -= row; s.p.plot([x, x+W], [y, y], c=INK, lw=.7)
    for k in range(p.poles//2):
        for side_, n in ((0, 2*k+1), (1, 2*k+2)):
            c, i = by.get(n, (None, 0)); vals = [str(n)]+(['' if n > p.used*1.25 else 'Spare' if n <= p.poles else '', '', '', ''] if c is None else [clip(c.desc, PCOL[1][1], 7) if i == 0 else '', f'{c.va/1000/c.ph:.2f}', f'{c.brk}/{c.ph}' if i == 0 else '', wire_(c) if i == 0 else ''])
            q = x if side_ == 0 else x+W
            for (nm, w), v_ in zip(PCOL, vals):
                a = q if side_ == 0 else q-w; al = 'left' if nm == 'Load' else 'center'; f_ = 7; v_ and t(a+(.8 if al == 'left' else w/2), y-row/2, v_, f_, ha=al, va='center', c=INK if c is not None or nm == 'No' else '#8a959f'); q += w if side_ == 0 else -w
        t(x+W/2, y-row/2, 'ABC'[k % 3], 7, ha='center', va='center', c=SOFT); y -= row; s.p.plot([x, x+W], [y, y], c='#c9d1d8', lw=.3)
    if tapped(p):
        bt = f"Tap boxes on the busway {bd.tag}, {bd.frame} A" if bd else 'Tap boxes on the busway'; r_(x, y-row, W, row, fc='#e6eaee', ec='none'); t(x+1.5, y-row/2, bt+': tap, load, kVA, breaker, wire of the drop', 7, w='bold', va='center'); y -= row; tp = tapped(p)
        for k, c in enumerate(tp): X = x+(k % 2)*W/2; yy = y-row*(k//2+.5); t(X+3.4, yy, str(c.no), 7, ha='center', va='center'); t(X+7, yy, clip(c.desc, 40, 7), 7, va='center'); [t(X+q, yy, m, 7, ha='center', va='center') for q, m in ((52, f'{c.va/1000:.1f}'), (62, f'{c.brk}/{c.ph}'), (74, wire_(c)))]
        y -= row*math.ceil(len(tp)/2)
    d = p.dm; t(x+1.5, y-2.1, f"Connected {sum(c.kw for c in p.circuits if c.kind != 'alt'):.1f} kW. Demand {p.kva:.1f} kVA, {p.amps:.0f} A. Phases {p.phase[0]/1000:.1f} / {p.phase[1]/1000:.1f} / {p.phase[2]/1000:.1f} kVA, worst {100*p.unbal:.0f} % from the mean", 7, va='center'); sp = p.poles-p.used; t(x+1.5, y-5.9, f'Spare poles {sp} of {p.poles} ({100*sp/p.poles:.0f} %). After the loss of the other side {p.full:.0f} kVA' if p.kind == 'HB' else f'Spare poles {sp} of {p.poles} ({100*sp/p.poles:.0f} %)', 7, va='center'); yb = y-8; r_(x, yb, W, y0-yb, lw=.8); q = x
    y += row*(1+math.ceil(len(tapped(p))/2)) if tapped(p) else 0
    for n, w in PCOL: q += w; s.p.plot([q, q], [y0-10.5, y], c='#8a959f', lw=.3); s.p.plot([2*x+W-q]*2, [y0-10.5, y], c='#8a959f', lw=.3)
    return y0-yb
CN = {1: 'Life safety and data', 2: 'Critical', 3: 'Essential and normal', 4: 'Normal'}
def wire_(c): return ('' if c.n == 1 else f'{c.n}x')+c.wire
def other(p):
    if p.kind in ('CB', 'LM'): return p.parent[:-1]+'BA'['AB'.index(p.parent[-1])]
    if p.kind == 'AX': return f'EPU-{p.side}'
    if p.kind in ('UB', 'LS') and p.parent.startswith('UO'): return None
    if p.kind == 'HB': return f"{p.tag[:-1]}{'BA'['AB'.index(p.tag[-1])]} (tie)"
def panel_sheets():
    """panels in the order of the decks, put into 4 columns"""
    M = model(); ks = ['HB', 'CB', 'LM', 'AX', 'UB', 'LS', 'DB', 'DC', 'DU', 'HL', 'DL']; P_ = sorted(M['Q'].values(), key=lambda p: (-p.z, p.code, p.get('loc') or '', ks.index(p.kind), p.tag)); out = []; cur = [[]]; h = 0
    for p in P_:
        ph = panel_h(p)+5
        if h+ph > 550: cur.append([]); h = 0
        if len(cur) > 4: out.append(cur[:4]); cur = [cur[4]]
        cur[-1].append(p); h += ph
    out.append(cur); return out
def panel_sheet(no, i, cols, pdf):
    ps = [p for c in cols for p in c]; s = Sheet(no, 'Panel schedules', 'No scale', f'{ps[0].tag} to {ps[-1].tag}, {i-620} of {len(panel_sheets())}', where=[(Z(q), room(q).fp) for q in sorted({p.room for p in ps})]); x = 15
    for c in cols:
        y = 574
        for p in c: y -= panel_table(s, x, y, p)+5
        x += PW+5
    s.notes(['#How to read', 'kVA per pole. A: breaker rating / poles. Wire: copper, 75 °C, AWG or kcmil; every circuit has its own neutral and a bonding wire. 2x means two in parallel.', 'Wire sizes hold the voltage drop at 3 % at most in the branch circuit and trip the breaker at once on a fault at the far end.', 'Dotted names end where the column ends. The full text is in schedules/E_circuits.csv.', '#Board names', 'HB 480 V deck switchboard, sides A and B. CB critical. UB and LS: on the UPS; LS is life safety only.', 'DB, DC, DU: 208Y/120 V, behind a transformer TX.', 'With a number at the end: a board in a closet EC of the corridor wall, for the rooms round it. HL and DL normal, CB and DC with C, UB and DU with U.', 'Tap boxes have numbers from 301. They hang on the busway BD and need no poles.', 'Code after the type: deck, R for the reactor housing, D to G for boards out on the ring.', '#Class', '1 life safety: 90 min battery. 2 critical: back in 10 s. 3 essential: back in 60 s. 4 normal: can be shed.', '#Spare', f'At least {100*B.SPARE:.0f} % above the poles in use.']); s.save(pdf)
