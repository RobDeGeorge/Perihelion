"""A-3xx: the corridor and its void (all trades work from these), corridor elevations, sections through the ship."""
import functools, hashlib, json, os, tempfile, shapely
import arch_data as A, arch_plan as P, basis as B; from sheet import *; from arch_plan import adim, Tags, tbox, width
L_ = {**B.LANES, **{k: (*B.LANES[k][:2], *B.LAYER[k]) for k in ('supply', 'ret')}}; LY = B.LAYER; NARROW = .45; RULES = 'cad/COORDINATION.md'          # the two mains at the heights of the coordination rules; half width of the supply main at a return branch
LC = dict(supply=('#bfe0f2', '#2b7bab', 'Supply air main'), ret=('#cfe6cf', '#4b8a4f', 'Return air main'), wet=('#c5d3ee', '#3b5ba5', 'Water, drains, sprinkler main'), power=('#f7cfc4', '#c0452a', 'Power trays, sides A and B'), data=('#f6e3a8', '#a87c00', 'Data and controls tray'), lights=('#fdf6d8', '#b9a24a', 'Lights, sprinklers, detectors, ceiling'))
HW = 1.30                                               # half the corridor width
def check_lanes():
    """[(lane, lane, overlap)] of lanes that share space; and the least gap between neighbours one above the other"""
    k = list(L_); bad = []; gap = []
    for i, a in enumerate(k):
        for b in k[i+1:]:
            p, q = L_[a], L_[b]; du = min(p[1], q[1])-max(p[0], q[0]); dz = min(p[3], q[3])-max(p[2], q[2])
            if du > 1e-6 and dz > 1e-6: bad.append((a, b))
            if du > 1e-6: gap.append((round(-dz, 3), a, b))
    return bad, sorted(gap)
assert not check_lanes()[0], 'lanes overlap'
assert max(v[3] for v in L_.values()) <= B.VOID_HALL[1]+1e-9 and min(v[2] for v in L_.values()) >= B.HALL_H-1e-9
def branch_clash():
    """checks the ways into a room after the coordination rules: list of what still touches (empty = clear)"""
    out = []; hit = lambda a, b: min(a[1], b[1])-max(a[0], b[0]) > 1e-6
    for k in ('wet', 'power', 'data'):
        if hit(LY['duct'], L_[k][2:]): out.append(f'duct branch and {k} lane')
        if hit(LY['top'], L_[k][2:]): out.append(f'top layer and {k} lane')
        if hit(B.SHOE, tuple(sorted(abs(u) for u in L_[k][:2]))): out.append(f'shoe and {k} lane')
    if hit(LY['top'], LY['duct']) or hit(LY['top'], LY['supply']): out.append('top layer and ducts')
    if B.SHOE[0] < NARROW or B.SHOE[1] > L_['ret'][1]+1e-9: out.append('shoe and supply main')
    if LY['top'][1] > PITCH-SLAB: out.append('top layer and slab')
    return out
def slot_clash():
    """services whose centres stand closer than their widest size at the corridor wall, in the duct layer"""
    W = dict(supply=.6, ret=.6, exhaust=.3); q = [(B.SLOT['supply'], W['supply']), (B.SLOT['return'], W['ret']), (B.SLOT['exhaust'], W['exhaust'])]; q.sort(); return [round(b[0]-a[0]-(a[1]+b[1])/2, 3) for a, b in zip(q, q[1:])]
def wall_layers(ax, x0, side, z0, z1):
    """wall W2 drawn layer by layer from the corridor face at x0; side = +1 when the wall lies to the right"""
    x = x0
    for n, mm, rho, k in A.WALLS['W2']['layers']: w = mm/1000*side; c = '#e8d9b8' if 'wool' in n else '#39444e' if 'plate' in n else '#c9ced3' if 'panel' in n.lower() else 'w'; draw(ax, box(min(x, x+w), z0, max(x, x+w), z1), c, INK, .13, 3); x += w
def shell(ax, x0, x1, z0=0, slab=True):
    F = B.FINISH
    for z in (0, PITCH):
        draw(ax, box(x0, z-F, x1, z), '#8d7a55', INK, .13, 3); draw(ax, box(x0, z-SLAB, x1, z-SLAB+.015), '#c9ced3', INK, .1, 3); draw(ax, box(x0, z-F-.012, x1, z-F), '#39444e', INK, .1, 3); draw(ax, box(x0, z-SLAB+.015, x1, z-F-.012), '#eceff1', INK, .13, 2.9)
        for x in np.arange(math.ceil(x0/.533)*.533, x1, .533): draw(ax, box(x-.005, z-F-.112, x+.005, z-F-.012), '#39444e', 'none', 0, 3)
def person(ax, x, h=1.75, c='#aab4bc'):
    k = h/1.75; draw(ax, Point(x, 1.63*k).buffer(.11*k), c, 'none', 0, 2.5); draw(ax, Polygon([(x-.22*k, 1.45*k), (x+.22*k, 1.45*k), (x+.25*k, .85*k), (x+.13*k, .85*k), (x+.12*k, 0), (x+.02*k, 0), (x, .75*k), (x-.02*k, 0), (x-.12*k, 0), (x-.13*k, .85*k), (x-.25*k, .85*k)]), c, 'none', 0, 2.5)
def lanes(ax, fill=True, skip=()):
    for k, (u0, u1, z0, z1) in L_.items():
        if k in skip: continue
        f, e, _ = LC[k]; draw(ax, box(u0, z0, u1, z1), f if fill else 'none', e, .25, 4, ls=(0, (5, 2)))
def ceiling(ax):
    """tiles 0.60 on both sides of a strip 0.10 wide in the middle that takes lights, heads and detectors; edges 0.05; 20 thick, hung below the light zone"""
    for u in (-1.25, -.65, .05, .65): draw(ax, box(u+.004, 2.60, u+.596, 2.62), '#8b959d', INK, .1, 5)
    for u in (-HW, 1.25): draw(ax, box(u, 2.60, u+.05, 2.62), '#59656f', INK, .1, 5)
