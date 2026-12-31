"""Screen SC1 between the hot forward wall of the cistern (y -304, z -48 to -36) and the oxygen lines under the lower oxygen room. Long slot, 1 m of its length: wall, screen, open below to the cold hull. Radiation and conduction only: no fan, no rising gas, so it counts without gravity too.   run: python struct_screen.py"""
import math, numpy as np
from struct_float import run as wall
SB = 5.67e-8; H, B, GAP, HUL = 12., 20., 3.5, 20.
def slot(q_of, eps=.8, Tc=230., d=.15, k=.04, To=250., n=24):
    """wall in n strips gets q_of(T) W/m2 through the lining; screen in n strips loses k/d to the oxygen side at To; both see each other and the slot's lower end at Tc. Crossed strings, grey by iteration"""
    z = np.linspace(0, H, n+1); m = (z[1:]+z[:-1])/2; h = H/n; D = lambda a, b: math.hypot(GAP, a-b)
    F = np.array([[(D(z[i], z[j+1])+D(z[i+1], z[j])-D(z[i], z[j])-D(z[i+1], z[j+1]))/2/h for j in range(n)] for i in range(n)]); Fe = np.array([(math.hypot(GAP, 0)*0+(z[i+1]-z[i])+math.hypot(GAP, z[i])-math.hypot(GAP, z[i+1]))/2/h for i in range(n)])          # strip to strip opposite; strip to the open lower end
    Ft = 1-F.sum(1)-Fe; W = np.full(n, 400.); S = np.full(n, 350.); Jw, Js = SB*W**4, SB*S**4
    for _ in range(6000):
        Gw = F@Js+Fe*SB*Tc**4+Ft*(Jw+Js)/2; Gs = F@Jw+Fe*SB*Tc**4+Ft*(Jw+Js)/2          # upper end closed: gives back what comes
        qw = eps*(SB*W**4-Gw)-q_of(W); qs = eps*(SB*S**4-Gs)+k/d*(S-To); W -= .3*qw/(4*eps*SB*W**3+1.); S -= .3*qs/(4*eps*SB*S**3+k/d); Jw, Js = eps*SB*W**4+(1-eps)*Gw, eps*SB*S**4+(1-eps)*Gs
    return W-273, S-273, k/d*(S-To).mean()
if __name__ == '__main__':
    for TL, To in ((600., 250.), (700., 250.), (800., 250.), (614., 290.), (800., 290.)):          # lead against the whole wall, held at this heat for ever: safe side; M and S have 614 K after 3 days
        W, S_, q = slot(lambda T: (TL-T)/(.05/4+.35/.3), To=To); print(f'lead {TL:.0f} K, oxygen side {To:.0f} K: wall {W.min():.0f} to {W.max():.0f} degC, screen {S_.min():.0f} to {S_.max():.0f}, {q:.0f} W/m2 through 150 mm of its insulation, surface to the oxygen {To-273+q/3.5:.0f} degC (radiation alone)')
    p, s = .027, .5; Z = 1680e3; print('upright HEB 300 every 0.5 m, 304L, 27 kPa over 12 m:', round(p*s*12**2/8*1e9/Z), 'MPa'); print('t', round(120*HUL*(.010*7900+117/.5)/1e3+120*HUL*.15*.12))
