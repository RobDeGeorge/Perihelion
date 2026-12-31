"""Jump ring: second winding or less energy. Study only, no solids. Round coils on their middle line, currents fixed. Writes ring_options.png"""
import math, sys, os; import numpy as np; from scipy.special import ellipk, ellipe
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../source')); import halls
mu, pi = 4e-7*math.pi, math.pi; J = halls.JUMP; R1, A1, W1 = J['R'], .727, 1.377; Y0, Z0 = J['y'], J['z']; FIB1 = 8.98; COLD = W1*2*pi*R1*7      # m2 of winding and fibre in the ring, t of winding
def M(a, b, z): m = 4*a*b/((a+b)**2+z*z); return mu*math.sqrt(a*b)*((2/math.sqrt(m)-math.sqrt(m))*ellipk(m)-2/math.sqrt(m)*ellipe(m))
def L(R, a): return mu*R*(math.log(8*R/(a*math.exp(-.25)))-2)
def B(I, R, r, z):
    r = max(r, 1e-6); al, be = (R-r)**2+z*z, (R+r)**2+z*z; k = 1-al/be; c = mu*I/pi
    return (c*z/(2*al*math.sqrt(be)*r)*((R*R+r*r+z*z)*ellipe(k)-al*ellipk(k)), c/(2*al*math.sqrt(be))*((R*R-r*r-z*z)*ellipe(k)+al*ellipk(k)))
def case(E, q, R2):
    a2 = A1*math.sqrt(q) if q else 1; I = math.sqrt(2*E*1e12/(L(R1, A1)+(q*q*L(R2, a2)-2*q*M(R1, R2, 0) if q else 0)))
    def T(r, z): a = B(I, R1, r, z); b = B(q*I, R2, r, z) if q else (0, 0); return math.hypot(a[0]-b[0], a[1]-b[1])
    s = np.arange(45, 700, 1.); ax = max(x for x in s if T(0, x) > 5e-4); sd = max(x for x in s if T(x, 0) > 5e-4)
    n = sum(T(math.hypot(q_['p'][0], q_['p'][2]-Z0), abs(q_['p'][1]-Y0)) > 5e-4 for q_ in halls.REFUGES); o = dict(E=E, I=I/1e6, ax=ax, sd=sd, ref=n, core=T(0, 0)); d = 1e-3
    o['F1'] = (.5*I*I*(L(R1+d, A1)-L(R1, A1))-q*I*I*(M(R1+d, R2, 0)-M(R1, R2, 0) if q else 0))/d/2/pi/1e6; w = 0
    if q:
        o['F2'] = (.5*(q*I)**2*(L(R2+d, a2)-L(R2, a2))-q*I*I*(M(R1, R2+d, 0)-M(R1, R2, 0)))/d/2/pi/1e6; c = 2*pi*R2; w2 = W1*q; f2 = o['F2']/500; r = math.sqrt((w2+f2)/pi); w = w2*c*7
        o.update(wind=w, fib=f2*c*1.6, dia=2*(r+.12), rest=2*pi*(r+.02)*.04*7.85*c+2*pi*(r+.09)*.04*8.96*c+24*103*(r+.12)/2, k=-q*I*I*(M(R1, R2, .01)-M(R1, R2, 0))*2/1e-4/1e9); o['mass'] = o['wind']+o['fib']+o['rest']
    o['kJ'] = E*1e9/(COLD+w)/1e3; return o