def corridor_section(no, pdf):
    s = Sheet(no, 'Corridor section', 20, 'Every corridor 2.60 wide. The key drawing for all trades', where=(60, DK[60].hall)); RW = 1.35; ox = -HW-.3-RW; w = 2*(HW+.3+RW); cl = branch_clash()
    for i, (x, nm) in enumerate(((22, 'A  Where pipes and cables enter a room'), (346, 'B  Where ducts enter a room'))):
        ax = s.view(x+30, 250, w*50, 4.6*50, ox, -.35, 20); s.t(x+30, 250+4.72*50, nm, 11, w='bold'); shell(ax, ox, -ox); R0 = HW+.3; R1 = R0+RW
        for sd in (-1, 1): wall_layers(ax, sd*HW, sd, 0, PITCH-SLAB); a, b = sorted((sd*R0, sd*R1)); draw(ax, box(a, ROOM_H, b, ROOM_H+.02), '#8b959d', INK, .1, 4); label(ax, (a+b)/2, 1.2, 'Room', 3.2, SOFT)
        ceiling(ax); lanes(ax, skip=() if i == 0 else ('supply',)); person(ax, -.55); [draw(ax, box(sd*HW-(.07 if sd > 0 else 0), .92, sd*HW+(.07 if sd < 0 else 0), .96), '#7a5a12', INK, .1, 5) for sd in (1, -1)]; [draw(ax, box(sd*HW-(.012 if sd > 0 else 0), 0, sd*HW+(.012 if sd < 0 else 0), .10), '#39444e', 'none', 0, 5) for sd in (1, -1)]
        for k, t in (('supply', 'Supply'), ('ret', 'Return'), ('wet', 'Wet'), ('power', 'Power'), ('data', 'Data')): u0, u1, z0, z1 = L_[k]; label(ax, (u0+u1)/2 if not (i == 0 and k in ('wet', 'power', 'data')) else (u0+u1)/2+(.13 if u0 < 0 else -.12), (z0+z1)/2, t, 2.2, LC[k][1], z=12) if k != 'supply' or i == 0 else None
        draw(ax, box(-.05, 2.60, .05, 2.70), '#ffe9a3', '#8a6d00', .13, 5); a, b = LY['top']; c, d = LY['duct']; IN = (ROOM_H+.03, d); dash = (0, (4, 2)); [line(ax, [(sd*R0, z), (sd*R1, z)], SOFT, .13, 4.4, dash) for sd in (1, -1) for z in (a, IN[0], d)]
        if i == 0:
            adim(ax, (-HW, 0), (HW, 0), -13, 8, '2.60'); adim(ax, (HW, 0), (HW+.3, 0), -13, 7, '0.30'); adim(ax, (-HW-.3, 0), (-HW, 0), -13, 7, '0.30')
            x9 = ox; [adim(ax, (x9, a_), (x9, b_), 7, 7) for a_, b_ in ((-SLAB, 0), (0, B.HALL_H), (B.HALL_H, PITCH-SLAB), (PITCH-SLAB, PITCH))]; adim(ax, (x9, 0), (x9, PITCH), 17, 8); adim(ax, (-ox, 0), (-ox, ROOM_H), -7, 7); adim(ax, (-ox, ROOM_H), (-ox, PITCH-SLAB), -7, 7)
            leader(ax, (HW-.03, .94), (HW-.55, 1.25), 'Handrail 0.94, both sides', 1.9, ha='center'); leader(ax, (0, 2.6), (.37, 2.42), 'Lift-out ceiling, 4 x 0.60, light strip 0.10 in the middle', 1.9, ha='center')
            u = -1.14; w_ = .045; draw(ax, unary_union([box(u-w_, 3.10, u+w_, b), box(-R1, a, u+w_, b)]), '#8fa8dd', LC['wet'][1], .25, 5.2); label(ax, -R0-.65, (a+b)/2-.12, f'Pipe in the top layer, {a:.2f} to {b:.3f}', 1.8, LC['wet'][1], z=11)
            u = 1.18; w_ = .03; draw(ax, unary_union([box(u-w_, 3.24, u+w_, b), box(u-w_, a, R1, b)]), '#efa591', LC['power'][1], .25, 5.2); label(ax, R0+.65, (a+b)/2-.12, 'Cables in the top layer', 1.8, LC['power'][1], z=11)
            leader(ax, (-1.14, 3.45), (-.52, 2.24), 'Rises inside its own lane, then crosses over the duct layer', 1.9, LC['wet'][1], ha='center')
        else:
            z0, z1 = LY['supply']; draw(ax, box(-NARROW, z0, NARROW, z1), LC['supply'][0], LC['supply'][1], .25, 4.5, ls=(0, (5, 2))); draw(ax, unary_union([box(NARROW, c, R0, d), box(R0-.001, IN[0], R1, d)]), '#9fcfe9', LC['supply'][1], .25, 4.6); label(ax, 0, (z0+z1)/2, 'Supply, 0.90 wide here', 1.9, LC['supply'][1], z=11); label(ax, R0+.65, (c+d)/2, f'Supply duct {IN[0]:.2f} to {d:.2f}', 1.8, LC['supply'][1], z=11)
            draw(ax, unary_union([box(-B.SHOE[1], L_['ret'][3]-.001, -B.SHOE[0], d), box(-R0, c, -B.SHOE[0], d), box(-R1, IN[0], -R0+.001, d)]), '#a5cfa7', LC['ret'][1], .25, 4.7); label(ax, -R0-.65, (c+d)/2, f'Return duct {IN[0]:.2f} to {d:.2f}', 1.8, LC['ret'][1], z=11); leader(ax, (-(B.SHOE[0]+B.SHOE[1])/2, 3.33), (-.52, 2.30), f'Shoe {B.SHOE[0]:.2f} to {B.SHOE[1]:.2f} from the centre line:\nthe return branch rises beside the supply main', 1.9, LC['ret'][1], ha='center')
            leader(ax, (-R0-.5, IN[0]), (-R0-.62, 2.75), f'In rooms ducts are at most\n{(d-IN[0])*1000:.0f} high, clear of the tiles.\nThe step is inside the wall', 1.9, LC['ret'][1], ha='center')
            leader(ax, (R0+.02, c), (R0+.7, 2.85), 'Fire damper and sleeve\nin the 1 h wall', 1.9, ha='center')
    bad, gap = check_lanes(); rows = [[LC[k][2], f'{u0:+.2f}', f'{u1:+.2f}', f'{z0:.2f}', f'{z1:.2f}', f'{(u1-u0)*1000:.0f} x {(z1-z0)*1000:.0f}'] for k, (u0, u1, z0, z1) in L_.items()]; s.table(56, 214, [('Lane', 62, 'l'), ('u from', 18, 'r'), ('u to', 18, 'r'), ('Height from', 24, 'r'), ('Height to', 22, 'r'), ('Size, mm', 28, 'r')], rows, 7.5, head='Along the corridor')
    N = {'supply': 'Supply', 'ret': 'return', 'wet': 'wet', 'power': 'power', 'data': 'data', 'lights': 'lights'}; rows = [[f'{N[b].capitalize()} and {N[a].lower()}', f'{g*1000:.0f}'] for g, a, b in gap if g < .5]; rows += [['Lanes and duct branches', f'{(LY["duct"][0]-max(L_[k][3] for k in ("wet", "power")))*1000:.0f}'], ['Duct branches and top layer', f'{(LY["top"][0]-LY["duct"][1])*1000:.0f}'], ['Top layer and slab', f'{(PITCH-SLAB-LY["top"][1])*1000:.0f}']]; s.table(250, 214, [('Clear between, one above the other', 62, 'l'), ('mm', 16, 'r')], rows, 7.5, head='Gaps')
    LR = {**LY, 'room': (ROOM_H+.03, LY['duct'][1])}; rows = [[n, f'{LR[k][0]:.2f}', f'{LR[k][1]:.3f}'.rstrip('0'), u] for n, k, u in (('Top layer', 'top', 'Pipes, sprinkler branches, conduit, cables'), ('Duct branches', 'duct', 'Supply, return, exhaust'), ('Ducts inside a room', 'room', 'At most 150 high, rule 4'), ('Dive, where corridors cross', 'dive', 'Pipes under the ducts'))]; y_ = s.table(350, 214, [('Into the rooms', 44, 'l'), ('From', 14, 'r'), ('To', 16, 'r'), ('What', 66, 'l')], rows, 7.5, head='Across the corridor'); s.t(350, y_-9, 'Checked: '+('no layer, lane or shoe touches another.' if not cl else 'still touching: '+', '.join(cl)), 7.5, c=INK if not cl else '#d0301c')
    y = s.notes(['#How to read', 'u is the distance from the centre line of the corridor, looking towards the bow (or to port in corridors that run across). + is starboard, or forward.', 'Heights are above the finished floor, which is the top of the field plate.', '#Rules', f'This sheet shows the coordination rules of {RULES}, issue of 30 December. They go before the older heights. Ceilings did not change.', '1. A pipe or cable rises inside its own lane to the top layer and crosses above all ducts.', '2. A return branch rises beside the supply main, in the shoe, and leaves in the duct layer. The supply main is 0.90 wide there.', '3. Every service goes through the wall at its own distance from the door: see A-302.', f'4. In a room the tiles end at {ROOM_H+.02:.2f}, so ducts are at most {(LY["duct"][1]-ROOM_H-.03)*1000:.0f} high, {ROOM_H+.03:.2f} to {LY["duct"][1]:.2f}. Larger ducts end at the wall or split.', '#Ceiling', 'Clear height 2.60. All tiles lift out without tools, so every lane can be reached from below. Nothing may be fixed to the ceiling grid but the ceiling: services hang from the slab.', '#Where corridors cross', f'Ducts go straight on. Cables rise to the top layer. Pipes go down to {LY["dive"][0]:.2f} to {LY["dive"][1]:.2f}, and no light stands in that square.', f'Slab to top layer is {(PITCH-SLAB-LY["top"][1])*1000:.0f} mm: brackets go beside the pipes, not over them, and no beam may hang below the slab in a corridor.'], size=7.8, width=62); s.key([('#e8d9b8', INK, None, 'Mineral wool in wall W2'), ('#ffe9a3', '#8a6d00', None, 'Light, position by electrical'), ('line', LC['supply'][1], (0, (5, 2)), 'Lane: largest outside size', .25), ('#8fa8dd', LC['wet'][1], None, 'Pipe on its way into a room'), ('#efa591', LC['power'][1], None, 'Cables on their way into a room')], y-2); s.bar(36, 22, 20); s.save(pdf)
