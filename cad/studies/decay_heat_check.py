"""Check of the heat of the reactor after a stop. Coefficients of ANSI/ANS-5.1-1979, table 7 (U-235, thermal fission), as printed in the program github.com/ccclin/decay_heat_with_nuclear, thermal_data.rb; the standard itself was not seen.   run: python decay_heat_check.py"""
import re, math
from scipy.optimize import brentq
A = [0.65057, 0.51264, 0.24384, 0.1385, 0.05544, 0.022225, 0.0033088, 0.00093015, 0.00080943, 0.00019567, 3.2535e-05, 7.5595e-06, 2.5232e-06, 4.9948e-07, 1.8531e-07, 2.6608e-08, 2.2398e-09, 8.1641e-12, 8.7797e-11, 2.5131e-14, 3.2176e-16, 4.5038e-17, 7.4791e-17]
L = [22.138, 0.51587, 0.19594, 0.10314, 0.033656, 0.011681, 0.003587, 0.001393, 0.0006263, 0.00018906, 5.4988e-05, 2.0958e-05, 1.001e-05, 2.5438e-06, 6.6361e-07, 1.229e-07, 2.7213e-08, 4.3714e-09, 7.578e-10, 2.4786e-10, 2.2384e-13, 2.46e-14, 1.5699e-14]
P=3276.; R=.62; l1,l2,E1,E2=4.91e-4,3.41e-6,.474,.419
Q=200.
f=lambda s:sum(a/l*math.exp(-l*s) for a,l in zip(A,L)); F=lambda s:sum(a/l/l*(1-math.exp(-l*s)) for a,l in zip(A,L))
def g(s): return E1*R*math.exp(-l1*s)+E2*R*(l1/(l1-l2)*math.exp(-l2*s)-l2/(l1-l2)*math.exp(-l1*s))
def Gi(s): e=lambda l:(1-math.exp(-l*s))/l; return E1*R*e(l1)+E2*R*(l1/(l1-l2)*e(l2)-l2/(l1-l2)*e(l1))
if __name__ == '__main__': print(len(A),len(L),'P(0)/fission MeV',f(0))
if __name__ == "__main__":
  for nm,ac,k in (('fission products only',0,1.),('with U239/Np239',1,1.),('with those, +2% capture, +2 sigma 4%',1,1.06)):
    H=lambda s:P*k*(f(s)+ac*g(s))/Q; J=lambda s:P*k*(F(s)+ac*Gi(s))/Q/1e3
    print(nm,[(s,round(H(s),1),round(H(s)/P*100,2),round(J(s))) for s in (1,10,60,600,1500,3600,86400,259200,864000,2592000)])
    for q in (50,56,100): z=brentq(lambda s:H(s)-q,1,1e6); print('  takes',q,'MW:',round(z/60,1),'min, store',round(J(z)-q*z/1e3,1),'GJ')
