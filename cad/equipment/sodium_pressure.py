"""Sodium loops of the turbine generators: pressure at every height and stress in the walls of our own parts (cooler, pipe on the set, radiator). Hand formulas.
usage: python sodium_pressure.py"""
from kit import *
import radiator as R, gas_loop as GL
RHO_C, TOP, LOW, G1 = 909., 147.88, -31.5, 1.10*9.81      # cold sodium at 452 K, kg/m3; top of the hot panels; lowest sodium in the vessel; set S counts 1.10 g
HEAD, GAS = 4.7, 1.5                                      # bar: pump (41 kW of set E, .65 x .93, 52 L/s); gas over the sodium at the top, assumed
SHUT = 2*RHO_C*500*1.55/5/1e5; PUSH = RHO_C*.5*150/1e5    # bar: valves shut in 5 s, 500 m of loop at 1.55 m/s, twice the mean; drive 0.5 m/s2 along 150 m
def bar(z, trip=1): return GAS+RHO_C*G1*(TOP-z)/1e5+HEAD+trip*(SHUT+PUSH)
LIM = 90.                                                 # MPa, membrane, 304L at 672 K, from memory of the ASME table; bending of flat plates 1.5 times
def main():
    ok = 1
    print(f'valve {SHUT:.1f}, drive {PUSH:.1f} bar'); [print(f'  {n:34s} z {z:7.1f}  runs {bar(z, 0):5.1f}  with trip {bar(z):5.1f} bar') for n, z in (('cooler, lowest', LOW), ('sodium pipes on the set', -28.9), ('pump on the roof', 86.), ('foot of the radiator', 93.6), ('top of the radiator', TOP))]
    pc, pf, pt_ = bar(LOW)/10, bar(93.6)/10, bar(TOP)/10; F = GL.FIN; wn = F['pna']-.0002; e_ = 1-2*(R.RT+.0005)/(4*R.PT_)
    T = [('cooler, sheet, gas side empty', .5*pc*(wn/F['sheet'])**2, 80.), ('cooler, ribs pulled', pc*wn/.0002, 80.), ('pipe DN200 on the set', pc*.1032/.0063, LIM), ('header pipe DN200', pf*(R.PH-.0063)/.0063, LIM), ('bellows, wall 3 mm', pf*(R.PH-.011)/.003, LIM), ('branch', pf*.035/.003, LIM), ('tube 25 x 2.5', pf*R.RT/R.TT, LIM), (f'manifold, between holes ({e_:.2f})', pf*(R.RM-.004)/.004/e_, LIM), (f'manifold, flat end {1e3*R.CAP:.0f} mm', .75*pf*((R.RM-.004)/R.CAP)**2, 1.5*LIM)]
    for n, s, l in T: good = s <= l; ok &= good; print(f"  {'ok  ' if good else 'FAIL'} {n:40s} {s:5.0f} MPa of {l:.0f}, holds {(pc if 'cooler' in n or 'set' in n else pf)*10*(l/s):.0f} bar")
    print(f'  push of the pressure on a bellows: {pf*1e3*pi*R.PH**2:.0f} kN'); print('failed:', 'none' if ok else 'see above')
if __name__ == '__main__': main()
