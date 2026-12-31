"""S-167 shutters of the hangar mouths, first sizes. The numbers come from struct_gate.py."""
import struct_gate as C, steel_big as SB
from sheet import *
from shapely.geometry import box
BLUE, RED, ORA = SB.BLUE, SB.RED, '#c7761a'
def gate(pdf):
    s = Sheet('S-167', 'Shutters of the hangar mouths', '250, 25', 'Plates and shutter: frame check passed, first sizes. Inner walls: new, not in the model'); g = C.GATE
    a = s.view(24, 440, 270, 110, -3, -4, 250); s.t(26, 566, 'A  One mouth seen from outside, shut, 1:250', 10, w='bold')
    draw(a, box(0, 0, C.MOUTH, C.Hh), 'w', INK, .5, 3)
    for x in (0, C.MOUTH-C.FIX): draw(a, box(x, 0, x+C.FIX, C.Hh), INK, INK, .4, 5)
    for i in range(C.N): draw(a, box(C.FIX+i*C.Wp, 0, C.FIX+(i+1)*C.Wp, C.Hh), 'w', RED, .4, 5); label(a, C.FIX+(i+.5)*C.Wp, C.Hh/2, str(i+1), 2., RED, 9, box_=False)
    draw(a, box(-1, C.Hh, C.MOUTH+1, C.Hh+.6), BLUE, BLUE, .4, 6); draw(a, box(-1, -.6, C.MOUTH+1, 0), BLUE, BLUE, .4, 6)
    dim(a, (0, -2.2), (C.FIX, -2.2), 0, 8); dim(a, (C.FIX, -2.2), (C.MOUTH-C.FIX, -2.2), 0, 8); dim(a, (C.MOUTH+2.2, 0), (C.MOUTH+2.2, C.Hh), 0, 8); label(a, C.FIX+15, C.Hh+2.2, 'panels 1 to 10 park at the stern end,\n11 to 18 at the bow end, inside the bay', 2.2, RED, 9)
    b = s.view(24, 330, 200, 90, -.5, -1.2, 25); s.t(26, 428, 'B  Two panels cut level, 1:25', 10, w='bold')
    for k in (0, 1):
        x = k*(C.Wp+.04)
        for y in (0, C.Dp-C.T): draw(b, box(x, y, x+C.Wp, y+C.T), INK, INK, .5, 5)
        for j in range(C.NW): draw(b, box(x+j*(C.Wp-C.TW)/(C.NW-1), C.T, x+j*(C.Wp-C.TW)/(C.NW-1)+C.TW, C.Dp-C.T), RED, RED, .4, 5)
        for j in range(1, 10):
            if j % 3: [draw(b, box(x+j*.3-.003, y0, x+j*.3+.003, y1), BLUE, BLUE, .3, 5) for y0, y1 in ((C.T, C.T+.12), (C.Dp-C.T-.12, C.Dp-C.T))]
    for y in (.2, .65): draw(b, box(C.Wp, y, C.Wp+.04, y+.06), ORA, ORA, .4, 6)
    label(b, C.Wp+.02, -.45, 'two seals, each tight alone,\nthe gap between them pumped', 2.1, ORA, 9); dim(b, (0, -.25), (C.Wp, -.25), 0, 8); dim(b, (-.3, 0), (-.3, C.Dp), 0, 8); label(b, 1.5, 1.1, 'space side', 2.1, INK, 9, box_=False)
    SB.CH_(300, 430, s, C.MY)
    s.table(300, 325, [('What', 70, 'l'), ('Value', 30, 'r')], [('Moment in a panel, kNm', f'{g["M"]:,.0f}'), ('Sag of a panel, mm', f'{g["sag"]*1e3:.0f}'), ('Load on head rail and on sill, kN a metre', f'{g["line"]:,.0f}'), ('One panel, t', f'{g["kg"]/1e3:.0f}'), ('All panels of a mouth, t', f'{C.N*g["kg"]/1e3:.0f}'), ('Time to shut at 0.3 m/s, s', f'{g["t"]:.0f}'), ('Ten parked panels on the floor, kPa', f'{g["park"]:.0f}')], 7.5, head='First sizes')
    SB.working(s, 24, 235, ['Shutters of the hangar'], 250)
    s.key([(INK, INK, None, 'Fixed wall piece, plates of a panel'), ('w', RED, None, 'Panel'), (RED, RED, None, 'Webs'), (BLUE, BLUE, None, 'Head rail and sill, stiffeners'), (ORA, ORA, None, 'Seals')], 566)
    s.notes(['#What this is', 'The shutter that makes a hangar bay a room with air. No posts: craft need the whole mouth.', '#How it carries', 'Each panel spans from sill to head rail and holds the cabin air alone. The panels hang together only to move.', '#Rules', 'Shut is the normal state. Until both seals are tested the bay counts as open. It shuts by stored energy and stops where it is without power.', '#Where the load goes', 'Not into hull frames. Rail and sill pull on the roof and floor plates of the bay, which tie the mouth to the inner wall. No hole in these plates without a frame.', '#Inner walls at x ±8', 'New pressure walls, NOT in the model yet; no mouth gate before them. Built like the panels, 0.9 m deep, with a post each side of the passage gate. The bays give the 0.9 m, the island stays.', '#Open', 'Rail, wheels and drive. Joint of rail and plate. Crane reach with rails 5 m shorter (set A).', '#How far to trust it', 'Beam formula, one load. No buckling of the plate in push, no fatigue from the daily cycle.', '#See', 'A-845, S-157, COORDINATION.md.'], 520, size=7.8, width=62); s.save(pdf)
if __name__ == '__main__':
    import sys; from matplotlib.backends.backend_pdf import PdfPages
    load(); p = PdfPages(sys.argv[1]); gate(p); p.close(); print(C.bad)
