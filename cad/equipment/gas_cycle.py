"""Check, not a design: can a closed loop of helium and xenon drive the 5,500 kW generators? Asked by the drawings session: 35 to 40 g/mol, turbine inlet 1,100 K, compressor inlet 480 K, 2 to 4 MPa, 30 % efficiency, heat at 540 to 620 K into sodium that gets 150 K warmer, all inside 6.8 x 2.2 x 2.6 m.
Ideal gas, one shaft, one recuperator. Efficiencies, pressure losses and gas values are assumed (gas values: approximate, from general knowledge). usage: python gas_cycle.py"""
import math
KW, GEN, MECH = 5500., .97, .98; G, k = 5/3, .4; NC, NT = .84, .88                         # generator, bearings and windage; compressor, turbine
MU, LAM = 5.0e-5, .10                                                                      # Pa s and W/mK near 750 K
def cycle(r, T1=480., T3=1100., eps=.93, loss=.06, M=.040, nc=NC, nt=NT, bleed=0.):                       # bleed: share of the gas that cools the turbine and does no work
    cp = 8.314*2.5/M/1e3; T2 = T1*(1+(r**k-1)/nc); rt = r*(1-loss); T4 = T3*(1-nt*(1-rt**-k)); 
    TB = T4; T4 = (1-bleed)*T4+bleed*T2
    if T4 <= T2: return None
    T5 = T2+eps*(T4-T2); T6 = T4-(T5-T2); w = cp*((1-bleed)*(T3-TB)*MECH-(T2-T1)); q = cp*(1-bleed)*(T3-T5); m = KW/GEN/w if w > 0 else 0
    return dict(TB=TB, r=r, eta=w*GEN/q, T2=T2, T4=T4, T5=T5, T6=T6, w=w, m=m, cp=cp, qin=m*q, qout=m*cp*(T6-T1), qrec=m*cp*(T5-T2), ntu=eps/(1-eps))
def best(**a): return max((c for c in (cycle(1.3+.02*i, **a) for i in range(120)) if c), key=lambda c: c['eta'])
def sodium(c, dt=150., pinch=20.): return c['T6']-pinch, c['T6']-pinch-dt                  # hottest and coldest sodium that the gas allows at the warm end
def recuperator(c, p2, d=.0015, sigma=.70, dp=.02, M=.040):
    """core of straight laminar channels, d wide, both sides alike, sigma of the volume is gas: m3, m long, t"""
    p = p2/c['r']*1.02; T = (c['T4']+c['T6'])/2; rho = p*1e6*M/8.314/T; h = 4.1*LAM/d; U = h/2*.95; UA = c['ntu']*c['m']*c['cp']*1e3; A = UA/U; Vg = A*d/4; L = math.sqrt(dp*p*1e6*d*d*Vg*rho/(32*MU*c['m'])); v = c['m']/rho/(Vg/L); lam = 2000*MU/(rho*d); L *= min(1, lam/v); v = min(v, lam);      # the flow has to stay laminar, or the formulas do not hold
    V = 2*Vg/sigma; return dict(A=A, V=V, L=L, Re=rho*v*d/MU, v=v, t=V*(1-sigma)*7.9)