def void_section(no, pdf):
    s = Sheet(no, 'Corridor void, lanes', 5, 'Enlarged from A-301, with every coordinate', where=(60, DK[60].hall)); ox, oy = -1.61, 2.32; ax = s.view(34, 160, 644, 1.72*200, ox, oy, 5); T = PITCH-SLAB; draw(ax, box(ox, T, -ox, T+.02), '#39444e', INK, .15, 3); draw(ax, box(ox, T+.02, -ox, T+.12), '#eceff1', 'none', 0, 2.9); label(ax, 0, T+.075, 'Slab, underside 3.70', 2.6, SOFT)
    for sd in (-1, 1): wall_layers(ax, sd*HW, sd, 2.45, T)
    ceiling(ax); lanes(ax)
    for k, (u0, u1, z0, z1) in L_.items():
        c_ = LC[k][1]; m = f'{(u1-u0)*1000:.0f} x {(z1-z0)*1000:.0f}'
        if k == 'lights': label(ax, -.95, 2.715, 'Lights and ceiling zone', 2.6, c_)
        elif k in ('supply', 'ret'): label(ax, 0, (z0+z1)/2+.03, LC[k][2], 3.2, c_); label(ax, 0, (z0+z1)/2-.045, m, 2.4, c_)
        else: x = (u0+u1)/2+(.05 if u0 < 0 else -.05); label(ax, x, (z0+z1)/2+.03, dict(wet='Pipes', power='Power', data='Data')[k], 3.2, c_); label(ax, x, (z0+z1)/2-(.045 if k == 'wet' else .035), m, 2.4, c_)
    a, b = LY['top']; c, d = LY['duct']; R0 = HW+.3
    for sd in (1, -1): x0, x1 = sorted((sd*.67, sd*(-ox))); draw(ax, box(x0, a, x1, b), '#eef0f6', '#5d6a86', .25, 4, ls=(0, (2, 1.5))); draw(ax, box(x0, c, x1, d), '#eef6fa', '#2b7bab', .25, 4, ls=(0, (2, 1.5))); label(ax, sd*.985, (a+b)/2, 'Top layer: pipes, cables', 2.2, '#5d6a86'); label(ax, sd*.985, (c+d)/2, 'Duct branches', 2.4, '#2b7bab')
    for sd in (1, -1): x0, x1 = sorted((sd*B.SHOE[0], sd*B.SHOE[1])); draw(ax, box(x0, L_['ret'][3], x1, d), 'none', '#0f7a4a', .35, 6, ls=(0, (4, 2)))
    leader(ax, (-.56, 3.30), (-.40, 3.34), 'Shoe', 2.2, '#0f7a4a', ha='left')
    for x, zz, off in ((-R0-.01, [2.60, 2.80, 2.86, 3.34, 3.38, 3.58, 3.70], 5), (R0+.01, [2.60, 2.80, 2.86, 3.04, 3.12, 3.34, 3.38, 3.58, 3.70], -5)): [adim(ax, (x, p), (x, q), off, 7, f'{(q-p)*1000:.0f}') for p, q in zip(zz, zz[1:]) if q-p > .07]
    Z = [2.60, 2.80, *L_['ret'][2:], *LY['supply'], T]; [adim(ax, (.30, p), (.30, q), .001, 7, f'{(q-p)*1000:.0f}') for p, q in zip(Z, Z[1:])]
    U = [-1.30, -1.28, -.70, -.65, .65, .70, 1.28, 1.30]; y0 = 2.44; [adim(ax, (a_, y0), (b_, y0), -6, 7, f'{(b_-a_)*1000:.0f}') for a_, b_ in zip(U, U[1:])]; adim(ax, (-HW, y0), (HW, y0), -15, 9, '2600'); adim(ax, (-HW-.3, y0), (-HW, y0), -15, 8, '300'); adim(ax, (HW, y0), (HW+.3, y0), -15, 8, '300')
    ax.plot([0, 0], [2.40, 3.80], c='#b0392b', lw=.5, ls=(0, (14, 4, 3, 4)), zorder=8); label(ax, 0, 2.50, 'u = 0', 2.6, '#b0392b'); draw(ax, box(-.05, 2.60, .05, 2.70), '#ffe9a3', '#8a6d00', .13, 9); leader(ax, (.05, 2.66), (.12, 2.72), 'Light in the strip 0.10', 2.2, '#8a6d00', ha='left')
    rows = [[k, f'{v[0]*1000:+.0f}', f'{v[1]*1000:+.0f}', f'{v[2]*1000:.0f}', f'{v[3]*1000:.0f}'] for k, v in L_.items()]+[[f'LAYER {k}', '', '', f'{v[0]*1000:.0f}', f'{v[1]*1000:.0f}'] for k, v in LY.items() if k not in L_]+[['SHOE', f'{B.SHOE[0]*1000:.0f}', f'{B.SHOE[1]*1000:.0f}', f'{L_["ret"][3]*1000:.0f}', f'{d*1000:.0f}']]; s.table(34, 132, [('Name in basis.py', 40, 'l'), ('u from, mm', 24, 'r'), ('u to, mm', 22, 'r'), ('z from, mm', 24, 'r'), ('z to, mm', 22, 'r')], rows, 7.4)
    S_ = sorted(B.SLOT.items(), key=lambda q: q[1]); s.t(190, 131, 'Where each service goes through the corridor wall: metres from the middle of the door, seen from the corridor', 8.5, w='bold'); WD = dict(supply=.6, exhaust=.3); WD['return'] = .6
    ax = s.view(190, 40, 480, 78, -1.2, 3.30, 5); draw(ax, box(-1.15, 3.32, 1.15, T), '#f4f5f6', INK, .18, 1); line(ax, [(0, 3.31), (0, 3.70)], '#b0392b', .25, 8, (0, (14, 4, 3, 4)))
    for n, u in S_:
        if n in WD: draw(ax, box(u-WD[n]/2, c, u+WD[n]/2, d), dict(supply='#bfe0f2', exhaust='#ead9ee')[n] if n != 'return' else '#cfe6cf', '#2b7bab', .25, 4); label(ax, u, (c+d)/2, n.capitalize()+f'\n{u:+.2f}', 2.6, INK)
    top = [(n, u) for n, u in S_ if n not in WD]; [draw(ax, box(u-.03, a, u+.03, b), '#c5d3ee' if n not in ('power a', 'power b', 'data', 'controls', 'gas') else '#f7cfc4' if 'power' in n else '#f6e3a8', INK, .2, 5) for n, u in top]
    SH = {'chw flow': 'CHWS', 'chw return': 'CHWR', 'hhw flow': 'HHWS', 'hhw return': 'HHWR', 'sprinkler': 'SPR', 'cw': 'CW', 'hw': 'HW', 'hwr': 'HWR', 'drain': 'DR', 'gas': 'GAS', 'power a': 'P-A', 'power b': 'P-B', 'data': 'DATA', 'controls': 'BAS'}
    for i, (n, u) in enumerate(top): ax.text(u, T+.008+(.022 if i % 2 else 0), f'{SH[n]} {u:+.2f}', fontsize=5.8, ha='center', va='bottom', color=INK, zorder=9, clip_on=False)
    s.notes(['#Layers and lanes', f'Heights after {RULES}. The rectangles are the largest outside size with insulation. Nothing may leave its lane or layer except as the rules say.', f'Mains at most 1300 wide, supply {(LY["supply"][1]-LY["supply"][0])*1000:.0f} and return {(LY["ret"][1]-LY["ret"][0])*1000:.0f} high. The supply main is at most 900 wide where a return branch leaves in the shoe beside it.', f'Top layer: outside size at most {(b-a)*1000:.0f}. Larger pipes into plant and riser rooms get their own drawn route.', f'Wet lane: drains lowest, because they fall. The lane is {1000*(L_["wet"][3]-L_["wet"][2]):.0f} high, so a drain of 110 outside at a slope of {100*B.DRAIN_SLOPE["large"]:.0f}% can run at most {(L_["wet"][3]-L_["wet"][2]-.11)/B.DRAIN_SLOPE["large"]:.0f} m before it leaves the lane, with the other pipes beside it.', f'Power over data: {1000*(L_["power"][2]-L_["data"][3]):.0f} mm apart with an earthed steel divider. Side A and side B stay 300 mm apart sideways, so each tray can be at most {(1000*(L_["power"][1]-L_["power"][0])-300)/2:.0f} mm wide.', '#Slots', 'If the wall is too short on one side of the door, all slots of that room are mirrored. '+f'Clear between duct branches side by side: {", ".join(f"{v*1000:.0f}" for v in slot_clash())} mm at their widest.', 'CHWS, CHWR chilled water flow and return. HHWS, HHWR heating water. SPR sprinkler. CW, HW, HWR cold, hot and circulating water. DR drain. P-A, P-B power sides. BAS controls.', '#Ceiling', 'As on A-301 and A-701: four tiles of 600, a strip of 100 in the middle for lights, heads and detectors, and an edge of 50 on both sides. Rods from the slab stand between the lanes at u = -0.675 and +0.675.'], size=7.8, width=62); s.bar(36, 22, 5); s.save(pdf)
