"""Weight of the reactor. AN ESTIMATE, not a design: no set says what stands inside. Shapes from source/build_reactor_hall.py (a glowing core held by nine magnet rings in a frame of eight posts), densities and wall thicknesses assumed.
usage: python reactor_weight.py   writes reactor_weight.csv"""
import csv, math; from math import pi
HERE = __file__.rsplit('/', 1)[0] if '/' in __file__ else '.'; F, YC, G = -32., -344., 1.10*9.81
ann = lambda a, b, h: pi*(b*b-a*a)*h
RINGS = 3*ann(6.6, 10.3, 1.9)+6*ann(6.6, 9.7, 1.4); lathe = lambda P: sum(pi*(a[0]+b[0])*math.dist(a, b) for a, b in zip(P, P[1:]))
BASE = lathe([(13.6, .6), (13.6, 2.6), (13.2, 3), (11.6, 3.2), (10.8, 6), (9.4, 8), (8.6, 8.4), (5.6, 8.4)]); TOP = lathe([(5.6, 25), (9, 25), (9.6, 25.5), (12.6, 28.6), (13.2, 30.4), (13.2, 36)])
T = [('Magnet rings, 9', RINGS, 'm3', (2.5, 4., 6.5), .4, 't/m3 over the drawn volume: a third metal, half metal, nearly full'),      # what, amount, unit, t each (low, middle, high), z, why
     ('Shield between core and rings', ann(5.3, 6.2, 48.4), 'm3', (0., 2., 4.), .8, 'none drawn; 0.9 m is free there; high: full of steel and water'),
     ('Inner wall that takes the heat', 1, '', (500., 900., 1500.), .8, 'must store 70 GJ after a stop'),
     ('Base', BASE, 'm2', (.03*7.85, .06*7.85, .12*7.85), -28., 'plate and ribs as 30, 60, 120 mm of steel'), ('Bell under the roof', TOP, 'm2', (.02*7.85, .04*7.85, .08*7.85), 31., 'as 20, 40, 80 mm of steel'),
     ('Frame, 8 posts with arms', 8, '', (45., 65., 110.), 0., 'boxes 0.55 x 0.80, 58 m'), ('Turning field rings, 4', 4*ann(5.55, 6.05, .7), 'm3', (3., 5., 7.), 3., ''), ('Coolers RCX inside, pipes', 1, '', (100., 200., 300.), 1., ''), ('Coolant in it', 1, '', (50., 150., 400.), 0., 'which one is not known')]
def main():
    tot = [sum(a*w[i] for _, a, _, w, _, _ in T) for i in range(3)]; cz = [sum(a*w[i]*z for _, a, _, w, z, _ in T)/tot[i] for i in range(3)]
    with open(f'{HERE}/reactor_weight.csv', 'w', newline='') as f:
        c = csv.writer(f); c.writerow(['ESTIMATE, t', 'low', 'middle', 'high', 'z m', 'assumed'])
        for n, a, _, w, z, why in T: c.writerow([n, *(round(a*v, -1) for v in w), z, why]); print(f'  {n:34s}'+''.join(f'{a*v:9,.0f}' for v in w)+f'   {why}')
        c.writerow(['TOTAL', *(round(v, -2) for v in tot), '/'.join(f'{v:.1f}' for v in cz), f'centre x 0, y {YC:.0f}'])
    print(f"  {'TOTAL t':34s}"+''.join(f'{v:9,.0f}' for v in tot)+f"   centre z {', '.join(f'{v:.1f}' for v in cz)}")
    wall = [w for n, _, _, w, _, _ in T if n.startswith('Inner')][0]; print('  70 GJ warm the inner wall by', ', '.join(f'{70e6/.55/w/1e3:.0f}' for w in wall), 'K if nothing else takes heat')
    A = pi*13.6**2; print(f'  floor at 25 kPa under the whole base, {A:.0f} m2, carries {25*A/G:,.0f} t; the estimate presses with', ', '.join(f'{v*G/A:.0f}' for v in tot), 'kPa')
    for v, z in zip(tot, cz): N = v*G/8/1e3; M = v*.5*(z-F)/1e3; d = 2*M/(8*11.3); print(f'  {v:7,.0f} t: foot {N:5.1f} MN, at 0.5 m/s2 of the drive {N-d:.1f} to {N+d:.1f} MN')
    print('  feet:', ', '.join(f'({11.3*math.cos(a):.2f}, {YC+11.3*math.sin(a):.2f})' for a in (pi*k/4+pi/8 for k in range(8))))
if __name__ == '__main__': main()
