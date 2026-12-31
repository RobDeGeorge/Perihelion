"""Picture of the emergency blower set, half of the insulation off, and of the argon bottle on its hanger, from the same solids as the STEP file.   usage: python lead_gas_picture.py   writes pictures/lead_gas.png"""
import lead_gas as G, engine_picture as EP; from kit import *
if __name__ == '__main__':
    A, _ = G.blower_set(); B, _, _ = G.bottle_parts(); L = []
    for p in A:
        s = p.all() if 'insulation' not in p.name else common(p.shape, box((-3, .02, 0), (3, 3, 3)))
        if 'shell' in p.name or 'collector' in p.name or 'stator' in p.name: s = cut(s, box((-3, -3, 0), (3, 0, 1.95)))
        if vol(s) > 1e-6: L.append(Part(p.name, s, p.mat, None, p.col))
    a, b = EP.cached(L, .003, .15), EP.cached(B, .004, .15); EP.shot('lead_gas', lambda r: (EP.put(r, a, EP.at(-2.9, 0, 0)), EP.put(r, b, EP.at(3.6, 0, -17.6))), (-1.5, -17, 4.5), (.4, 0, 1.9), 36)
