"""Sheet P-237: the four lines of hydrogen and oxygen outside the hull, their supports, shield, bellows and sleeves. Places and numbers from plumb_jump.py; the hull is cut from the collider of the 3D model."""
import plumb_types
from plumb_draw import *
import functools
import numpy as np
import plumb_jump as PJ
from plumb_stores import words, keys
H2_, O2_ = '#7a2fa0', '#1f6fd0'; ALU, SUP = '#9aa7b3', '#c98a00'
@functools.lru_cache(None)
def mesh():
    import trimesh; m = trimesh.load(PJ.HERE+'/../bevy_demo/assets/ships/perihelion_collider.glb', force='mesh'); v = m.vertices; return np.c_[v[:, 0], -v[:, 2], v[:, 1]][m.faces]
def cut(axis, at):
    """lines of the hull in the plane x = at (axis 0) or y = at (axis 1), in the other two coordinates"""
    T = mesh(); k = T[(T[:, :, axis].min(1) <= at) & (T[:, :, axis].max(1) >= at)]; keep = [i for i in range(3) if i != axis]; o = []
    for t in k:
        q = [a+(b-a)*(at-a[axis])/(b[axis]-a[axis]) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (a[axis]-at)*(b[axis]-at) < 0]
        if len(q) == 2: o.append((tuple(q[0][keep]), tuple(q[1][keep])))
    return o
def put(ax, segs, clip, c=INK, lw=.5, z=3):
    for a, b in segs:
        g = LineString([a, b]).intersection(clip) if math.dist(a, b) > .005 else None
        if g is not None and g.geom_type == 'LineString' and not g.is_empty: line(ax, list(g.coords), c, lw, z)
