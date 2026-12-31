"""Picture of the top of the reactor cooling, group N with its cooler, from the same solids as the STEP files.   usage: python rcl_picture.py   writes pictures/reactor_cooling_top.png"""
import rcl_shaft as C, rcx, engine_picture as EP; from kit import *
if __name__ == '__main__':
    L = C.group('N')[0]; x, y = rcx.PLACE['RCX-N']; K_ = EP.cached(rcx.cooler(), .01, .3)
    N = []
    for p in L:
        cutaway = p.name.startswith(('Head box', 'Shaft', 'Relief', 'Fire', 'Insul', 'Flap', 'Collar of the shaft', 'Bellows between', 'Ring over', 'Trunk', 'Foot'))
        for t in p.at:
            z = t.TranslationPart().Z()/K; s = moved(p.shape, t)
            s = common(s, box((-30, -345, 27), (-14.25 if cutaway else 0, -320, 37)))
            if vol(s) > 1e-6: N.append(Part(p.name, s, p.mat, None, p.col))
    M2 = EP.cached(N, .005, .15); EP.shot('reactor_cooling_top', lambda r: (EP.put(r, M2, EP.at(0, 0, 0)), EP.put(r, K_, EP.at(x, y, 0))), (0, -340, 38), (-14.2, -331.2, 34.8), 38)