def elevation(no, pdf):
    """both walls of a straight piece of the starboard corridor of deck 8, unrolled"""
    z = 60; d = DK[z]; p = d.paths[0][0]; a, b = np.array(p[0]), np.array(p[1]); t = (b-a)/np.linalg.norm(b-a); n = np.array((-t[1], t[0])); k0, k1 = 8., 38.; sc = 50; s = Sheet(no, 'Corridor elevations', sc, 'Deck 8, starboard corridor, 30 m', where=(z, LineString([a+t*k0, a+t*k1]).buffer(1.3, cap_style=2)))
    for i, (sd, nm) in enumerate(((1, 'Inner wall, seen from the corridor'), (-1, 'Outer wall, seen from the corridor'))):
        ax = s.view(50, 345-i*215, (k1-k0)*20, 4.4*20, k0, -.4, sc); X = (lambda u: u) if sd > 0 else (lambda u: k0+k1-u); s.t(50, 345-i*215+4.75*20, nm+('. Bow to the right' if sd > 0 else '. Bow to the left'), 11, w='bold'); draw(ax, box(k0, 0, k1, B.HALL_H), '#eef1f3', INK, .35, 1); draw(ax, box(k0, B.HALL_H, k1, PITCH-SLAB), '#f8f9fa', INK, .18, 1); draw(ax, box(k0, -SLAB, k1, 0), '#cfd5da', INK, .25, 1); draw(ax, box(k0, PITCH-SLAB, k1, PITCH), '#cfd5da', INK, .25, 1); label(ax, k0+3.2, 3.2, 'Void, services in their lanes, see A-301', 2.4, SOFT); T = Tags(ax)
        for u in np.arange(math.ceil(k0/1.2)*1.2, k1, 1.2): line(ax, [(X(u), .1), (X(u), B.HALL_H)], '#b8c2ca', .13, 1.5)
        draw(ax, box(k0, 0, k1, .1), '#59656f', 'none', 0, 2); D = []; cut = []
        for e in A.doors(z):
            q = e['q']; v = np.array(q['p'])-a; u, o = v @ t, v @ n
            if abs(o-sd*1.3) < .15 and k0+.4 < u < k1-.4: D.append((X(u), e))
        for h in polys(d.hall)[0].interiors if sd > 0 else []: pass
        side = [q for q in np.arange(k0, k1, .05) if d.hall.contains(Point(a+t*q+n*sd*1.6))]                        # openings of crossing corridors
        if side:
            g = [side[0]]; seg = []
            for q in side[1:]+[1e9]:
                if q-g[-1] > .1: seg.append((g[0], g[-1])); g = [q]
                else: g.append(q)
            for u0, u1 in seg: x0, x1 = sorted((X(u0), X(u1))); draw(ax, box(x0, 0, x1, B.HALL_H), HALLC, INK, .25, 3); label(ax, (x0+x1)/2, 1.4, 'Cross corridor', 2.4); cut.append((x0, x1))
        for x, e in D: w = e['w']/2; draw(ax, box(x-w-.16, 0, x+w+.16, DOOR_H+.16), '#59656f', INK, .18, 4); draw(ax, box(x-w, 0, x+w, DOOR_H), 'w', '#c0392b', .3, 4.1); label(ax, x, 1.55, e['tag'], 1.9, '#8a2b1c', box_=False); label(ax, x, 1.25, '\n'.join([e['room'].id, *P.wrap(e['room'].type)]) if e['room'] else e['to'], 1.8, box_=False, va='top'); draw(ax, box(x+w+.28, 1.05, x+w+.40, 1.25), '#2f8fd0', INK, .1, 5); cut.append((x-w-.45, x+w+.45))
        cut = sorted(cut); x = k0
        for c0, c1 in cut+[(k1, k1)]: c0-x > .3 and draw(ax, box(x+.06, .92, c0-.06, .96), '#7a5a12', INK, .1, 3); x = max(x, c1)
        xs = [k0, *[v for x, e in sorted(D, key=lambda q: q[0]) for v in (x-e['w']/2, x+e['w']/2)], k1]; [adim(ax, (p_, -SLAB), (q_, -SLAB), -6, 6.5) for p_, q_ in zip(xs, xs[1:]) if q_-p_ > .05]; adim(ax, (k0, 0), (k0, B.HALL_H), 6, 7); adim(ax, (k0, B.HALL_H), (k0, PITCH-SLAB), 6, 7); adim(ax, (k1, 0), (k1, DOOR_H), -6, 7); adim(ax, (k1, DOOR_H), (k1, B.HALL_H), -6, 7)
    s.key([('#59656f', INK, None, 'Door frame 160 wide, base 100 high'), ('w', '#c0392b', None, 'Sliding door 1.10 x 2.15'), ('#2f8fd0', INK, None, 'Door button, centre 1.15'), ('#7a5a12', INK, None, 'Handrail 0.94, both sides'), ('line', '#b8c2ca', '-', 'Panel joints at 1.20')], s.notes(['#Corridor walls', f"Wall W2, {A.hours(1.)} fire rating, from slab to slab. Panels 1.20 wide in the finish of the schedule A-606.", 'The handrail runs past everything except doors: at full thrust a person feels the floor slope by '+f'{math.degrees(math.atan(B.THRUST/B.GRAVITY)):.1f} degrees.', f"Door leaves in walls W2 slide into a pocket in the services space on the room side. Doors to stairs, risers, electrical rooms and shelters (W3, W4) have no pocket: their leaf hangs on a surface track inside. How each door is hung: schedule A-603.", '#Signs', 'Room number and name on the door at eye height, floor number at every stair, way-out signs under the ceiling at most 30 m apart.'], size=8, width=60)-3); s.bar(36, 22, sc); s.save(pdf)
