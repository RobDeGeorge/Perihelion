"""Pictures of the wall across the shield tank, from the same solids as the STEP file.   usage: python tank_wall_picture.py   writes pictures/tank_wall_{stern,section}.png"""
import tank_wall as W, engine_picture as EP; from kit import *
if __name__ == '__main__':
    L, _ = W.wall(); add = lambda *a, **k: L.append(Part(*a, **k)); W.bellows(add); W.tunnel(add)
    M = EP.cached(L, .01, .2); EP.shot('tank_wall_stern', lambda r: EP.put(r, M, EP.at(0, 0, 0)), (30, -376, 50), (15.5, -356, 42.5), 38)
    N = []
    for p in L:                                                                            # cut along the middle of the tunnel, starboard half taken away
        at = [t for t in p.at if 8 < t.TranslationPart().X()/K < 17 or abs(t.TranslationPart().X()) < 1]
        for t in at:
            s = common(p.shape.Moved(TopLoc_Location(t)), box((9, -362, 35), (W.X, -350, 47)))
            if vol(s) > 1e-6: N.append(Part(p.name, s, p.mat, None, p.col))
    M2 = EP.cached(N, .005, .15); EP.shot('tank_wall_section', lambda r: EP.put(r, M2, EP.at(0, 0, 0)), (29.5, -352.0, 43.5), (15.5, -356.2, 40.4), 34)
