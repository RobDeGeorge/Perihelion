"""usage: python lead_exchangers_picture.py   writes pictures/lead_exchangers.png: both bays starboard, seen from the reactor side; exchanger 1 of the fore bay and its column cut open"""
import os; os.environ['NOSTEP'] = '1'
import lead_exchangers as X, engine_picture as EP; from kit import *
o = []
for bay, dy in (('fore', 0.), ('aft', 0.)):
    x, y = X.BAYS[bay]['v'][0]; cx, cy = X.BAYS[bay]['col']
    for p in X.build(bay):
        s = p.all(); n = p.name
        if bay == 'fore' and ('exchanger 1' in n or 'column,' in n or 'neck' in n or 'lid' in n or 'pump' in n): s = cut(s, box((x-9, y-9, -30), (x, y+9, 40)) if 'exchanger' in n else box((cx-9, cy-9, -30), (cx, cy+9, 40))) if 'frame' not in n and 'foot' not in n else s
        if vol(s) > 1e-5: o.append(Part(n, s, p.mat, None, p.col))
M = EP.cached(o, .02, .3); EP.shot('lead_exchangers', lambda r: EP.put(r, M, EP.at(0, 0, 0)), (-28, -290, 26), (58, -345, 1), 40)
# the same without insulation on exchanger 2 and the pipes: gas channels on the steel
o2 = [p for p in X.build('fore') if not any(t in p.name for t in ('insulation', 'second wall', 'ceiling', 'exchanger 1,'))]; M2 = EP.cached(o2, .01, .2); EP.shot('lead_channels', lambda r: EP.put(r, M2, EP.at(0, 0, 0)), (33, -300, 14), (60, -332, -1), 40)