@functools.lru_cache(None)
def level(z):
    """outline of the hull at height z, kept on disk: one cut takes over a second"""
    p = os.path.join(tempfile.gettempdir(), 'archhull_'+hashlib.sha1(json.dumps(G.cut(2, 20.).round(2).tolist()).encode()).hexdigest()[:10]); f = f'{p}/{z:.2f}.wkb'
    if os.path.exists(f): return shapely.from_wkb(open(f, 'rb').read())
    try: g = G.hull(round(z-1.7, 3))
    except Exception: g = Polygon()
    os.makedirs(p, exist_ok=True); open(f+str(os.getpid()), 'wb').write(shapely.to_wkb(g)); os.replace(f+str(os.getpid()), f); return g
def profile(y, z0, z1, st=1., along=False):
    """inside of the hull in the plane y = const, stacked from level cuts, because the shell has many openings in a vertical cut"""
    out = []; ln = LineString([(y, -600), (y, 600)] if along else [(-600, y), (600, y)])
    zz = list(np.arange(z0, z1+st, st)); k = int(along); strip = lambda g: unary_union([box(q.bounds[k], 0, q.bounds[2+k], 1) for q in getattr(g, 'geoms', [g]) if not q.is_empty and q.length > .3] or [Polygon()]); gs = [strip(level(round(float(z), 2)).intersection(ln)) for z in zz]; new = []
    for i, z in enumerate(zz):                        # a level cut can miss when it hits the edge of a plate: then take what the cuts below and above have in common
        g = gs[i]; dn, up = (max(q, key=lambda v: v.area) if q else Polygon() for q in (gs[max(i-3, 0):i], gs[i+1:i+4]))
        if g.area < .95*min(dn.area, up.area): g = g.union(dn.intersection(up))
        new.append(g)
    for z, g in zip(zz, new):
        for q in getattr(g, 'geoms', [g]):
            if not q.is_empty and q.area > .3: out.append(box(q.bounds[0], z-st/2, q.bounds[2], z+st/2))
    return unary_union(out).buffer(1.1, join_style=2).buffer(-1.1, join_style=2) if out else Polygon()          # closes slits of one or two level cuts
