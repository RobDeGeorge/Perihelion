"""The argon bottle full of lead that came over from the pump column: how hot do the bottle, the cross under it and the four bars get, and do they hold until the lead is hard?
Lumped and first order; strength of S355 when hot after EN 1993-1-2 from memory. LIFE SAFETY: an engineer has to check it.   usage: python lead_gas_bottle_hot.py   prints only"""
import math
import lead_gas as G, lead_exchangers as X
pi = math.pi; SIG = 5.67e-8; EPS = .8; TA = 330.; CPL, LAT, TM = 145., 23e3, 600.6; CPS = 600.                    # hall; lead J/kgK, J/kg, K; steel J/kgK
KY = [(293, 1.), (673, 1.), (773, .78), (873, .47), (973, .23), (1073, .11), (1173, .06), (1273, .04)]            # yield of carbon steel against its cold value
def ky(T): return next(a+(b-a)*(T-t0)/(t1-t0) for (t0, a), (t1, b) in zip(KY, KY[1:]) if T <= t1) if T < 1273 else .04
def run(T0, shield):
    r, h = G.RB_+G.TB_, G.Z1-G.Z0; A = 2*pi*r*h+2*pi*r*r; V = pi*G.RB_**2*h*.93; M = V*10300.; W = M*9.81*1.1; T = T0; Tb = Tc = TA; t = 0.; dt = 2.; frozen = 0.; out = dict(M=M/1e3, bar=0., cross=0., t_bar=0., t_cross=0.); first = {}
    mb = 7850*CPS*.06/4; mc = 7850*CPS*.0125                                                    # J/m2K of a bar of 60 mm and of a flange of the cross
    while frozen < 1. and t < 40*3600:
        Tw = T-25. if T > TM else TM                                                          # wall a little colder than the lead; while it freezes, at the melting point
        q = A*(EPS*SIG*(Tw**4-TA**4)+6.*(Tw-TA))
        if T > TM: T -= q*dt/(M*CPL)
        else: frozen += q*dt/(M*LAT)
        Tb += (EPS*SIG*(.30*Tw**4+.70*TA**4-Tb**4)-8.*(Tb-TA))*dt/mb                           # a bar 0.45 m from the wall sees it under about a third of its view
        f = .034/.10*(Tw-Tc) if shield else EPS*SIG*(Tw**4-Tc**4)*.9+2e3*(Tw-Tc)*.05           # the cross under the bottom: bare, it sees the bottom and the skirt stands on it; with 100 mm of board between, almost nothing comes
        Tc += (f-EPS*SIG*(Tc**4-TA**4)*.5-8.*(Tc-TA))*dt/mc; t += dt
        if Tb > out['bar']: out['bar'], out['t_bar'] = Tb, t
        if Tc > out['cross']: out['cross'], out['t_cross'] = Tc, t
        for lim in (900., 700.):
            if T <= lim and lim not in first: first[lim] = t
        hoop = (10300.*9.81*1.1*h+.1e6)*r/G.TB_/1e6; lim_w = 355.*ky(Tw)
        if 'wall' not in out and hoop > lim_w: out['wall'] = (t, Tw, hoop, lim_w)
        if hoop <= lim_w and 'wall' in out and 'wall_ok' not in out: out['wall_ok'] = t
    out |= dict(hard=t, t900=first.get(900.), t700=first.get(700.), W=W); return out
if __name__ == '__main__':
    bars = (104e3+1e3)*9.81*1.1/4/(pi*.03**2)/1e6; beams = 297./1.35                                # MPa without factor, from lead_gas.py
    for T0, nm in ((X.TC, 'lead from the cold side'), (X.TH, 'lead as hot as it gets')):
        for shield in (False, True):
            o = run(T0, shield); kb, kc = ky(o['bar']), ky(o['cross'])
            print(f"   {nm}, {T0:.0f} K, {o['M']:.0f} t, {'100 mm of board between bottle and cross' if shield else 'as drawn'}:")
            print(f"      lead under 900 K after {o['t900']/60:.0f} min, under 700 K after {o['t700']/3600:.1f} h, hard all through after about {o['hard']/3600:.0f} h (crust not counted: longer)")
            print(f"      bars at most {o['bar']:.0f} K after {o['t_bar']/60:.0f} min: {bars:.0f} MPa of {355*kb:.0f}   {'hold' if bars < 355*kb/1.1 else 'DO NOT HOLD'}")
            print(f"      cross at most {o['cross']:.0f} K after {o['t_cross']/60:.0f} min: {beams:.0f} MPa of {355*kc:.0f}   {'holds' if beams < 355*kc/1.1 else 'DOES NOT HOLD'}")
            w = o.get('wall'); print(f"      wall of the bottle at the bottom: {w[2]:.0f} MPa from the weight of the lead, steel at {w[1]:.0f} K bears {w[3]:.0f}: GIVES WAY at once, and is too weak for {o.get('wall_ok', o['hard'])/60:.0f} min" if w else '      wall of the bottle holds')
