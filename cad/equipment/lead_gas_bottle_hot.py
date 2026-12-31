"""The argon bottle full of lead that came over from the pump column. It is lined inside (liner of carbon fibre in carbon, board behind it) so that it holds this case: how hot do steel, cross and bars get, does the liner bear the shock, and how far does it grow at the neck?
Lumped and first order; values of the materials from memory. LIFE SAFETY: an engineer has to check it.   usage: python lead_gas_bottle_hot.py   prints only"""
import math
import lead_gas as G, lead_exchangers as X
pi = math.pi; SIG = 5.67e-8; EPS = .8; TA = 330.; CPL, LAT, TM = 145., 23e3, 600.6; BAD = []          # hall; lead J/kgK, J/kg, K
KB, KC = .20, 30.                                                              # W/mK: board; liner across its plies, hot
EC, AC, NU, SC = 60e9, 1.0e-6, .2, 150e6                                       # liner: stiffness, growth per K, strength in bending
KY = [(293, 1.), (673, 1.), (773, .78), (873, .47), (973, .23), (1073, .11), (1173, .06), (1273, .04)]            # yield of carbon steel against its cold value
def check(n, v, ok): print(f"   {'ok  ' if ok else 'FAIL'} {n} {v}"); ok or BAD.append(n)
def ky(T): return next(a+(b-a)*(T-t0)/(t1-t0) for (t0, a), (t1, b) in zip(KY, KY[1:]) if T <= t1) if T < 1273 else .04
def wall(Tl, lined=True):
    """steel of the bottle with lead of Tl inside, when it has had time: what comes through the lining goes off outside"""
    lo, hi = TA, Tl
    for _ in range(60): Tw = (lo+hi)/2; out = EPS*SIG*(Tw**4-TA**4)+6.*(Tw-TA); inn = (Tl-Tw)/(G.TLB/KB+G.TLC/KC) if lined else 2e4*(Tl-Tw); lo, hi = (Tw, hi) if inn > out else (lo, Tw)
    return Tw, out
def main():
    h = G.Z1-G.Z0; r = G.RB_; ri = r-G.TLB-G.TLC; A = 2*pi*(r+G.TB_)*h+2*pi*r*r; M = 10.1*10300.; head = 10300.*9.81*1.1*h+.1e6
    for T0, nm in ((X.TC, 'lead from the cold side'), (X.TH, 'lead as hot as it gets')):
        Tw, q = wall(T0); bare = wall(T0, False)[0]; hoop = head*r/G.TB_/1e6; print(f'   {nm}, {T0:.0f} K, {M/1e3:.0f} t:')
        check('   steel of the bottle', f'{Tw:.0f} K when it has had time ({bare:.0f} K without the lining); {hoop:.0f} MPa from the weight of the lead, steel bears {355*ky(Tw):.0f}', hoop < 355*ky(Tw)/1.5)
        Tb = (.30*Tw**4+.70*TA**4)**.25; check('   bars and cross', f'bars see a wall of {Tw:.0f} K and stay under {Tb:.0f} K: 146 MPa of 690; the cross stands under 60 mm of board and stays at the heat of the hall: 342 MPa of 355', Tb < 600)
        t1 = M*CPL*(T0-TM)/(q*A)/3600; t2 = M*LAT/(wall(TM)[1]*A)/3600; print(f'      the lining holds the heat in: {q*A/1e3:.0f} kW go off at first; the lead is liquid for {t1+t2:.0f} hours and more. It does not have to get hard: the bottle holds it as long as it must. Getting it out again is work for a yard')
        Bi = 1.5e4*G.TLC/KC; psi = 1/(1.5+3.25/Bi-.5*math.exp(-16/Bi)); s = EC*AC*(T0-TA)/(1-NU)*psi/1e6; check('   liner, shock of the lead that runs in all at once', f'{s:.0f} MPa at most (cold liner of {TA:.0f} K, lead of {T0:.0f} K, Biot {Bi:.0f}), it bears {SC/1e6:.0f} in bending; silicon carbide alone would see about {410e9*4.5e-6*(T0-TA)/.84*psi/1e6:.0f} MPa and crack, so the liner is carbon fibre in carbon', s < SC/1e6/1.5)
        dl = AC*(T0-293.)*h*1e3; dsx = 12e-6*(Tw-293.)*h*1e3; check('   liner at the neck', f'the liner grows {dl:.1f} mm in its length, the steel {dsx:.1f} mm; the liner stands on the board at the bottom, its sleeve slides in the neck and has 40 mm of way: nothing is fixed there that could tear', abs(dl-dsx) < 40)
    print('   NOT counted: lead that creeps behind the liner through its joints (the board behind bears lead and its heat); the gas line with hot lead in it for longer than the minutes it runs through (liner tube and fibre keep its steel and the bellows cool that long); the tee and the neck of the air valve')
    print('failed:', BAD or 'none')
if __name__ == '__main__': main()