def garden_cut(ax, y, along):
    import arch_garden as Q; d = Q.D; lim = (Q.YA, Q.YB) if not along else (-Q.X, Q.X)
    if not lim[0] < y < lim[1]: return
    u = Q.gy if along else Q.gx; zg = [d['raw'](y, v) if along else d['raw'](v, y) for v in u]; b_ = A.POND.bounds; k_ = 0 if along else 1; p_ = (b_[1-k_], b_[3-k_]) if b_[k_] < y < b_[2+k_] else (None, None); st, so = Q.ground(u, zg, *p_); draw(ax, box(u[0], 0, u[-1], Q.C), '#f4f8ee', INK, .3, 2.2); draw(ax, so, '#c9b394', INK, .15, 2.35); draw(ax, st, '#59656f', 'none', 0, 4.35)
    if p_[0] is not None: draw(ax, so.intersection(box(p_[0], Q.low(), p_[1], .5)), '#c9b394', INK, .1, 4.35); draw(ax, box(p_[0], Q.low(), p_[1], Q.D['W0']).difference(so), Q.WATERC, '#3d86ad', .1, 4.36); leader(ax, (sum(p_)/2, -.4), (sum(p_)/2+6, 6), 'Pond', 2.)
    label(ax, (u[0]+u[-1])/2, 16, f'Garden, {Q.C:.0f} high', 2.4)
