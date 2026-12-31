"""usage: python jump_cold_picture.py   writes pictures/jump_cold.png (both coils at the top on the port side, cut through, helium lines) and pictures/jump_winding.png (cut through the ring, strips and tubes)"""
import os; os.environ['NOSTEP'] = '1'
import jump_ring as J, jump_cold as C, engine_picture as EP; from kit import *
st = J.ST; e = math.pi/2+3*st; o = []
A = [p for p in J.ring()+J.outer() if not p.name.startswith('Link')]
import ship
def angle(s): b = ship.bb(s); return math.atan2((b[2]+b[5])/2-J.Z, (b[0]+b[3])/2)
wedge = prism([(0, J.Y-20, J.Z)]+[(60*math.cos(e+a), J.Y-20, J.Z+60*math.sin(e+a)) for a in (0., .15, .30, .42)], (0, 40, 0))      # only this part of the coils is drawn; its face at e is the cut
for p in A+C.lines(J):
    L = []
    for t in p.at:
        s = moved(p.shape, t)
        if len(p.at) > 1 and not -.2 < (angle(s)-e+math.pi) % (2*math.pi)-math.pi < .65: continue
        c = common(s, wedge)
        if vol(c) > 1e-7: L.append(c)
    if L: o.append(Part(p.name, compound(L), p.mat, None, p.col))
M = EP.cached(o, .004, .1); m = J.P(e, 31, -1.2)
d = (math.sin(e), 0, -math.cos(e)); cam = (m[0]+11*d[0], m[1]-6.5, m[2]+11*d[2]); EP.shot('jump_cold', lambda r: EP.put(r, M, EP.at(0, 0, 0)), cam, tuple(a+.6*b for a, b in zip(m, (-d[0], 0, -d[2]))), 46); c = J.P(e, J.R, 0); EP.shot('jump_winding', lambda r: EP.put(r, M, EP.at(0, 0, 0)), tuple(a+3.2*b-(.25 if k == 1 else 0) for k, (a, b) in enumerate(zip(c, d))), c, 34); print('drawn')