def out_sheet(pdf):
    c = PJ.calc(); O = PJ.outside(); w = PJ.OS; s = Sheet('P-237', 'Fuel cells: lines outside the hull', '1:5, 1:250, 1:500', 'Supports, shield, sleeves and bellows of the four lines on P-228', where=['line' and ('line', (76., -279.), (76., 305.))]); R_ = {t[:7]: p for _, t, d, p in PJ.pipes() if t[:3] in ('LF-', 'OF-')}; U = PJ.UNDER
    # A support
    a = s.view(28, 380, 200, 166, -.5, -.68, 5, kind='section'); s.t(28, 551, 'A  Support, every 8 m on a web of the hull, 1:5', 9.5, w='bold'); draw(a, box(-.5, 0, .5, .035), '#8d9aa4', INK, .5, 3); draw(a, box(-.01, .035, .01, .15), '#8d9aa4', INK, .5, 3); label(a, .27, .09, 'web of the hull, S-160', 2.)
    d = PJ.JACK[c.fc['H2'].dn]; di, wi = w.inner; r = d/2+w.gap
    for k in (1, -1): draw(a, box(k*.20-.006, -U-.062, k*.20+.006, 0), SUP, INK, .4, 4)
    draw(a, box(-.20, -U-.062, .20, -U-.050), SUP, INK, .4, 4); draw(a, box(-.03, -U-.05, .03, -U-.0445), '#e8e2cf', INK, .3, 5)
    draw(a, Point(0, -U).buffer(d/2).difference(Point(0, -U).buffer(d/2-w.jacket)), '#c5ccd3', INK, .5, 6); draw(a, Point(0, -U).buffer(d/2-w.jacket).difference(Point(0, -U).buffer(di/2)), '#f7f3e6', 'none', 0, 5); draw(a, Point(0, -U).buffer(di/2), H2_, INK, .4, 7)
    half = box(-1, -U-2, 1, -U).intersection(Point(0, -U).buffer(r+.003).difference(Point(0, -U).buffer(r))); draw(a, half, ALU, INK, .5, 6); [draw(a, box(min(k*r, k*.194), -U-.003, max(k*r, k*.194), -U), ALU, INK, .4, 6) for k in (1, -1)]
    leader(a, (.030, -U+.03), (.27, -.10), f'steel jacket {d*1000:.0f} x {w.jacket*1000:.0f},\nvacuum and foil inside', 2., INK); leader(a, (0, -U+.010), (-.34, -.07), 'inner tube DN 25,\n33.4 x 2.8, 1.4301', 2., H2_); leader(a, (.1, -U-.108), (.33, -.60), f'half pipe of aluminium, {w.plate:.0f} mm,\n{w.gap*1000:.0f} mm from the jacket', 2., INK); leader(a, (-.2, -.2), (-.38, -.32), 'bracket,\nflat 80 x 12', 2., SUP); leader(a, (-.02, -U-.047), (-.33, -.60), 'sliding shoe; one shoe\nin three is fixed', 2., INK)
    line(a, [(.45, 0), (.45, -U)], INK, .5, 5); [line(a, [(.43, z), (.47, z)], INK, .5, 5) for z in (0, -U)]; label(a, .45, -.24, f'{U*1000:.0f}', 2.1)
    # B, C long sections
    for (x0, y0, W, Hh, u0, v0, k), nm, xx, tg, tx in (((250, 380, 208, 166, -226., -50., 250), 'B  Aft joint of the spine, cut at x 1.2, bow to the right, 1:250', 1.21, 'OF-24-S', 'aft'), ((478, 380, 208, 166, 118., -50., 250), 'C  Fore joint, cut at x 16, 1:250', 16.02, 'LF-24-S', 'fore')):
        b = s.view(x0, y0, W, Hh, u0, v0, k, kind='section'); s.t(x0, 551, nm, 9.5, w='bold'); clip = box(u0, v0, u0+W*k/1000, v0+Hh*k/1000-3); put(b, cut(0, xx), clip)
        for t, col in (('OF-24-S', O2_), ('LF-24-S', H2_)):
            p = R_[t]; [line(b, list(g.coords), col, 1.3 if t == tg else .8, 6, ls='-' if t == tg else (0, (4, 2))) for u, v in zip(p, p[1:]) if math.dist(u[1:], v[1:]) > .05 for g in [LineString([u[1:], v[1:]]).intersection(clip)] if g.geom_type == 'LineString' and not g.is_empty]
        if tx == 'aft': label(b, -205, -20, 'stern block', 2.2, SOFT); label(b, -178.6, -22, 'spine, joint\nof S-150', 2., SOFT); leader(b, (-195, -43.35), (-207, -47), 'OF-24-S, x 12 here', 2., O2_); leader(b, (-181.6, -21.9), (-196, -13), 'LF-24-S, x 23.3', 2., H2_)
        else: label(b, 160, -20, 'bow', 2.2, SOFT); label(b, 122, -14, 'spine', 2.2, SOFT); leader(b, (147, -37.2), (133, -44), 'LF-24-S at x 16', 2., H2_); leader(b, (158, -32.7), (161, -44), 'OF-24-S at x 1.2,\nturns out at y 163', 2., O2_)
    # D across
    D_ = box(-86, -44, 86, 5); b = s.view(28, 262, 345, 98, -86.2, -44, 500, kind='section'); s.t(28, 364, 'D  Under the bow at y 230, looking to the bow, 1:500', 9.5, w='bold'); put(b, cut(1, 230.01), D_)
    for t, col in (('LF-24-S', H2_), ('LF-24-P', H2_), ('OF-24-S', O2_), ('OF-24-P', O2_)):
        q = next((u, v) for u, v in zip(R_[t], R_[t][1:]) if u[1] < 230 < v[1] and v[1]-u[1] > 20); f = (230-q[0][1])/(q[1][1]-q[0][1]); x, z = q[0][0]+(q[1][0]-q[0][0])*f, q[0][2]+(q[1][2]-q[0][2])*f; draw(b, Point(x, z).buffer(.45), col, INK, .3, 7); leader(b, (x, z), (x*.93 if t[0] == 'O' else x*1.02, z-9 if t[0] == 'O' else z-8), t, 2., col)
    F_ = lambda t: [q for q in O if q[0].startswith(t) and q[-1] != 'in the ship']; T_ = [('Outside the hull, m', *(f'{sum(q[7] for q in F_(t)):.0f}' for t in ('LF-24-S', 'OF-24-S'))), ('Bore; outside of the jacket, mm', *2*('26.6; 89',)), ('Width of the shield, mm', *2*(f'{F_("LF")[0][10]:.0f}',)), ('Weight with shield, kg/m', *(f'{F_(t)[0][11]:.1f}' for t in ('LF', 'OF'))), ('Inner tube shrinks, mm per m', f"{w.shrink['H2']}", f"{w.shrink['O2']}"), ('over the whole length, m', *(f'{sum(q[13] for q in F_(t))/1000:.1f}' for t in ('LF-24-S', 'OF-24-S'))), ('Bellows in the inner tube, one line', *(f'{sum(q[14] for q in F_(t))}' for t in ('LF-24-S', 'OF-24-S'))), ('Bellows in the jacket, one line', *(f'{sum(q[15] for q in F_(t))}' for t in ('LF-24-S', 'OF-24-S'))), ('Axis to the hull plate, least, m', '0.21', '0.15')]
    s.table(400, 360, [('Starboard line; port is alike', 92, 'l'), ('Hydrogen', 32, 'r'), ('Oxygen', 32, 'r')], T_, 7.4, row=5.9, head='Numbers')
    y = s.table(28, 236, [('Frame of the spine', 40, 'l'), ('y from', 24, 'r'), ('to', 24, 'r'), ('holes', 92, 'l')], [(f'{i+1}', f'{u:.1f}', f'{v:.1f}', '4 x 200 mm: (±1.2, z -25.35), (±16, z -19.95)') for i, (u, v) in enumerate(PJ.RINGS)], 7.2, row=5.8, head='Sleeves through the five frames of the spine, for Structure')
    s.table(28, y-16, [('Valve', 40, 'l'), ('Place', 96, 'l'), ('DN', 14, 'r'), ('No power', 24, 'l')], [('XV-32-50, 52', 'hydrogen halls, inside the hull', 25, 'shuts'), ('XV-32-54, 56', 'lower oxygen room, inside the hull', 25, 'shuts'), ('XV-32-51, 53, 55, 57', 'outside, before the evaporators', 25, 'shuts'), ('XV-24-1, 2', 'hydrogen gas, over the floor of 24ES07, 24EP07', 100, 'shuts'), ('XV-24-3, 4', 'oxygen gas, same rooms', 65, 'shuts')], 7.2, row=5.8, head='Valves that shut by themselves')
    IV = [math.pi/4*PJ.DNS[c.fc[g].dn]**2*c.fc[g].L*PJ.LIQ[g][0] for g in ('H2', 'O2')]
    words(s, 234, 236, ['When a line breaks', f'Each end has a valve inside the hull. It shuts by its spring when the pressure behind it falls under 400 kPa while the pump runs, or by 100 kPa in 2 s; two of three switches, by hard wire. The other end shuts with it and the pump stops. What is left in the line goes into space: {IV[0]:.0f} kg of hydrogen or {IV[1]:.0f} kg of oxygen.', 'Hydrogen and oxygen apart', f"Liquid lines: 10 m apart under the bow, 14.8 m along the spine: holds. At the evaporator, y 298 to 300, they are 2 m apart. Not held in the last 14 m: there the two gas pipes rise {c.gas_c['S']:.2f} m apart to the trunks of set D. Decided: all joints welded, and a steel plate of 3 mm between hydrogen and oxygen from y 298 to 300 and between the two rising gas pipes."], 100, 50, 32)
    words(s, 400, 284, ['Shield', f'Half pipe {2*r*1000:.0f} mm wide, lowest point {(U+r)*1000:.0f} mm under the hull. The strip of 0.6 x 0.35 m in the 3D model is wide enough, but it must reach down to 0.50 m under the hull. It breaks up small grains; how large a stone it stops is not calculated: no data on stones in this set.', 'Shrinking', f'Spools of at most {w.spool:.0f} m with one bellows in the inner tube each (36 mm). For a swing of {w.swing:.0f} K, assumed, the jacket moves 2.6 mm a metre: a bellows every {w.jb:.0f} m in long straights, the bends take the rest.', 'Between supports', 'Jacket 89 x 2 over 8 m with 11 kg/m: 73 MPa at 9.81 m/s². Shock when the engines start: not checked.'], 100, 50, 32)
    words(s, 550, 236, ['Clear of doors', 'Mouths of the hangar bays: 25 m away. Pods: in the sides of the hull. Docking places in the belly: no list in this set, not checked.', 'Every straight', 'schedules/P_outside.csv: start, end, weight, shrinking and bellows of each piece.'], 74, 50, 32)
    s.notes(['#State', 'A concept with sizes and places. The lines follow the outer plate of the 3D model.', '#Supports', 'On the webs of S-160 every 8 m under the bow. Along the spine and at the joints: angle 80 x 80 x 8 on a pad every 8 m, 0.9 kN each.', '#Belly radiator', 'The oxygen lines leave the hull at x ±12, y -226, between its two halves (x 14 to 45, set M) and 3 m beside the dish.', '#Assumed', 'Swing of the heat of the jacket; bellows; two of three switches', '#Not checked', 'Fatigue of the bellows, stones, heat from the sun', '#See also', 'P-228 diagram and plan, P-608 valves, S-150, S-160'], size=8.2); keys(s, [('line', H2_, '-', 'Hydrogen'), ('line', O2_, '-', 'Oxygen'), ('line', INK, '-', 'Hull (3D model), cut'), (ALU, INK, None, 'Shield'), (SUP, INK, None, 'Bracket')], s.LOW+42); s.bar(250, 370, 250); finish(s, pdf)
def jobs(): return [('P-237', out_sheet, ())]
