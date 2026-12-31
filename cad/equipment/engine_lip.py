"""Heat on the liner of the shrouds from the thin edge of the jets, with the chambers swung for steering and one of them out. Asked by the Captain.
Jet: far field of a nozzle with a layer of slow gas at its wall (Simons; formula from memory, so good to a factor of about two). Heat: full stop of the gas on a cold wall. usage: python engine_lip.py"""
import math, numpy as np, engine_calc as Q
g = Q.G; R_ = 8.314/.0134; M = Q.mach(100); nu = lambda M: math.sqrt((g+1)/(g-1))*math.atan(math.sqrt((g-1)/(g+1)*(M*M-1)))-math.atan(math.sqrt(M*M-1)); TM = math.pi/2*(math.sqrt((g+1)/(g-1))-1)-nu(M)+math.radians(8); UL2 = 2*g/(g-1)*R_*Q.T0; k = (g-1)/(g+1); LAYER = .065; ARM = 3.22
def plume(dl=LAYER):
    t0 = TM*(1-2/math.pi*(2*dl)**k); f0 = lambda t: math.cos(math.pi*t/2/TM)**(2/(g-1)) if t < TM else 0.; b = math.sqrt((g+1)/(g-1))*(2/.75)*(1/(2*dl))**k; T = np.linspace(0, math.pi, 4000); f = np.array([f0(t) if t < t0 else f0(t0)*math.exp(-b*(t-t0)) for t in T]); return T, Q.MD*f/(np.trapezoid(f*np.sin(T), T)*2*math.pi)      # kg/s per solid angle
T_, F_ = plume()
rl = lambda y, r: r*(.50+((y+4)/36-.45)*.88 if (y+4)/36 < .70 else .72+((y+4)/36-.70)*.10/.14 if (y+4)/36 < .84 else .82+((y+4)/36-.84)*.23/.16)      # y behind the block
def heat(P, r, y, a, sw=0., to=0., aft=0.):
    """kW/m2 on the liner at y, angle a; all chambers of P swung by sw towards the direction to, and moved aft"""
    w = rl(y, r); s = (rl(min(y+.05, 31.99), r)-rl(y-.05, r))/.1; c = 1/math.hypot(1, s); ax = np.array([math.sin(sw)*math.cos(to), math.cos(sw), math.sin(sw)*math.sin(to)]); q = 0
    for x, z in P: e = np.array([x, 25.78+aft, z])+ax*ARM; d = np.array([w*math.cos(a), y, w*math.sin(a)])-e; L = np.linalg.norm(d); d /= L; q += np.interp(math.acos(min(d@ax, 1)), T_, F_)/L**2*max((d[0]*math.cos(a)+d[2]*math.sin(a)-d[1]*s)*c, 0)*UL2/2e3
    return q
glow = lambda q, eps=.8: (q*1e3/5.67e-8/eps)**.25
AFT = dict(main=-4.7, small=1.5)                                                        # exits: y -497 less this
SMALL = (11., [(4., 0.), (-4., 0.)]); MAIN = (29., [(9*math.cos(i*math.pi/3), 9*math.sin(i*math.pi/3)) for i in range(6)]); LIGHT = {'small': 3., 'main': 1.}      # kW/m2 at the lip from the light of the jets, by hand
IRIS = 24.8                                                                                 # hinges of the ship model's iris, y -492.8; open to .64 of the bell radius, leaves reach .10 of it further aft
def edge(P, r, dy, a, sw=0., aft=0.):
    """kW/m2 on the inner edge of the open iris, face on to the gas, dy behind the hinges"""
    q = 0; ax = np.array([math.sin(sw)*math.cos(a), math.cos(sw), math.sin(sw)*math.sin(a)])
    for x, z in P: d = np.array([.64*r*math.cos(a), IRIS+dy, .64*r*math.sin(a)])-np.array([x, 25.78+aft, z])-ax*ARM; L = np.linalg.norm(d); d /= L; q += np.interp(math.acos(max(min(d@ax, 1), -1)), T_, F_)/L**2*UL2/2e3
    return q
if __name__ == '__main__':
    A_ = np.linspace(0, 2*math.pi, 73); Y_ = (31.95, 31.5, 31., 30., 28., 26.); mx = lambda f: max(f(a) for a in A_)
    def line(nm, P, r, aft, iris):
        for wh, L in (('all', P), ('one out', P[1:])):
            for sw in (0, 3, 6):
                q = max(mx(lambda a: heat(L, r, y, a, math.radians(sw), a, aft)) for y in Y_ if y > 29+aft+.2)+LIGHT[nm]; o = f'liner {q:6.0f} kW/m2 {glow(q):5.0f} K, with twice the heat {glow(2*q):5.0f} K'
                if iris: q = max(mx(lambda a: edge(L, r, d*r, a, math.radians(sw), aft)) for d in (0, .03, .06, .10)); o += f' | edge of the iris {q:6.0f} kW/m2 {glow(q/2):5.0f} K, twice {glow(q):5.0f} K'
                print(f'   {wh:7s} swung {sw} deg: {o}')
    print('Main bells as built, exits y -492.3, six on 9 m'); line('main', *MAIN[::-1], AFT['main'], True)
    print('Main bells, six on 12 m'); line('main', [(x*4/3, z*4/3) for x, z in MAIN[1]], 29., AFT['main'], True)
    print('Small bells as built, exits y -498.5'); line('small', *SMALL[::-1], AFT['small'], False)
    print('Small bells, exits y -492.3, before the iris'); line('small', *SMALL[::-1], -4.7, True)
    print('Small bells, exits y -492.3, 1.4 m from the axis'); line('small', [(1.4, 0.), (-1.4, 0.)], 11., -4.7, True)
