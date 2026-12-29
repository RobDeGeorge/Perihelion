"""Draws deck_plan.png: every deck with rooms, corridors, lifts, stairs and doors.   usage: python plot_plan.py <outdir>"""
import json, sys, bpy
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import LineString, LinearRing, Polygon as SP
from shapely.ops import unary_union
import corridors as K
OUT = sys.argv[1]; P = json.load(open(f'{OUT}/deck_plan.json')); D = json.load(open(f'{OUT}/layout.json'))
COL = {'Laundry': '#cfe3e0', 'Vault': '#e8d9a0', 'Power': '#f0c9a8', 'Air plant': '#c9e4c9', 'Tank': '#b5dbe4', 'Deep': '#d6cdb8', 'Storm': '#e6bcbc', 'cabin': '#b9cfe4', 'Mess': '#f2d7a0', 'Galley': '#f2d7a0', 'Lounge': '#f2d7a0', 'Gym': '#f2d7a0', 'Observation': '#f2d7a0', 'Medbay': '#bfe0c4', 'Lab': '#bfe0c4', 'Hydro': '#bfe0c4', 'Machinery': '#e3b9a3', 'Workshop': '#e3b9a3', 'workshop': '#e3b9a3', 'Reactor': '#e3b9a3', 'Stores': '#d8d5cc', 'EVA': '#d9c6e6', 'pods': '#d9c6e6', 'angar': '#e9e4d2'}
col = lambda t: next((c for k, c in COL.items() if k in t), '#dfe3e8')
F = lambda s: ImageFont.load_default(s)
def sheet(title, items, fn, w=2400):
    y = 110; pads = []
    for name, z, bx, k in items: pads.append((y, k)); y += int((bx[3]-bx[2])*k)+110
    I = Image.new('RGB', (w, y), '#faf9f6'); d = ImageDraw.Draw(I); d.text((50, 30), title, fill='#222', font=F(44))
    for (name, z, (ya, yb, xa, xb), k), (oy, _) in zip(items, pads):
        T = lambda q: (60+(yb-q[1])*k, oy+60+(q[0]-xa)*k); inb = lambda q: ya-1 <= q[1] <= yb+1 and xa-1 <= q[0] <= xb+1
        d.text((60, oy+8), name, fill='#222', font=F(30)); d.line([(w-60-20*k, oy+30), (w-60, oy+30)], fill='#222', width=4); d.text((w-60-20*k, oy+34), '20 m', fill='#222', font=F(20))
        for h in D:
            if h['floor'] != z: continue
            u = K.shape(h)
            if not (inb(u.centroid.coords[0]) or any(inb(q) for q in u.exterior.coords)): continue
            d.polygon([T(q) for q in u.exterior.coords], fill='#5a6470')
            for r in u.interiors: d.polygon([T(q) for q in r.coords], fill='#faf9f6')
        for h in D:
            if h['floor'] == z: [d.polygon([T(q) for q in g], fill='#d9d6cf', outline='#a8a49a') for g in h.get('shafts', []) if all(inb(q) for q in g)]
        for r in P['rooms']:
            fp = [(q[0], -q[2]) for q in r['footprint']]
            if r['floor_y'] != z or not all(inb(q) for q in fp): continue
            d.polygon([T(q) for q in fp], fill=col(r['type']), outline='#333'); c = T(SP(fp).representative_point().coords[0] if r.get('shaped') else (sum(q[0] for q in fp)/4, sum(q[1] for q in fp)/4))
            wpx = max(abs(T(a)[0]-T(b)[0]) for a in fp for b in fp); s = 17 if k > 5 else 13
            t = r['type'].replace(' ', '\n') if wpx < len(r['type'])*s*.55 else r['type']; d.multiline_text(c, t, fill='#111', font=F(s), anchor='mm', align='center')
        for n, (x0, y0, x1, y1), z0, z1 in K.core_boxes():
            stops = K.CORES[n.split('_')[1]]['stops']
            if z in stops and inb((x0, y0)): d.polygon([T(q) for q in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))], fill='#d9772b' if n[0] == 'L' else '#e6b422', outline='#333')
        for h in D:
            if h['floor'] == z:
                for q in h['doors']:
                    if inb(q['p']): x, y_ = T(q['p']); r = max(2.5, .5*k); d.ellipse([x-r, y_-r, x+r, y_+r], fill='#c62828' if q['kind'] in ('room', 'sealed') else '#2e8b57')
    d.text((50, y-60), 'Bow to the left. Grey: corridors. Light grey: closed duct shafts. Orange: lifts. Yellow: stairs.\nRed dot: room door. Green dot: open way through.', fill='#222', font=F(24)); I.save(fn)
name = lambda z: f'Deck {round((92-z)/4)}  (floor Y {z})'+(f'  {K.NAMES[z]}' if z in K.NAMES else '')
if __name__ == '__main__':
    tower = lambda z: (158, 308, -44, 44)
    sheet('Command tower, decks 1 to 7', [(name(z), z, (165, 280, -32, 32), 9) for z in (88, 80, 76, 72, 68, 64)], f'{OUT}/plan_tower_upper.png', 1160)
    sheet('Command tower, decks 8 to 13', [(name(z), z, tower(z), 9) for z in (60, 56, 52, 48, 44, 40)], f'{OUT}/plan_tower_lower.png', 1480)
    sheet('Main decks', [(name(0), 0, (-280, 392, -110, 110), 3.4), (name(-4), -4, (148, 392, -110, 110), 7)], f'{OUT}/plan_main.png', 2420)
    sheet('Hangar block', [(name(z), z, (174, 259, -44, 44), 14) for z in (-48, -52, -60)], f'{OUT}/plan_hangar.png', 1320)
    sheet('Reactor housing', [(name(z), z, (-446, -236, -30, 30), 9) for z in (80, 76, 72, 68)], f'{OUT}/plan_reactor.png', 1900)