def cross(no, title, y, zs, x0, x1, z0, z1, sc, sub, along, pdf):
    """cut across the ship at y, looking to the bow. along: cut along the ship at x = y, looking to port, bow on the right"""
    zs = [z for z in zs if DK[z].plate.intersects(LineString([(y, x0), (y, x1)] if along else [(x0, y), (x1, y)]))]; i0, i1 = (1, 3) if along else (0, 2); s = Sheet(no, title, sc, sub, where=('line', (y, x0), (y, x1)) if along else ('line', (x0, y), (x1, y))); w, h = (x1-x0)*1000/sc, (z1-z0)*1000/sc; X0 = VX+16+(VW-16-w)/2; Y0 = VY+(VH-h)/2; ax = s.view(X0, Y0, w, h, x0, z0, sc); hl = profile(y, z0, z1, 1., along=along).intersection(box(x0, z0, x1, z1)); sg = np.array([q for q in G.cut(0 if along else 1, y) if (q[:, 0] > x0).all() and (q[:, 0] < x1).all() and (q[:, 1] > z0).all() and (q[:, 1] < z1).all()]); ax.add_collection(LineCollection(sg, colors='#8a8f94', linewidths=.5, zorder=1.3)); draw(ax, hl, '#f6f3ee', 'none', 0, 1); draw(ax, hl, 'none', '#d8d0c4', 0, 1.1, hatch='///'); ln = LineString([(y, -600), (y, 600)] if along else [(-600, y), (600, y)]); T = Tags(ax); n = 0; lost = []
    iv = lambda g: [(q.bounds[i0], q.bounds[i1]) for q in (lambda x: getattr(x, 'geoms', [x]))(g.intersection(ln)) if not q.is_empty and q.length > .02]; TODO = []
    pb = A.POND.intersection(ln); free_of_pond = lambda a, b, z: [(a, b)] if z != -4 or pb.is_empty else [(g.bounds[0], g.bounds[2]) for g in (lambda x: getattr(x, 'geoms', [x]))(LineString([(a, 0), (b, 0)]).difference(LineString([(pb.bounds[i0], 0), (pb.bounds[i1], 0)]))) if g.length > .01]
    import arch_halls as HL; SP = HL.spaces(ax, y, along, (x0, x1), z0, z1, T); along and HL.beyond(ax, y, x0, x1)
    for z in zs:
        d = DK[z]; T_ = PITCH-SLAB; up = DK.get(z+4)
        for a, b in iv(d.plate): draw(ax, box(a, z-SLAB, b, z), '#59656f', 'none', 0, 3); draw(ax, box(a, z, b, z+T_), 'w', 'none', 0, 2) if z != -60 else None; (up is None or not up.plate.covers(LineString([(y, a+.7), (y, b-.7)] if along else [(a+.7, y), (b-.7, y)]))) and z != -60 and draw(ax, box(a, z+T_, b, z+PITCH), '#59656f', 'none', 0, 2.9)
        for a, b in iv(d.hall): draw(ax, box(a, z, b, z+HALL_H), HALLC, 'none', 0, 3); [draw(ax, box(p, z+HALL_H, q_, z+T_), '#dfe9f1', '#8aa0b0', .1, 3) for p, q_ in free_of_pond(a, b, z)]
        for r in d.rooms:
            for a, b in iv(r.fp): draw(ax, box(a, z, b, z+r.h), 'w' if r.h < 5 else '#fbfaf6', '#aab2b9' if r.h < 5 else INK, .1 if r.h < 5 else .3, 2.5); [draw(ax, box(p, z+r.h, q_, z+T_), '#dfe9f1', 'none', 0, 2.6) for p, q_ in free_of_pond(a, b, z)] if r.h < T_ and A.finish_of(r)[3] != 'C3' else None; TODO.append((r, a, b, z))
        for k, g in A.walls(z).items(): [draw(ax, box(a, z, b, z+T_), P.BWALL[k], 'none', 0, 4) for a, b in iv(g)]
        for g in d.glaz: [draw(ax, box(a, z+SILL, b, z+HEAD), '#cfe8f7', GLAZ, .1, 4.2) for a, b in iv(g) if z != -60 or True]
        for q in d.doors:
            if q['poly'] is not None: [draw(ax, box(a, z, b, z+DOOR_H), 'w', '#c0392b', .13, 4.3) for a, b in iv(q['poly'])]
        s.t(X0-2, Y0+(z-z0)*1000/sc+1, f'Deck {d.no}', 6.5, ha='right', w='bold'); s.t(X0-2, Y0+(z-z0)*1000/sc-2.2, f'{z:+.2f}', 6, ha='right', c=SOFT); ax.plot([x0, x0+4*ax.mm], [z, z], c=INK, lw=.6, zorder=6)
    if 0 in zs: garden_cut(ax, y, along)
    for n_, k, bx, a, b, st in G.shafts():
        if bx.bounds[1-i0] < y < bx.bounds[3-i0]:
            lo, hi = max(a, z0), min(b+3.7, z1)
            if hi > lo:
                draw(ax, box(bx.bounds[i0], lo, bx.bounds[i1], hi), '#f3d9d0' if k == 'stair' else '#f3e3c4', INK, .18, 4.5); lab = f'Stairs {A.STAIRS[n_]}' if k == 'stair' else k.capitalize(); T.put((bx.bounds[i0]+bx.bounds[i1])/2, (lo+hi)/2, [lab], 7, 90, bg='w')
                if k == 'stair' and sc <= 200: [draw(ax, box(bx.bounds[i0], u-.16, bx.bounds[i1], u), INK, 'none', 0, 4.6) for u in np.arange(max(a, z0), min(b, z1)+.1, 2.)]
    for r, a, b, z in TODO:
        hh = min(r.h, T_)*.5
        for l, fs in (([r.id, r.type], 6.5), ([r.id, *P.wrap(r.type)], 6), ([r.id], 6)):
            g = tbox((a+b)/2, z+min(r.h/2, 1.6), l, fs, 0, ax.mm, .2)
            if g.bounds[2]-g.bounds[0] < b-a-.05 and g.bounds[3]-g.bounds[1] < min(r.h, 3.6)-.05: T.put((a+b)/2, z+(1.3 if A.low_room(r) else 1.7 if r.h < 5 else 3), l, fs, bg=None); break
        else: n += 1
    blk = unary_union([box(a, z, b, z+(8 if z == -60 else PITCH)) for z in zs for a, b in iv(unary_union([DK[z].plate, DK[z].bay_walls or Polygon()]))] or [Polygon()]); ns = HL.space_tags(ax, SP, T, blk)
    if sc <= 250:
        z = max(zs); q = sorted(iv(DK[z].plate)); xx = q[-1][1]
        ZZ = sorted(zs)+[max(zs)+PITCH]; [adim(ax, (x1, a), (x1, b), 6, 6.5) for a, b in zip(ZZ, ZZ[1:]) if b <= z1]
        lo, hi = min(zs), max(zs)+PITCH; adim(ax, (x1, lo), (x1, min(hi, z1)), 14 if False else 13, 8) if hi <= z1 else None
        for z in (min(zs), *([max(zs)] if max(zs) > 0 else [])): q = iv(DK[z].plate); q and (adim(ax, (q[0][0], z-SLAB), (q[-1][1], z-SLAB), -7, 7).set_zorder(12) if z == min(zs) else adim(ax, (q[0][0], z1), (q[-1][1], z1), -4, 7) if z1 < z+PITCH+.1 else adim(ax, (q[0][0], z+PITCH), (q[-1][1], z+PITCH), 16, 7))
    s.bar(36, 22, sc); y_ = s.key([(P.BWALL['W2'], INK, None, 'Walls, coloured by type as on the plans'), (P.V0C, INK, None, 'Closed void between rooms, not a wall'), ('#59656f', INK, None, 'Deck, 0.30 with the floor finish'), (HALLC, '#b9b39f', None, 'Corridor, 2.60 clear'), ('#dfe9f1', '#8aa0b0', None, 'Void above a ceiling'), ('#cfe8f7', GLAZ, None, 'Window or glazing in the cut'), ('#f3d9d0', INK, None, 'Stairs'), ('#f3e3c4', INK, None, 'Lift shaft'), ('#f6f3ee', '#d8d0c4', '///', 'Hull space outside the rooms: use on G-030'), *([('#fbfaf5', INK, None, 'Big hall, built in the 3D model'), ('#dbeaf4', INK, None, 'Tank: shield tank, cistern or water'), ('#ece6d8', INK, None, 'Plant space, reserved')] if SP else [])], 566)
    s.notes(['#Section', (f'Cut along the ship {abs(y):.1f} m to starboard of the centre line, looking to port: the bow is on the right.' if along else f'Cut across the ship at y = {y:+.1f} m, looking to the bow: starboard is on the right.'), f'Decks shown: {", ".join(str(DK[z].no) for z in zs)}. Floor to floor {PITCH:.2f} m, rooms {ROOM_H:.2f} m high, corridors {HALL_H:.2f} m.', *([f'{n} rooms are too narrow in this cut for a tag.'] if n else []), 'The outer line is the hull model. Structure inside it is on the structural sheets.', *(['Hatched areas between and beside the decks have no floors.'] if len(zs) > 2 else [])], y_-3, size=8, width=60); s.save(pdf)