if __name__ == '__main__':
    say = lambda n, c: print(f"{n:46s} r {c['r']:.2f}  eta {c['eta']*100:4.1f} %  {c['m']:5.1f} kg/s  compressor out {c['T2']:.0f} K, turbine out {c['T4']:.0f}, cooler {c['T6']:.0f} to {{T1}} K  heat in {c['qin']/1e3:.1f} MW, out {c['qout']/1e3:.1f}, recuperator {c['qrec']/1e3:.1f}")
    rows = [('as asked', {}), ('weaker machines, 82 and 86 %, loss 8 %', dict(nc=.82, nt=.86, loss=.08)), ('recuperator 0.95', dict(eps=.95)), ('compressor inlet 440 K', dict(T1=440.)), ('compressor inlet 540 K', dict(T1=540.)), ('turbine inlet 1,000 K', dict(T3=1000.)), ('turbine inlet 1,200 K', dict(T3=1200.)), ('1,300 K and 480 K', dict(T3=1300.))]
    for n, a in rows: c = best(**a); say(n, c); hot, cold = sodium(c); print(f"{'':46s} sodium with 150 K: {cold:.0f} to {hot:.0f} K; the cold end must be below {a.get('T1', 480.)-10:.0f}: {'ok' if cold <= a.get('T1', 480.)-10 else 'no'}")
    good = dict(eps=.95, nc=.88, nt=.92, loss=.04); c = best(**good); say('best machines one could hope for', c)
    def need(f, a, b):
        for _ in range(40): m = (a+b)/2; a, b = (m, b) if f(m) < .30 else (a, m)
        return b
    print(f"30 % needs, all else as asked: turbine inlet {need(lambda t: best(T3=t)['eta'], 1100, 2500):.0f} K, or compressor inlet {900-need(lambda x: best(T1=900-x)['eta'], 420, 700):.0f} K")
    print(f"with the best machines: turbine inlet {need(lambda t: best(T3=t, **good)['eta'], 1000, 2500):.0f} K, or compressor inlet {900-need(lambda x: best(T1=900-x, **good)['eta'], 400, 700):.0f} K")
    c = best()
    print('Pressure ratio around the best:', ', '.join(f"{r}: {cycle(r)['eta']*100:.1f} %, {cycle(r)['m']:.0f} kg/s" for r in (1.6, 1.8, 2.0, 2.2, 2.4)))
    for p2 in (3., 4.):
        for d in (.001, .0015, .002): q = recuperator(c, p2, d); print(f"Recuperator {p2:.0f} MPa, channels {d*1e3:.1f} mm: {q['A']:,.0f} m2, core {q['V']:.1f} m3, {q['L']:.2f} m long, {q['t']:.1f} t, Re {q['Re']:.0f}")
    M = .040; p1 = 4./c['r']; rho1 = p1*1e6*M/8.314/480; Q1 = c['m']/rho1; dh = c['cp']*1e3*(c['T2']-480); print(f"Compressor: {Q1:.2f} m3/s in, {dh/1e3:.0f} kJ/kg, {c['m']*dh/1e6:.1f} MW; turbine {c['m']*c['cp']*(1100-c['T4'])/1e3:.1f} MW; speed of sound at inlet {math.sqrt(G*8.314/M*480):.0f} m/s")
    for rpm in (3600, 9000, 12000, 15000):
        for z in (1, 2): u = math.sqrt(dh/z/.65); D = 2*u/(rpm*math.pi/30); ns = rpm*math.pi/30*math.sqrt(Q1)/(dh/z)**.75; print(f"   {rpm:,} rpm, {z} radial wheel{'s' if z > 1 else ''}: tip {u:.0f} m/s, {D:.2f} m, specific speed {ns:.2f}")
    v = 40.; print('Pipes at 40 m/s: ' + ', '.join(f"{n} {2e3*math.sqrt(c['m']/(p*1e6*M/8.314/T)/v/math.pi):.0f} mm" for n, p, T in (('compressor in', p1, 480), ('compressor out', 4., c['T2']), ('turbine in', 3.9, 1100), ('turbine out', p1*1.04, c['T4']))))
    N = 3; print(f"Three sets running: {N*c['qout']/1e3:.1f} MW into sodium; the electrical set has {16.5*(1/.3-1):.1f} MW")
    print('\nWhat could work, 4 MPa:')
    for n, a in (('A  turbine 1,500 K', dict(T3=1500.)), ('B  best machines, turbine 1,250 K', dict(T3=1250., **good))):
        c = best(**a); p1 = 4/c['r']; q = recuperator(c, 4., .0015); q1 = recuperator(c, 4., .001); say(n, c); print(f"   sodium leaves at {c['T6']-20:.0f} K and may warm by {c['T6']-20-460:.0f} K; three sets {3*c['qout']/1e3:.1f} MW; recuperator core {q1['V']:.1f} to {q['V']:.1f} m3, {q1['t']:.0f} to {q['t']:.0f} t; largest pipe {2e3*math.sqrt(c['m']/(p1*1.04e6*.04/8.314/c['T4'])/40/math.pi):.0f} mm; compressor {c['m']*c['cp']*(c['T2']-480)/1e3:.0f} MW")
