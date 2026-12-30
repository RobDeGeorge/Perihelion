"""First-order check of the helium machines that cool the tanks: flow, power, heat exchangers. Ideal gas, 200 to 1,600 kPa as set M.
One warm turbine on a part x of the flow, two cold turbines in series with a tank coil after each. Assumed: turbines 75 %, compressor 55 % of isothermal (set M), 2 % pressure loss a side ignored.
python helium_cycle.py   needs places_mech.json"""
import json, os, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CP, R = 5.193, 2.077; TW, T0, ETA = 315., 318., .75      # K: helium after the water cooler; heat given off (set M)
COLD = dict(H2=(19., 14.5, 13.8), O2=(87., 58., 54.4))                                          # K: helium leaves the coil; lowest it may enter (own margin); the liquid freezes
drop = lambda T, r: T*ETA*(1-r**-.4)
def cycle(T_out, T_min, ntu_max, pr=8.):
    """least flow for 1 kW: grid over the split, the warm turbine and the approach at the cold end"""
    best = None
    for x in np.arange(0, .61, .02):
        for Ta in ([0.] if x == 0 else np.geomspace(T_out*1.3, 250, 40)):
            for dc in np.geomspace(T_out*.01, T_out*.3, 24):
                Ti = T_out+dc
                for r1 in (1.6, 2., 2.4, 2.83, 3.2, 4., 5.):
                    a = drop(Ti, r1); T1 = Ti-a; b = drop(T_out, pr/r1); T2 = T_out-b
                    if min(T1, T2) < T_min: continue
                    q = (1-x)*(T_out-T1+b)*CP; Tl = T_out
                    if q <= 0: continue
                    if x == 0: n = [(TW-Ti)/dc]
                    else:
                        Tx = Ta-drop(Ta, pr)                                              # exhaust of the warm turbine joins the return
                        # cold exchanger, balanced (1-x): return leaves at Tx; feed enters at Tx+dc
                        Tb = Tx+dc
                        if Tx <= Tl or Tb >= Ta: continue
                        n3 = (Tx-Tl)/dc; Tr = Tx+(1-x)*(Ta-Tb)                               # middle exchanger: feed (1-x), return 1
                        d1, d2 = Ta-Tr, dc
                        if d1 <= .2: continue
                        lm = d1 if abs(d1-d2) < 1e-6 else (d1-d2)/math.log(d1/d2); n2 = (1-x)*(Ta-Tb)/lm; n1 = (TW-Ta)/d1; n = [n1, n2, n3*(1-x)]
                    if sum(n) > ntu_max: continue
                    if best is None or q > best['q']: best = dict(q=q, x=x, Ta=Ta, dc=dc, r1=r1, T1=T1, T2=T2, Ti=Ti, ntu=sum(n))
    return best
def machines(ntu=60.):
    D = json.load(open(f'{HERE}/places_mech.json')); o = []; C = {g: cycle(*COLD[g][:2], ntu) for g in COLD}
    for m in D['helium']:
        c = C[m['gas']]; f0 = m['flow']/m['n']; f = m['cap']/c['q']; w = R*300*math.log(8)/.55; o.append(dict(m, f0=f0, f=f, kw1=f*w, t_in=COLD[m['gas']][0]-m['cap']/f0/CP, ua=f*CP*c['ntu'], c=c, carnot=m['cap']/(f*w)*(T0/COLD[m['gas']][0]-1)))
    return o
if __name__ == '__main__':
    for n in (30, 45, 60, 90, 150):
        print(n, {g: (lambda c: c and f"{c['q']:.1f} kJ/kg, power {R*300*math.log(8)/.55/c['q']:.1f} kW per kW")(cycle(*COLD[g][:2], n)) for g in COLD})
    M = machines()
    for m in M: print(m['hall'], m['gas'], f"{m['n']} x {m['cap']} kW: set M {m['f0']:.4f} kg/s, {m['kw']:.0f} kW each, helium would enter the coil at {m['t_in']:.1f} K (the liquid freezes at {COLD[m['gas']][2]} K); this cycle {m['f']:.4f} kg/s, {m['kw1']:.0f} kW each, {m['carnot']*100:.0f} % of Carnot, exchangers {m['ua']:.0f} kW/K;", {k: round(float(v), 2) for k, v in m['c'].items()})
    print('connected', round(sum(m['kw']*m['n'] for m in M)), '->', round(sum(m['kw1']*m['n'] for m in M)), 'kW; mean', round(sum(m['run'] for m in M)), '->', round(sum(m['run']*m['kw1']/m['kw'] for m in M)), 'kW')
