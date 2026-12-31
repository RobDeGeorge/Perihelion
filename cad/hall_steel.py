"""Steel of the big halls as boxes for the checks of the other sets: routes/S_halls.json. Each entry: sys, tag, two points of the middle line, w across, h the other way (m).   run: python hall_steel.py"""
import json, math, os, struct_big as B
H = B._H; R = []
def add(sys_, tag, a, b, w, h): R.append(dict(sys=sys_, tag=tag, pts=[[round(float(q), 3) for q in a], [round(float(q), 3) for q in b]], w=round(w, 3), h=round(h, 3)))
P = H.PROP; F = P['floor']
for k in (1, -1):
    for i, q in enumerate(B.PT):                                      # legs of the hydrogen tanks, S-133
        for n in range(q['legs']):
            a = 2*math.pi*(n+.5)/q['legs']; x, y = k*q['x']+(q['r']-.2)*math.cos(a), q['y']+(q['r']-.2)*math.sin(a); add('Leg of a hydrogen tank', f'LG1-{"S" if k > 0 else "P"}{i+1}-{n+1}', (x, y, F), (x, y, -q['t']-.9), .5, .5)
    for z0, z1 in P['tie'][2:]: x1 = 77.4; add('Tie TB1', f'TB1-{"S" if k > 0 else "P"}', (k*42, P['tie'][0], (z0+z1)/2), (k*x1, P['tie'][0], (z0+z1)/2), 1.2, z1-z0)
    D = H.DWALL                                                       # double wall of the reactor hall, S-132
    for x in D['x']: add('Double wall SW2', f'SW2-{"S" if k > 0 else "P"}', (k*x, D['y0'], (D['z0']+D['z1'])/2), (k*x, D['y1'], (D['z0']+D['z1'])/2), .6, D['z1']-D['z0'])
K = H.CIST                                                            # columns of the cistern, S-133
for i in range(12):
    for j in range(8): x, y = -55.+10*i, K['y0']+5+10*j; w = 1.5 if abs(x) == 35 else .5; add('Column CC5' if w > 1 else 'Column CC4', '', (x, y, K['z0']), (x, y, K['z1']), w, w)
S = H.SHIELD                                                          # trusses and wall of the shield tank, S-132, S-151
for ys, n in ((B.TY, 'TT1'), (B.TT2Y, 'TT2')):
    z = B.SIZES[n]; c, p = z['ch'][0]/1e3, z['po'][0]/1e3
    for y in ys:
        for zz in (S['z0']+c/2, S['z1']-c/2): add(f'Truss {n}, chord', n, (-S['hx'], y, zz), (S['hx'], y, zz), c, c)
        for x in H.SHIELD_TRUSS['x']:
            for k in ((1, -1) if x else (1,)): add(f'Truss {n}, post', n, (k*x, y, S['z0']), (k*x, y, S['z1']), p, p)
add('Wall across the shield tank', 'S-151', (-S['hx'], -355.83, (S['z0']+S['z1'])/2), (S['hx'], -355.83, (S['z0']+S['z1'])/2), 1.06, S['z1']-S['z0'])
O = H.OXY                                                             # rack of the upper oxygen drums, S-133
for x in B.RACKX:
    for y in B.RACKY: add('Rack post OP1', 'OP1', (x, y, O['low'][0]), (x, y, O['low'][0]+2*B.ZR), .8, .8)
for k in (1, -1): add('Floor FL4 of the hydrogen hall', 'FL4', (k*61.25, -300, -37.23), (k*61.25, -222, -37.23), 38.5, 2.45); add('Floor FL4 of the hydrogen hall', 'FL4', (k*51.3, -222, -36.5), (k*51.3, -213, -36.5), 18.5, 1.)
add('Floor FL5 of the lower oxygen room', 'FL5', (0, O['y0'], -37.23), (0, O['y1'], -37.23), 78., 2.45); add('Floor FL6 of the upper oxygen room', 'FL6', (0, O['y0'], 8-.92), (0, O['y1'], 8-.92), 78., 1.85)
for x in (-26., 0., 26.):
    for i in range(10): a = 2*math.pi*(i+.5)/10; add('Leg of an oxygen ball', '', (x+8.62*math.cos(a), -288.6+8.62*math.sin(a), 8), (x+8.62*math.cos(a), -288.6+8.62*math.sin(a), 21.1), .84, .84)
add('Floor FL7 under the reactor', 'FL7', (0, -384, -34.03), (0, -304, -34.03), 68., 3.9)
import struct_hw as HW                                                 # walls of the big halls, S-157
for q in HW.OUT:
    for k in ((1, -1) if q['k'] > 1 else (1,)):
        n, c, zm, w = q['at']+q['sd']*q['d']/2, (q['a0']+q['a1'])/2, (q['z0']+q['z1'])/2, q['z1']-q['z0']
        if q['ax'] == 'x': add(q['n'], q['m'], (k*n, q['a0'], zm), (k*n, q['a1'], zm), q['d'], w)
        else: add(q['n'], q['m'], (k*q['a0'], n, zm), (k*q['a1'], n, zm), q['d'], w)
