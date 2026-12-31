"""Side weights with a margin: is the pair steady if the ship's mass sits farther out than estimated?  Two tests, both must hold:
small motions on elastic cables do not grow (cables.py), and the spin is the state of least energy, so that sloshing cannot tip it.
Light weights can pass the first test by luck in narrow ranges; the second removes those.  run: python study/twin/margin.py"""
import json, os
from multiprocessing import Pool
from cables import case, Y7, X7
H = os.path.dirname(os.path.abspath(__file__)); M = json.load(open(H+'/twin.json'))['mass_t']*1e3; JX, JY, JZ = 6.05e13, 5.23e12, 6.27e13
def one(q):
    a, mw, f = q; g = case(M, (JX*f, JY*f, JZ*f), ys=Y7, xs=X7, a=a, mw=mw)['grow']; e = mw*a*a/((JX-JY)*f)
    return dict(distance_m=a, weight_kt=mw/1e6, inertia_factor=f, growth=round(g, 5), energy_margin=round(e, 2), steady=bool(g < 1e-4 and e > 1))
if __name__ == '__main__':
    with Pool() as p: out = p.map(one, [(a, mw, f) for a in (1800, 2700) for mw in (0, 5e6, 10e6, 19e6, 25e6) for f in (1, 1.1, 1.3)])
    for o in out: print(o)
    json.dump(out, open(H+'/margin.json', 'w'), indent=1)
