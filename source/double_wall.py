"""Steel inside the 3 m between the reactor hall and a heat exchanger hall (halls.DWALL). It is hidden behind the linings and shows where the ship is cut open."""
from hall_kit import *
import halls
def build(sx):
    s = proto('DoubleWall'); D = halls.DWALL; xa, xb = D['x']; y0, y1, z0, z1 = D['y0'], D['y1'], D['z0'], D['z1']; ways = halls.HEAT['way_y']; w, tw = D['web']; b, tf = D['flange']; C1, C2 = (.40, .46, .47), (.52, .30, .12)
    rooms = [(r['p'][1], r['p'][2]) for r in halls.REFUGES if r['hall'] == 'reactor' and abs(r['p'][0]-sx*xa) < .1]      # refuges in the wall of the reactor hall take the place of the ribs there
    def cut(lo, hi, holes):
        """what is left of lo..hi without the holes"""
        q = [(lo, hi)]
        for a, c in holes: q = [k for u, v in q for k in ((u, min(v, a)), (max(u, c), v)) if k[1]-k[0] > .05]
        return q
    for x, d in ((xa, 1), (xb, -1)):                                                       # the plates, a hand behind the lining, with holes for the doors
        x += d*.05; ys = sorted({y0, y1, *[y+e*D['door'] for y in ways for e in (-1, 1)], *([y+e*.75 for y, _ in rooms for e in (-1, 1)] if d > 0 else [])})
        for a, c in zip(ys, ys[1:]):
            m = (a+c)/2; h = [(-.05, 3.05) for y in ways if abs(m-y) < D['door']]+[(z-.05, z+2.35) for y, z in rooms if d > 0 and abs(m-y) < .75]
            for u, v in cut(z0, z1, h): box(s, (sx*(x+d*D['plate']/2), m, (u+v)/2), (D['plate'], c-a, v-u), HULL, C1)
        for i in range(round((y1-y0)/D['rib'])):
            y = y0+D['rib']*(i+.5); h = [(z-.1, z+2.7) for k, z in rooms if d > 0 and abs(y-k) < 3.3]
            if any(abs(y-k) < D['door']+.12 for k in ways): continue
            for u, v in cut(z0, z1, h): box(s, (sx*(x+d*(D['plate']+w/2)), y, (u+v)/2), (w, tw, v-u), HULL, C2); box(s, (sx*(x+d*(D['plate']+w+tf/2)), y, (u+v)/2), (tf, b, v-u), HULL, C2)
        o, bw, bt, u, v = D['post']
        for k in ways: [box(s, (sx*(x+d*(D['plate']+w+tf+bt/2)), k+e*o, (u+v)/2), (bt, bw, v-u), HULL, YEL) for e in (-1, 1)]
    r = w+tf+D['plate']+.05
    for i in range(1, round((z1-z0)/D['tie'])):                                            # tie plates from wall to wall
        z = z0+D['tie']*i-.06; h = [(y-3.3, y+3.3) for y, q in rooms if q-.2 < z < q+2.7]
        for a, c in cut(y0, y1, h): box(s, (sx*(xa+xb)/2, (a+c)/2, z), (xb-xa-.2, c-a, .02), HULL, (.34, .39, .40))
    return s
