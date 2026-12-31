"""Lead that stays in the loops after a stop: how long the emergency blowers of the shells have to run, and when the first pipe freezes. One lump of lead with its lining for each part, heat only outwards. By hand and first order."""
import math, functools; from mech_plant import N
TF, TH, LIM, TG = 600.6, 313., 823., 640.      # K: lead freezes; hall; steel for life (3D CAD set); gas of the blowers, never colder, so that no pipe freezes from its wall
# bore radius, linings, brick, steel, fibre as in equipment/lead_exchangers.py; K at the stop; share of the bore that is lead; more heat in tubes J/K m
PART = {'Hot pipe': ((.60, .65, .85, .90, 1.27), 1560., 1., 0.), 'Cold pipe': ((.60, .65, .85, .90, 1.27), 1200., 1., 0.), 'Pump column': ((.89, .95, 1.15, 1.21, 1.62), 1200., .93, 0.), 'Exchanger, upper half': ((1.90, 2.00, 2.20, 2.28, 2.65), 1560., .46, 9.7e6), 'Exchanger, lower half': ((1.90, 2.00, 2.20, 2.28, 2.65), 1250., .46, 9.7e6)}
def cool(n, bad=False, by=None):
    """blowers on a part until its steel stays under LIM without gas (or until day `by`): day they stop, day the lead begins to freeze, K on day 10. bad: brick 0.5, fibre 0.13 W/mK, a quarter more loss at feet and probes"""
    r, T, sh, ex = PART[n]; kb, kw, br = (.5, .13, 1.25) if bad else (.35, .10, 1.); ln = lambda a, b, k: math.log(b/a)/2/math.pi/k; Rb = ln(r[1], r[2], kb)+ln(r[0], r[1], 28.); Rh = (ln(r[3], r[4], kw)+1/(8*2*math.pi*r[4]))/br
    C = sh*math.pi*r[0]**2*1e4*145+ex+math.pi*(r[1]**2-r[0]**2)*3100*1200+.5*math.pi*(r[2]**2-r[1]**2)*1300*1050; t = 0.; off = None; o = N(ten=None)
    while T > TF and t < 200*86400:
        if off is None and ((by is None and TH+(T-TH)*Rh/(Rb+Rh) < LIM) or (by is not None and t >= by*86400)): off = t
        T -= 600*((T-TG)/Rb if off is None else (T-TH)/(Rb+Rh))/C; t += 600
        if o.ten is None and t >= 864000: o.ten = T
    o.off, o.ice = (off or 0)/86400, t/86400; return o
def valve():
    """a dump valve without its heaters, from 750 K: kW lost, days until its lead begins to freeze (equipment/lead_dump.py: 5.5 kW, 58 h or more)"""
    return N(kw=5.5, day=58/24., all=22.)
def drain(n=3, plates=.0):
    """dump with n pipes open: minutes until the reactor, the exchangers and the pump columns have run out, and t that stay under the cold pipes. Three levels a loop: exchangers over the cold pipe (z -7.65), column, reactor; loss of the way 8 and 12 times the speed head (pump wheel at rest)"""
    A = math.pi*.6**2; ar, ae, ac = 770/43., 230/20.7, 2.4; zr, ze, zc = 15., 13., 13.; t = 0.; o = N(reactor=None, loops=None, stay=8*10.*10.); f = lambda dh, k: math.copysign(A*math.sqrt(2*9.81*abs(dh)/k), dh)
    while t < 3600 and (zr > -27.9 or zc > -17.9 or ze > -7.6):
        q1 = f(ze-max(zc, -7.65), 8) if ze > -7.6 else 0.; q2 = f(zc-max(zr, -18.05), 12) if zc > -17.9 or zr > zc else 0.; out = .6*n*math.pi*.04*math.sqrt(2*9.81*max(0., zr+29.5)) if zr > -27.9 else 0.; dt = .05
        ze -= q1*dt/ae; zc += (q1-q2)*dt/ac; zr += (4*q2-out)*dt/ar; t += dt
        if o.loops is None and zc <= -17.8 and ze <= -7.5: o.loops = t/60
    o.all = t/60; return o
WAIT = N(signal=5, valve=10)      # s: two of three signals; magnets off, flaps open (3D CAD set says at once, 10 s taken)
def calm(t, u=.6, h=.27, c=.004): return 1/(1/u+c*t/h)      # m/s that the lead still moves t s after the last has come, friction on the floor only
def last(): return min(cool(n, True).ice for n in PART)
if __name__ == '__main__':
    for n in (4, 3, 2): q = drain(n); print(n, 'pipes: all out', round(q.all, 1), 'min, loops', q.loops and round(q.loops, 1))
    print([round(calm(t), 2) for t in (0, 60, 180, 300)])
    for n in PART: a, b, c = cool(n), cool(n, True), cool(n, True, 5.); print(f'{n:24s} blowers until day {a.off:.1f} / {b.off:.1f}; freezes day {a.ice:.1f} / {b.ice:.1f}; all off on day 5, bad: {c.ice:.1f}; K day 10 {a.ten} {b.ten}')
