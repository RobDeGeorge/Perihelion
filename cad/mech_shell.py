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
def last(): return min(cool(n, True).ice for n in PART)
if __name__ == '__main__':
    for n in PART: a, b, c = cool(n), cool(n, True), cool(n, True, 5.); print(f'{n:24s} blowers until day {a.off:.1f} / {b.off:.1f}; freezes day {a.ice:.1f} / {b.ice:.1f}; all off on day 5, bad: {c.ice:.1f}; K day 10 {a.ten} {b.ten}')