if __name__ == '__main__':
    print(f'{len(halls.REFUGES)} refuges in all; winding of the ring {COLD:,.0f} t'); K = [('ring alone', .61, 0), ('ring alone', .17, 0), ('ring alone', .13, 0), ('two coils', .28, .635), ('two coils', .17, .635), ('two coils', .13, .635)]
    for n, E, q in K: o = case(E, q, 34.5); print(n, {k: round(float(v), 2) for k, v in o.items()})
    o = case(.28, .635, 34.5); R2 = 34.5; ro = o['dia']/2; cl = ro+.44; print(f'over the clamps {2*cl:.2f} m: {38-R2-cl:.2f} to the side walls, {Z0+36-R2-cl:.2f} to the floor, {40-Z0-R2-cl:.2f} to the ceiling, {R2-cl-R1-2.56:.2f} between the clamps')
    l, w, t = 2., 3.2, .06; k1 = 1/(l/(80e9*w*t)+l**3/(12*206e9*t*w**3/12))/1e9; g = 500/165e3*R2-o['F1']/FIB1/165e3*R1; W1_ = 8656+974; f = W1_*9.81e-3*1.35/12
    print(f'link {l} m long, {w} m wide along the ship, two plates of 30: {k1:.1f} MN/mm each, {24*k1:.0f} for 24, needed more than {o["k"]:.2f}; coils move apart by {g*1e3:.0f} mm in radius; weight of ring and hoops {f:.1f} MN in the most loaded link, {f/(w*t):.0f} MPa')
    T = W1_+o['mass']+24*10; print(f'on the saddles {T:,.0f} t, {T*9.81e-3/2:.0f} MN each'); cr = 2*(.9*4-.82*3.92)*7.85*73; print(f'girders of one crane {cr:.0f} t; hook stays {cl+.3+3.2:.1f} m from the plane of the ring')
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as P; from matplotlib.patches import Circle, Rectangle as Re, Wedge
    fig, (a, b) = P.subplots(1, 2, figsize=(17, 9), dpi=110); O, G, N, D = '#e07b39', '#8d99a6', '#3b7dd8', '#222'
    a.add_patch(Re((-38, -36), 76, 76, fc='#f7f7f5', ec=D, lw=2)); a.add_patch(Wedge((0, Z0), R2+ro, 0, 360, width=2*ro, fc=N)); a.add_patch(Wedge((0, Z0), R1+2, 0, 360, width=4, fc=O))
    for i in range(24):
        h = 2*pi*(i+.5)/24; u, v = math.cos(h), math.sin(h); p = [(30.06*u, Z0+30.06*v), ((R2-ro)*u-1.6*v, Z0+(R2-ro)*v+1.6*u)]; a.plot(*zip(*p), color=D, lw=3)
        for r0, r1, wd in ((R1-2.56, R1+2.56, .62), (R2-cl, R2+cl, .62)): c = [(r*u-s*wd*v, Z0+r*v+s*wd*u) for r, s in ((r0, -1), (r1, -1), (r1, 1), (r0, 1))]; a.fill(*zip(*c), color=G)
    for r in (21, 16, 11): a.add_patch(Circle((0, Z0), r, fill=False, ec='#999', lw=2))
    a.add_patch(Re((-2.7, -1.6), 5.4, 6, fc='#fff', ec=D))
    for e in (-1, 1): a.add_patch(Re((33.2 if e > 0 else -38, -.6), 4.8, .6, fc=D)); a.plot([36.6*e, 37.5*e], [35.2, 35.2], color=D, lw=6)
    a.add_patch(Re((-36, 32.5), 72, 4.4, fc='#f2c230', alpha=.45, ec='#b08400')); a.text(0, 38.2, 'crane girders, behind and in front of the coils', ha='center', fontsize=10); a.text(0, -20, 'hoops', ha='center', color='#777'); a.text(0, 5.4, 'main corridor', ha='center', fontsize=9)
    a.set_title('Section across the ship at the ring: orange today\'s ring, blue the second coil, black links'); a.set_xlim(-41, 41); a.set_ylim(-39, 43); a.set_aspect('equal'); a.set_xlabel('m')
    b.add_patch(Re((-262, -36), 72, 76, fc='#f7f7f5', ec=D, lw=2))
    for s in (1, -1):
        b.add_patch(Re((Y0-ro, Z0+s*R2-ro), 2*ro, 2*ro, fc=N)); b.add_patch(Re((Y0-2, Z0+s*R1-2), 4, 4, fc=O)); b.add_patch(Re((Y0-cl, Z0+s*R2-cl), 2*cl, 2*cl, fill=False, ec=G, lw=2))
        for y, r in J['hoops']: [b.add_patch(Re((Y0+d*y-1, Z0+s*(r+.35)-.45), 2, .9, fc='#999')) for d in (-1, 1)]
        yc = Y0+s*(cl+.3+3.2); b.add_patch(Re((yc-2.85, 32.5), 5.7, 4.4, fc='#f2c230', ec='#b08400')); b.plot([yc, yc], [32.5, 24], color='#b08400', lw=2); e = -190.5 if s > 0 else -259.; b.annotate('', (e, 30), (yc, 30), arrowprops=dict(arrowstyle='<->', color='#b08400')); b.text((e+yc)/2, 27.3, 'crane 1' if s < 0 else 'crane 2', ha='center', fontsize=11)
    b.add_patch(Re((-262, -1.6), 72, 6, fc='#fff', ec=D)); b.text(Y0, 1, 'main corridor', ha='center'); b.set_title('Section along the ship: two cranes, one on each side of the ring'); b.set_xlim(-265, -187); b.set_ylim(-39, 43); b.set_aspect('equal'); b.set_xlabel('m, bow to the right')
    P.tight_layout(); P.savefig(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ring_options.png'))
