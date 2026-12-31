"""Hot lead pipe over 823 K for days, one emergency blower and a quite bad board inside: stress and how long the steel bears it. First order, by hand; an engineer has to check it.
Steel: 9Cr-1Mo-V-Nb, grade 91, normalised and tempered. PLAIN 9Cr-1Mo (grade 9) is much weaker and not allowed here.
Creep: 94 MPa for 100,000 h at 873 K (ECCC 1995, as a search result quotes it); 166 MPa at 823 K from memory; between them Larson and Miller with C = 20. The tables themselves were not at hand.
usage: python lead_steel_creep.py"""
import math
import lead_exchangers as X
G = 9.81*1.1; ri, ro = X.RP[2], X.RP[3]; r, t = (ri+ro)/2, ro-ri; Z = math.pi*r*r*t
LMP = lambda T, h: T*(20+math.log10(h)); A, B = (math.log10(94), LMP(873, 1e5)), (math.log10(166), LMP(823, 1e5))
def life(s, T, weak=.8*.8):
    """hours to rupture at s MPa and T K; weak: 0.8 for the scatter of the steel, 0.8 for welds"""
    return 10**((A[1]+(math.log10(s/weak)-A[0])*(B[1]-A[1])/(B[0]-A[0]))/T-20)
if __name__ == '__main__':
    lead, full = math.pi*X.RP[0]**2*X.rho(1200.), 0.; own = math.pi*((X.RP[1]**2-X.RP[0]**2)*3100+(ri**2-X.RP[1]**2)*1300+(ro*ro-ri*ri)*7750+(X.RP[4]**2-(ro+.04)**2)*130+(X.RP[5]**2-X.RP[4]**2)*7900); L = max(math.dist(a, b) for q in X.BAYS.values() for a, b in zip(q['hot'], q['hot'][1:]))
    p = X.RO*G*(X.ZREST-X.ZN1)+.1e6; hoop = p*r/t/1e6; M = lambda w: w*G*L*L/8; b1, b0 = M(lead+own)/Z/1e6, M(own)/Z/1e6; s1 = max(hoop, b1+hoop/2)
    print(f'lead inside: {p/1e6:.2f} MPa at the lowest end, hoop {hoop:.0f} MPa; {(lead+own)/1e3:.1f} t/m on {L:.1f} m, held at its ends only: {b1:.0f} MPa, with pressure {s1:.0f}; lead gone: {b0:.0f} MPa')
    for T in (823, 841, 849): print(f'  {T} K inside: at {s1:.0f} MPa {life(s1, T):,.0f} h; at 250 MPa (growth, before it creeps away) {life(250, T):,.0f} h; twice the {s1:.0f} MPa (bends) {life(2*s1, T):,.0f} h')
