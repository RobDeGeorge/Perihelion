"""Study behind the insulation of the lead loops (built: outside 0.034, inside 0.20) and size of the emergency blowers: shells of the lead loops with gas of 640 K, with the lead that stays after a dump, and with better insulation inside or outside of the steel.
Same slice of wall as lead_shell_cooling.py, first order; an engineer has to check it.   usage: python lead_insulation.py   writes lead_insulation.csv"""
import csv, math, numpy as np, lead_exchangers as X, lead_shell_cooling as SC
from kit import HERE
pi = math.pi; ln = lambda P: sum(math.dist(p, q) for p, q in zip(P, P[1:])); B = [X.BAYS[b] for b in ('fore', 'aft')]; sp = [2*((q['v'][1][0]-q['v'][0][0])/2-X.RV[3]) for q in B]
cb = X.NT*pi*(X.OD**2-X.BO**2)/4*3100*1200.; ci = 2*pi*.625*.05*3100*1200.; vl = (X.ZGH-X.ZGC+2*1.4+3.)/2; gp = [2*(abs((-345.6 if q['gas'] < 0 else -354.4)-q['v'][0][1])-X.RV[3]) for q in B]; GP = [.90, .9001, 1.02, 1.05, 1.24]
LEN = [('vessel, upper half', X.RV, cb, X.TH, 2*vl, 2*vl), ('vessel, lower half', X.RV, cb, 1250., 2*vl, 2*vl), ('hot lead pipe', X.RP, 1e3, X.TH, *[ln(q['hot'])+v for q, v in zip(B, sp)]), ('cold lead pipe', X.RP, 1e3, X.TC, *[ln(q['cold'])+v+8.-X.RC[3]*2 for q, v in zip(B, sp)]), ('column', X.RC, ci, X.TC, 34., 34.), ('column, wide top', X.RT, ci, X.TC, 8., 8.), ('gas pipe, hot gas', GP, 10., X.GH, *gp), ('gas pipe, gas back', GP, 10., X.GC_, *gp)]      # as in lead_exchangers.py
# lead that stays: from the upper tube face of the lower plate to the lip of the cold pipe
free = pi*X.RV[0]**2-X.NT*pi*X.OD**2/4; LIP = X.ZN0-X.RP[0]
def stays(low=0.): h = max(0., LIP-low-X.ZB0); return h, h*free*X.rho(1200.)/1e3
def hot(w, T, Tin, dT, kb):
    """hottest spot of the steel where the gas leaves; heat to the gas and to the hall, W/m"""
    x, qg, qh, s = SC.steady(w, T, Tin+dT, kb); rs = w['R'][3]; pitch = .5; rho = X.P_GAS*X.MOL/8.314/(Tin+dT/2); v = qg*pitch/2/SC.CP/dT/rho/(.06*.012); Re = rho*v*.02/6e-5; Nu = max(3.66, .023*Re**.8*.25**.4) if Re > 2300 else 3.66; h = Nu*.10/.02; film = qg*pitch/(2*pi*rs)/(.06*h); fin = qg/(2*pi*rs)*pitch**2/(8*28*(rs-w['R'][2])); return s+film+fin, qg, qh
def bay(i, kb, kw, Tin, m=None, dT=None):
    """one bay with all lead inside; gas flow m kg/s, or its warming dT"""
    old = SC.KW; SC.KW = kw; d = dT or 60.; W = [(SC.W(r, c, SC.KF if n[:3] == 'gas' else None), T, L[i]) for n, r, c, T, *L in LEN]
    for _ in range(40):
        q = [hot(w, T, Tin, d, kb) for w, T, _ in W]; Q = sum(a[1]*l for a, (_, _, l) in zip(q, W))
        if dT: break
        d = .5*d+.5*Q/m/SC.CP
    SC.KW = old; return max(a[0] for a in q), Q, sum(a[2]*l for a, (_, _, l) in zip(q, W)), d
def least(i, kb, kw, Tin, lim):
    a, b = 4., 200.
    for _ in range(30): c = (a+b)/2; a, b = (a, c) if bay(i, kb, kw, Tin, c)[0] < lim else (c, b)
    return b
def warm(w, T, Tin, kb): return Tin+50.+hot(w, T, Tin, 50., kb)[0]-SC.steady(w, T, Tin+50., kb)[3]      # start from the hottest spot, as lead_shell_cooling.py does
def stop(kb, kw, Tin):
    """gas stops: hours to 823 K with the lead inside; after a dump the highest temperature in the end, for each wall; the lower half of the vessel also over the lead that stays"""
    old = SC.KW; SC.KW = kw; o = []
    for n, r, c, T, *L in LEN[:6]:
        w = SC.W(r, c); s = SC.steady(w, T, warm(w, T, Tin, kb), kb)[0]; t = SC.when(SC.run(w, T, s, 80, kb=kb)); o.append((n, t, max(v for _, v in SC.run(w, T, s, 300, .15, kb=kb)), SC.steady(w, T, None, kb)[3]))
    h, t_ = stays(); c = cb+t_*1e3/h*(SC_CP+23e3/600.); w = SC.W(X.RV, c); s = SC.steady(w, 1250., warm(w, 1250., Tin, kb), kb)[0]; o.append((f'vessel over the {t_:.0f} t that stay', SC.when(SC.run(w, 1250., s, 80, kb=kb)), max(v for _, v in SC.run(w, 1250., s, 400, .15, kb=kb)), SC.steady(w, 1250., None, kb)[3])); SC.KW = old; return o
