"""Places and figures of chillers and helium machines as the mechanical set has them -> places_mech.json. Run again when set M changes."""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..'))
import mech_plant as MP, mech_rooms as MR, mech_prop as PP, route as RT
def num(o):
    s = lambda v: isinstance(v, str) or type(v).__name__ in ('int', 'float', 'float64', 'int64', 'bool'); f = lambda v: v if isinstance(v, (str, bool, int)) else float(v)
    return {k: f(v) if s(v) else [f(x) for x in v] for k, v in (o.items() if isinstance(o, dict) else vars(o).items()) if s(v) or isinstance(v, (tuple, list)) and v and all(s(x) for x in v)}
D = MP.design(); H = PP.size(); o = dict(plant={}, chillers={}, helium=[num(m) for m in H.M], unit=PP.UNIT)
for k, q in D.plant.items():
    o['plant'][k] = num(q)
    for c in q.chs:
        r = D.byid[c.room]; p, left = MR.pack(r.fp, r.door[0] if r.door else None, MR.plant_items(D, c.room), step=.25)      # as mech_plan draws it
        o['chillers'][c.tag] = dict(room=c.room, part=k, z=float(r.deck.z), stand=bool(c.stand), fp=[[round(float(x), 4) for x in t[:2]] for t in r.fp.exterior.coords[:-1]], door=[float(x) for x in RT.door_point(r)[:2]], left=[i['tag'] for i in left], items=[dict(tag=i['tag'], L=i['L'], W=i['W'], H=i['H'], kg=i['kg'], an=float(i['an']), flip=int(i['flip']), end=i['end'], front=i['front'], c=[round(float(x), 4) for x in i['body'].centroid.coords[0]], body=[[round(float(x), 3) for x in t] for t in i['body'].exterior.coords[:-1]]) for i in p])
json.dump(o, open(f'{HERE}/places_mech.json', 'w'), indent=1); print('PLANT', json.dumps({k: v for k, v in o.items() if k in ('plant', 'helium')}))
for t, c in o['chillers'].items(): print('PLACE', t, c['room'], c['z'], c['left'], [(i['tag'], i['L'], i['W'], i['kg'], i['c'], i['an'], i['flip']) for i in c['items']][:3])
