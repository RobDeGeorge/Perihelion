"""Figures of the rear engines: 18 chambers of one type for hydrogen and oxygen 1:6, 0.5 MN each (cad/COORDINATION.md). First order, hand formulas; gas values from general knowledge. usage: python engine_calc.py"""
import math
PC, RT, RE, MD, OF, VEX = 10e6, .0915, .915, 113., 6., 4420.                                # Pa, throat and exit radius, kg/s, oxygen to hydrogen, m/s
MH, MO = MD/(1+OF), MD*OF/(1+OF); CSTAR = PC*math.pi*RT**2/MD; F = MD*VEX; LN, RC = 2.46, .158      # nozzle 80 % of a 15 degree cone; chamber
YI, YC, YT, YE = -.32, -.60, -.76, -.76-LN                                                 # injector face, end of the straight chamber, throat, exit; along the axis, gimbal at 0
G, T0, CPG, MUG, PRG = 1.20, 3550., 4000., 1.0e-4, .55                                     # burnt gas
def contour(n=26, a0=36., a1=8.):
    """inner wall from the injector to the exit: (y, r)"""
    b, e = math.radians(a0), math.radians(a1); xn, rn = .4*RT*math.sin(b), RT*(1+.4*(1-math.cos(b))); xq = (RE-rn+xn*math.tan(b)-LN*math.tan(e))/(math.tan(b)-math.tan(e)); rq = rn+(xq-xn)*math.tan(b)
    q = [((1-t)**2*xn+2*t*(1-t)*xq+t*t*LN, (1-t)**2*rn+2*t*(1-t)*rq+t*t*RE) for t in [(i/n)**1.5 for i in range(n+1)]]
    c = [(YC-(YC-YT)*k/6, RT+(RC-RT)*(1+math.cos(math.pi*k/6))/2) for k in range(7)]; return [(YI, RC)]+c+[(YT-x, r) for x, r in q]
def mach(eps):
    a, b = 1., 30.
    for _ in range(60): m = (a+b)/2; v = (2/(G+1)*(1+(G-1)/2*m*m))**((G+1)/2/(G-1))/m; a, b = (m, b) if v < eps else (a, m)
    return a
def heat(TW=800.):
    """heat into the wall after Bartz, with a wall of TW: highest W/m2, MW into the chamber down to area ratio 20, MW into the rest"""
    h0 = .026/(2*RT)**.2*(MUG**.2*CPG/PRG**.6)*(PC/CSTAR)**.8*(2*RT/.14)**.1; C = contour(); q = [0., 0.]; pk = 0
    for (y0, r0), (y1, r1) in zip(C, C[1:]): r = (r0+r1)/2; f = h0*1.1*(RT/r)**1.8*(T0*.94-TW); pk = max(pk, f); q[r > RT*math.sqrt(20)] += f*2*math.pi*r*math.hypot(y1-y0, r1-r0)/1e6
    return pk, *q
def pumps():
    """pressures from the chamber backwards, power, wheels. Closed cycle: all hydrogen cools, then burns with a little oxygen in one preburner, drives both turbines and goes into the chamber"""
    PR = 1.4; o = {}
    for _ in range(40):
        pin = PC*1.10; pt = pin*PR; ph = pt*1.10+4.5e6; po, pk = PC*1.25, pt*1.25; mb = MH*.65; dh, dO = ph/70/.72, po/1141/.76; W = MH*dh+MO*dO+mb*(pk-po)/1141/.65; mt = MH+mb; w = W/mt; PR = (1-w/(8900*820*.74))**-(1.37/.37)
    wh, wo = 30000*math.pi/30, 10500*math.pi/30; qh, qo = MH/70, MO/1141; uh, uo = math.sqrt(ph/70/2/.55), math.sqrt(po/1141/.50)
    return dict(ph2=ph, po2=po, pb=pt, PR=PR, W=W, Wh=MH*dh, Wo=W-MH*dh, rh=uh/wh, ro=uo/wo, uh=uh, uo=uo, qh=qh, qo=qo, nh=wh*math.sqrt(qh)/(9.81*150)**.75, no=wo*math.sqrt(qo)/(9.81*20)**.75, mb=mb)
def fringe(d, dist):
    """thin edge of the jet on a wall d beside the axis and dist behind the exit: kW/m2 when it meets the wall under the angle of the ray, and the angle"""
    nu = lambda m: math.degrees(math.sqrt((G+1)/(G-1))*math.atan(math.sqrt((G-1)/(G+1)*(m*m-1)))-math.atan(math.sqrt(m*m-1))); lim = min(179., 90*(math.sqrt((G+1)/(G-1))-1)-nu(mach((RE/RT)**2))+8); k = 2/(G-1); f = lambda a: math.cos(math.pi/2*min(a/lim, 1))**k
    I = sum(f(a+.25)*2*math.pi*math.sin(math.radians(a+.25))*math.radians(.5) for a in [i/2 for i in range(int(lim*2))]); a = math.degrees(math.atan2(d, dist)); r = math.hypot(d, dist); return MD/r**2/I*f(a)*.5*VEX**2/1e3, a, lim
if __name__ == '__main__':
    pk, q1, q2 = heat(); P = pumps(); print(f'thrust {F/1e3:.0f} kN, c* {CSTAR:.0f} m/s, exit Mach {mach(100):.1f}, exit pressure {PC*(1+(G-1)/2*mach(100)**2)**(-G/(G-1))/1e3:.1f} kPa; H2 {MH:.1f}, O2 {MO:.1f} kg/s')
    print(f'heat: {pk/1e6:.0f} MW/m2 at the throat, {q1:.1f} MW chamber, {q2:.1f} MW nozzle; hydrogen {30+(q1+q2)*1e3/MH/15:.0f} K after cooling'); print({k: round(v, 3) for k, v in P.items()})
    for n, d, y in (('main, lip', 30.4-12, 3), ('small, lip', 11.55-4, 3), ('small, 1 m behind the exit', 10.3-4, 1)): print(n, 'kW/m2 %.1f at %.0f deg, jet ends at %.0f' % fringe(d, y))