SC_CP = 145.      # J/kgK, molten lead; the heat of freezing spread over the way down to 600 K
CASES = [('as it was: brick 0.35, fibre 0.10', .35, .10), ('better outside: microporous board 0.034 in place of the fibre, same sizes', .35, .034), ('better inside: board that bears the lead behind the brick, 0.20 on the whole', .20, .10), ('better inside, best case: panels between ribs, 0.12 on the whole', .12, .10), ('outside 0.034 and inside 0.20', .20, .034), ('outside 0.034 and inside 0.12', .12, .034)]
MB = (35., 30.)                                                                                    # kg/s of ONE emergency blower, fore and aft bay; two a bay
def blowers(check):
    """steel under 823 K in every case, also when the board inside has got worse (Captain): 0.20 new, 0.275 half way, 0.35 as bad as light brick"""
    for i, b in enumerate(('fore', 'aft')):
        for kb in (.20, .275, .35):
            s, o, t = bay(i, kb, .034, 640., dT=50.), bay(i, kb, .034, 640., MB[i]), bay(i, kb, .034, 640., 2*MB[i]); two = kb == .35; check(f'{b} bay, board inside {kb}: steel in service, on one blower of {MB[i]:.0f} kg/s, on both', f'{s[0]:.0f}, {o[0]:.0f}, {t[0]:.0f} K; heat to the gas {o[1]/1e3:,.0f} kW, gas leaves at {640+o[3]:.0f} K, {s[2]/1e3:.0f} kW to the hall', max(s[0], (t if two else o)[0]) < 823)
    for kb in (.20, .275, .35): q = stop(kb, .034, 640.); a = min((h, n) for n, h, *_ in q if h); d = max((p, n) for n, _, p, _ in q); check(f'nothing runs, board inside {kb}: hours until 823 K', f'{a[0]:.1f} ({a[1]}); lead dumped at once and no gas ever: {d[0]:.0f} K ({d[1]})', a[0] > 4)
if __name__ == '__main__':
    h, t = stays(); print(f'lead that stays in an exchanger: {h:.2f} m high, {free:.2f} m2 free between the tubes, {t:.0f} t; without tubes it would be {h*pi*X.RV[0]**2*X.rho(1200.)/1e3:.0f} t; cold pipe 0.70 m lower: {stays(.7)[1]:.0f} t'); R = []
    for n, kb, kw in CASES:
        print('\n'+n)
        for i, b in enumerate(('fore', 'aft')):
            a = bay(i, kb, kw, 640., dT=50.); s = [bay(i, kb, kw, 640., m) for m in (16., 32.)]; m = least(i, kb, kw, 640., 800.); e = bay(i, kb, kw, 640., m); m5 = least(i, kb, kw, 500., 800.)
            print(f'  {b}: in service {a[1]/1e3:,.0f} kW to the gas, {a[1]/SC.CP/50:.0f} kg/s, {a[2]/1e3:.0f} kW to the hall, hottest {a[0]:.0f} K; one blower of 16 kg/s: gas leaves at {640+s[0][3]:.0f} K, steel {s[0][0]:.0f}; 32 kg/s: {640+s[1][3]:.0f}, steel {s[1][0]:.0f}; needed for 800 K: {m:.0f} kg/s with gas of 640 K, cooler {e[1]/1e3:,.0f} kW ({m5:.0f} kg/s with 500 K)')
            R.append([n, b, f'{a[1]/1e3:.0f}', f'{a[2]/1e3:.0f}', f'{a[0]:.0f}', f'{s[0][0]:.0f}', f'{s[1][0]:.0f}', f'{m:.0f}', f'{e[1]/1e3:.0f}'])
        for n_, t_, pk, ev in stop(kb, kw, 640.): print(f'    no gas, {n_}: 823 K after {t_ and round(t_, 1)} h with the lead in, {ev:.0f} K for ever; dumped at once: {pk:.0f} K in the end')
    with open(f'{HERE}/lead_insulation.csv', 'w', newline='') as f: c = csv.writer(f); c.writerow(['insulation', 'bay', 'kW to the gas', 'kW to the hall', 'steel in service, hottest, K', 'steel with 16 kg/s of 640 K', 'with 32 kg/s', 'kg/s needed for 800 K', 'kW of the cooler']); c.writerows(R)
