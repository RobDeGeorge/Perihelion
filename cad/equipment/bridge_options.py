"""Bridge between the twin ships: buckling of a half that stands on its foot, least pull at the feet of one that hangs, forces and times. Study only. Half 859 m, 0.105 rad/s."""
import numpy as np
from scipy.linalg import eigh
w=.105; L=859.
def crit(EI,m,a,plane=False,top=False,n=120):   # factor on the load at which a tube fixed at the foot buckles; a(x) towards the foot
    h=L/n; K=np.zeros((2*n+2,)*2); G=K.copy(); x=(np.arange(n)+.5)*h; N=np.array([np.sum(m*a(x[i:]))*h for i in range(n)])
    for i in range(n):
        k=EI/h**3*np.array([[12,6*h,-12,6*h],[6*h,4*h*h,-6*h,2*h*h],[-12,-6*h,12,-6*h],[6*h,2*h*h,-6*h,4*h*h]]); g=N[i]/30/h*np.array([[36,3*h,-36,3*h],[3*h,4*h*h,-3*h,-h*h],[-36,-3*h,36,-3*h],[3*h,-h*h,-3*h,4*h*h]])
        if plane: g=g+m*w*w*h/420*np.array([[156,22*h,54,-13*h],[22*h,4*h*h,13*h,-3*h*h],[54,13*h,156,-22*h],[-13*h,-3*h*h,-22*h,4*h*h]])
        j=slice(2*i,2*i+4); K[j,j]+=k; G[j,j]+=g
    f=[i for i in range(2,2*n+2) if not(top and i==2*n)]; e=eigh(G[np.ix_(f,f)],K[np.ix_(f,f)],eigvals_only=True); return 1/e[-1]
near=lambda x:w*w*(L-x); w2=w/4; far=lambda x:w2*w2*(L-x+900)
for t in (.008,.012,.02):
    I=np.pi*4.95**3*t; EI=206e9*I; own=np.pi*9.9*t*7.85
    print(f'steel {t*1e3:.0f} mm, {own:.1f} t/m alone: factor at 5 t/m, 1.8 km, free top: {crit(EI,5000,near):.2f}, in the plane of the turn {crit(EI,5000,near,True):.2f}; top held {crit(EI,5000,near,True,True):.2f}; at 3.6 km free {crit(EI,5000,far):.2f}; foot stress {5000*w*w*L*L/2/(np.pi*9.9*t)/1e6:.0f} MPa')
print('weight of half on the foot, 5 t/m: %.1f MN; 2 t/m %.1f'%(5e3*w*w*L*L/2/1e6,2e3*w*w*L*L/2/1e6)); r=np.linspace(0,L,200); M=250e3
T=M*w*w*r+2000*w*w*(L*L-r*r)/2; print('haul line max %.1f MN'%(T.max()/1e6)); print('pressure end force %.1f MN, air %.0f t'%(np.pi*25*.1013,np.pi*4.8**2*L*1.2/1e3))
for v in (.25,.5): print('haul at',v,'sideways bow about %.1f m, %.0f min'%(2000*2*w*v*L*L/8/(8.1e6/2),L/v/60))
w=.105; L=859.; n=800; h=2*L/n; r=np.linspace(-L,L,n+1); rm=(r[1:]+r[:-1])/2
def lam(Tf,m,M):
    T=m*w*w*(L*L-rm**2)/2+Tf; K=np.diag(np.r_[T,0]+np.r_[0,T])/h-np.diag(T,1)/h-np.diag(T,-1)/h; G=np.full(n+1,m*h); G[n//2]+=M
    i=slice(1,n); return eigh(K[i,i],np.diag(G[i]),eigvals_only=True,subset_by_index=[0,0])[0]/w/w     # > 1 is steady
for m,M in ((2000.,500e3),(2500.,500e3),(5000.,500e3)):
    lo,hi=1e3,1e9
    for _ in range(50): mid=(lo*hi)**.5; lo,hi=(lo,mid) if lam(mid,m,M)>1 else (mid,hi)
    print(f'{m/1e3} t/m, hub {M/1e3:.0f} t: weight of half {m*w*w*L*L/2e6:.1f} MN, least pull at each foot {hi/1e6:.2f} MN; with twice that lambda {lam(2*hi,m,M):.2f}, period {2*np.pi/w/np.sqrt(max(1e-9,lam(2*hi,m,M)-1)):.0f} s')
# lift of 10 t at 5 m/s, sideways, on the pair with foot pull F: bow in the middle of a half
for F in (6e6,8e6,12e6): 
    m,M=2000.,500e3; T=m*w*w*(L*L-rm**2)/2+F; K=np.diag(np.r_[T,0]+np.r_[0,T])/h-np.diag(T,1)/h-np.diag(T,-1)/h; G=np.full(n+1,m*h); G[n//2]+=M; A=K-w*w*np.diag(G); i=slice(1,n); f=np.zeros(n+1); f[n//4]=10e3*2*w*5; f2=np.full(n+1,.02*m*h); print(F/1e6,'lift bow %.2f m'%np.abs(np.linalg.solve(A[i,i],f[i])).max(),'hub pull at middle %.1f MN'%(T.max()/1e6),'lambda %.2f'%lam(F,m,M))
P=2*np.pi*25; 
print('air: hoop %.0f kN/m, end pull %.1f MN'%(101.3*5,.1013*np.pi*25)); m_=dict(fabric=31.4*20,rings=1500/6,ropes_power_lights=500,margin=600); print(m_,sum(m_.values()))
Tr=1.35*(8.1e6+12e6); print('ropes for %.0f MN at 500 MPa: %.3f m2, %.0f kg/m of aramid'%(Tr/1e6,Tr/5e8,Tr/5e8*1450))