import struct_roof as RF                                               # roofs and floors of the big halls, S-155
for q in RF.OUT:
    for k in ((1, -1) if q['k'] > 1 else (1,)):
        for z, u in (((q['z'], 1), (-q['z'], -1)) if q['m'] == 'SR1' else ((q['z'], 1), (-8., -1)) if q['m'] == 'NR1' else ((q['z'], q['up']),)):
            xm, zm = k*(q['x0']+q['x1'])/2, z+u*q['d']/2; ye = -240 if q['m'] == 'PR1' else q['y1']; add(q['n'], q['m'], (xm, q['y0'], zm), (xm, ye, zm), q['x1']-q['x0'], q['d'])
J = H.JUMP; hx = J['hx']                                              # floor of the jump hall S-146
add('Floor FL3 of the jump hall', 'FL3', (0, J['y0'], J['z0']-1.9), (0, J['y1'], J['z0']-1.9), 2*hx, 3.8)
for k in (1, -1): add('Side wall SW3 of the jump hall', 'SW3', (k*(hx+1.9), J['y0'], (J['z0']+J['z1'])/2), (k*(hx+1.9), J['y1'], (J['z0']+J['z1'])/2), 3.8, J['z1']-J['z0'])
for k in (1, -1): [add('Pylon spar between the heat exchanger halls', 'S-147', (k*37, y, 0), (k*84.4, y, 0), .35, 48.) for y in (-354.22, -345.78)]
U = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'schedules/S_under.json')))      # webs and edge walls under vehicle hold and cold store, S-160; roof boxes S-158 use the walls between rooms
import struct_under as UD, struct_anch as AN, struct_open as OP
for q in UD.BX:
    U_ = U['vehicle' if 'ehicle' in q['n'] else 'cold']; X, Y, Z = U_['X'], U_['Y'], U_['Z']; off = 0.
    for k in ((1, -1) if min(X) > 0 else (1,)):
        zb = lambda x, y: Z[min(range(len(X)), key=lambda i: abs(X[i]-x))][min(range(len(Y)), key=lambda j: abs(Y[j]-y))]
        for x in [X[0]+8*i for i in range(int((X[-1]-X[0])/8)+1)]+[X[-1]]:
            for j in range(int((Y[-1]-Y[0])//8)+1):
                y0, y1 = Y[0]+8*j, min(Y[0]+8*j+8, Y[-1]); z = max([q for q in (zb(x, y0), zb(x, y1)) if q is not None] or [-24.])
                if y1-y0 > .5 and z < -24.5: add('Web under a hold', 'S-160', (k*x, y0, (z-24)/2), (k*x, y1, (z-24)/2), .05, -24-z)
        for y in [Y[0]+8*i for i in range(int((Y[-1]-Y[0])/8)+1)]+[Y[-1]]:
            for j in range(int((X[-1]-X[0])//8)+1):
                x0, x1 = X[0]+8*j, min(X[0]+8*j+8, X[-1]); z = max([q for q in (zb(x0, y), zb(x1, y)) if q is not None] or [-24.])
                if x1-x0 > .5 and z < -24.5: add('Web under a hold', 'S-160', (k*x0, y, (z-24)/2), (k*x1, y, (z-24)/2), .05, -24-z)
for x, y in OP.RP: add('Relief pipe of the cistern', 'S-162', (x, y, -57), (x, y, -44), 1.2, 1.2)
for x, y in ((0, -339), (0, -349), (5, -344), (-5, -344)): add('Dump pipe of the lead', 'M-260', (x, y, -42.6), (x, y, -28.5), 2.6, 2.6)
for k in (1, -1):
    for x in (33., 38.): add('Side of the sodium shaft', 'S-161', (k*x, -388, 0), (k*x, -384.1, 0), .03, 56.)
import struct_aft as A                                                # behind the rear engines, S-153
for g in A.LX: (x, z0), (_, z1) = g.coords[0], g.coords[-1]; add('Web AW1', f'AW1 x{x:+.0f}', (x, A.YF+A.DP/2, z0), (x, A.YF+A.DP/2, z1), .02, A.DP)
for g in A.LZ: (x0, z), (x1, _) = g.coords[0], g.coords[-1]; add('Web AW1', f'AW1 z{z:+.0f}', (x0, A.YF+A.DP/2, z), (x1, A.YF+A.DP/2, z), .02, A.DP)
json.dump(R, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'routes/S_halls.json'), 'w'))
if __name__ == '__main__':
    import collections; print(len(R), dict(collections.Counter(r['sys'] for r in R)))