def off_walls(along, y0, lim, reach):
    """the place for a cut near y0 where it runs least along walls"""
    def run(y):
        ln = LineString([(y, lim[0]), (y, lim[1])] if along else [(lim[0], y), (lim[1], y)]); return sum(max(0, q.length-1.5) for z in DK for g in [DK[z].wall.intersection(ln)] for q in getattr(g, 'geoms', [g]))
    return min((round(float(y), 1) for y in np.arange(y0-reach, y0+reach+.01, .2)), key=lambda y: (round(run(y)), abs(y-y0)))
def jobs():
    AFTX = off_walls(True, 17.5, (-470, -190), 8.); T = [z for z in DK if 38 < z < 90]
    return [('A-301', corridor_section, ('A-301',)), ('A-302', void_section, ('A-302',)), ('A-303', elevation, ('A-303',)),
            ('A-311', cross, ('A-311', 'Section, command tower', 198., T, -62, 62, 34, 97, 200, 'At y = +198 m, through stairs A, the lifts and the wet riser', False)),
            ('A-312', cross, ('A-312', 'Section, reactor housing', -271., [80, 76, 72, 68], -46, 46, 60, 92, 200 if False else 150, 'At y = -271 m, through stairs R, the lifts and the aft riser', False)),
            ('A-313', cross, ('A-313', 'Section, reactor housing, middle', -340., [80, 76, 72, 68], -46, 46, 60, 92, 150, 'At y = -340 m, through the plant rooms', False)),
            ('A-314', cross, ('A-314', 'Section, hangar block', 217., [-48, -52, -60], -58, 58, -76, -40, 200, 'At y = +217 m, through both bays and flight control', False)),
            ('A-315', cross, ('A-315', 'Section, whole forward body', 198., sorted(DK, reverse=True), -140, 140, -78, 110, 500, 'At y = +198 m, all decks', False)),
            ('A-318', cross, ('A-318', 'Section through the garden and pond', 238.0, sorted(DK, reverse=True), -112, 112, -78, 110, 400, 'At y = +238.0 m, the pond hangs into deck 24', False)),
            ('A-316', cross, ('A-316', 'Long section, forward body', 2.6, sorted(DK, reverse=True), 140, 430, -78, 110, 500, 'At x = 2.6 m to starboard, through stairs A to D, the garden and the hold', True)),
            ('A-317', cross, ('A-317', 'Long section, aft body', AFTX, sorted(DK, reverse=True), -470, -190, -78, 110, 500, 'At x = %.1f m to starboard, through the reactor hall and engine hall 1' % AFTX, True))]
