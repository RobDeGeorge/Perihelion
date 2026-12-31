"""The list of 499bec7 (stands SD6 with second post, head and slope) with four frames turned out of oil, helium and water pipes; and the stands against each other.
Writes loops_steel_new.csv.   usage: STEEL=S_pipe_steel.csv python loops_steel_frames.py; then STEEL=loops_steel_new.csv python loops_steel_check.py"""
import csv, os
from loops_steel_check import HERE, bar
from kit import gap
TURN = {'CWH-P return 66': (2., 0.), 'CWH-S flow 73': (-2., 0.), 'CWH-S return 54': (0., 2.), 'CWH-S return 89': (0., -2.)}      # from the first post to the second, m
R = list(csv.DictReader(open(os.environ.get('STEEL') or f'{HERE}/../schedules/S_pipe_steel.csv', encoding='utf-8-sig'))); P = {q['for']: q for q in R if q['mark'] == 'SD6'}
for q in R:
    if q['for'] in TURN and q['mark'] != 'SD6':
        x, y = (float(P[q['for']][k])+d for k, d in zip(('x0', 'y0'), TURN[q['for']])); q['x1'], q['y1'] = f'{x:.2f}', f'{y:.2f}'
        if q['mark'] == 'SD6 second post': q['x0'], q['y0'] = q['x1'], q['y1']
with open(f'{HERE}/loops_steel_new.csv', 'w', newline='') as f: c = csv.DictWriter(f, list(R[0])); c.writeheader(); c.writerows(R)
B = [(q, bar([float(q[k]) for k in ('x0', 'y0', 'z0')], [float(q[k]) for k in ('x1', 'y1', 'z1')], *[float(q['width m'])]*2)) for q in R]; n = 0
for i, (p, a) in enumerate(B):
    for q, b in B[:i]:
        if p['for'] != q['for'] and max(abs(float(p['x0'])-float(q['x0'])), abs(float(p['y0'])-float(q['y0']))) < 5 and gap(a, b) < .05: n += 1; print('meet', p['mark'], p['for'], '|', q['mark'], q['for'], round(gap(a, b), 3))
print(len(R), 'lines,', n, 'stands meet each other')
