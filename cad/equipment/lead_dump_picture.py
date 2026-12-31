"""Picture of one drain pipe for the molten lead, from the same solids as the STEP file: left cut through the middle, right from outside without insulation (lower valve in front, shut).   usage: python lead_dump_picture.py   writes pictures/lead_dump.png"""
import lead_dump as D, engine_picture as EP; from kit import *
if __name__ == '__main__':
    V = D.block(); L = V+D.coat()+D.lower(); N, O = [], []
    for p in L:
        s = common(p.all(), box((-3, 0, -34), (3, 3, -27.9)))
        if vol(s) > 1e-6: N.append(Part(p.name, s, p.mat, None, p.col))
    mv, st, KN = D.swing(V, D.OPEN); O = mv+[p for p in st if 'pin at the lever' not in p.name]
    a, b = EP.cached(N, .004, .15), EP.cached(O, .004, .15); EP.shot('lead_dump', lambda r: (EP.put(r, a, EP.at(-3.0, 0, 0)), EP.put(r, b, EP.at(3.2, 0, 0))), (1.5, -13, -28.2), (0, 0, -30.4), 38)
