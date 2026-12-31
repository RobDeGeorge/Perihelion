"""Twin ships Perihelion and Aphelion: two equal ships on cables, turning round the point between them.
First-order concept study. Changes nothing on the ship. Run: python study/twin/twin.py   (numpy, scipy, trimesh)
Ship axes as in cad/: x starboard, y bow, z up. The spin axis is parallel to y, the cables run along z."""
import csv, json, math, os, sys
import numpy as np, trimesh
from scipy.integrate import solve_ivp
H = os.path.dirname(os.path.abspath(__file__)); R_ = os.path.join(H, '../..'); sys.path.insert(0, R_+'/source')
import halls
G = 9.81; LOW = '--low' in sys.argv      # --low: skin of the convex outline of each block only; without it every wall in the collision model counts, also inner ones. The truth lies between
# ------------------------------------------------ mass of one ship: nobody has worked it out, so this is an estimate
SKIN, FLOOR = 350., 400.                               # kg/m2: hull plate 25 mm, frames and shield panels; floors with steel, services, furniture (3.02 kPa on S-002 and 1 kPa of contents)
I = []                                                 # name, t, box x0 x1 y0 y1 z0 z1, source
def item(n, t, b, src): I.append((n, t, b, src))
S, P, T, J = halls.SHIELD, halls.PROP, halls.TANK, halls.JUMP
item('Water of the shield tank', 167170, (-57, 57, S['y0'], S['y1'], 36, 55), 'COORDINATION.md')
item('Water of the two side tanks', 72000, (-80, 80, T['y0'], T['y1'], T['z0'], T['water']), 'S-131, 36,000 t each')
item('Liquid hydrogen', 8240, (-78, 78, P['y0'], P['y1'], -36, 36), 'COORDINATION.md')
item('Liquid oxygen', 23708, (-39, 39, -300, -278, -36, 36), 'COORDINATION.md')
item('Jump ring, hoops, second winding', 9600+1670, (-30, 30, -232, -220, -28, 31), 'COORDINATION.md')
item('Flywheels', 4800, (-180, 180, -150, -100, -36, -8), 'COORDINATION.md')
sc = trimesh.load(R_+'/bevy_demo/assets/ships/perihelion_collider.glb'); area = 0      # the plain outer shape, without the small parts that lod files count twice
for n in sc.graph.nodes_geometry:
    M, g = sc.graph[n]; m = sc.geometry[g].copy(); m.apply_transform(M); a = m.convex_hull.area if LOW else m.area; area += a; lo, hi = m.bounds; t = a*SKIN/1000
    if t > 50: item('Skin: '+n, t, (lo[0], hi[0], -hi[2], -lo[2], lo[1], hi[1]), f'{a:,.0f} m2 x {SKIN:g} kg/m2')
f = sum(float(r['All rooms'] or 0)+float(r['Corridors'] or 0)+float(r['Stairs, lifts'] or 0) for r in csv.DictReader(open(R_+'/cad/schedules/A_areas.csv')) if r['Deck'].isdigit())
item('Floors and what stands on them', f*FLOOR/1000, (-80, 80, 150, 320, -40, 100), f'{f:,.0f} m2 x {FLOOR:g} kg/m2')
item('Reactor, turbines, engines, hall steel: ALLOWANCE', 40000, (-75, 75, -470, -300, -45, 55), 'guess')
W = np.array([i[1] for i in I]); B = np.array([i[2] for i in I]); c = np.c_[B[:, :2].mean(1), B[:, 2:4].mean(1), B[:, 4:].mean(1)]; d = np.c_[B[:, 1]-B[:, 0], B[:, 3]-B[:, 2], B[:, 5]-B[:, 4]]
M = W.sum()*1e3; cg = (W[:, None]*c).sum(0)/W.sum(); q = (W[:, None]*1e3*(d**2/12+(c-cg)**2)).sum(0); Jx, Jy, Jz = q[1]+q[2], q[0]+q[2], q[0]+q[1]
for i in sorted(I, key=lambda i: -i[1]): print(f'{i[1]:9,.0f} t  {i[0]}   [{i[3]}]')
print(f'mass {M/1e6:,.0f} thousand t, centre y {cg[1]:.0f} z {cg[2]:.0f}, J {Jx:.2e} {Jy:.2e} {Jz:.2e}')
# ------------------------------------------------ the circle
w = 2*math.pi/60; R = G/w**2; v = w*R; F = M*G
o = dict(mass_t=M/1e3, cg_y=cg[1], cg_z=cg[2], R=R, apart=2*R, v=v, pull_GN=F/1e9)
o['g_top'] = (R-(132-cg[2]))/R; o['g_low'] = (R+(80+cg[2]))/R; o['tilt'] = {x: math.degrees(math.atan(x/R)) for x in (40, 70, 116, 194)}
o['coriolis_walk_across_pct'] = 2*w*1.4/G*100; o['drop_2m_cm'] = 100*w*G*math.sqrt(4/G)**3/3
# cables: carbon fibre at 500 MPa (as the jump ring), own weight counted
s, rho = 500e6, 1600.; k = rho*w**2/(2*s); A0 = F/s; Rr = R-100
mc = 2*A0*rho*math.sqrt(math.pi/(4*k))*math.erf(Rr*math.sqrt(k))*math.exp(k*Rr**2)   # tapered: same stress everywhere
o['cable_t'] = mc/1e3; o['cable_area_ship_m2'] = A0; o['cable_d_of_8_m'] = math.sqrt(A0/8*4/math.pi); o['stretch_m'] = 2*Rr*s/230e9
# fuel
ve = 4400.; fuel = 31948e3
for n, dv in (('direct', v), ('reel2', v/2), ('reel4', v/4)): b = M*(1-math.exp(-dv/ve)); o['fuel_'+n+'_t'] = b/1e3; o['fuel_'+n+'_pct'] = b/fuel*100
o['reel_energy_TJ'] = .5*M*(v*v-v*v/4)/1e12; o['burn_s_main_engines'] = v/.5
o['stopped_dv_all_fuel'] = ve*math.log(M/(M-fuel))
# moved load: 1 % of the shift of water, balance point
o['balance_shift_m_per_1000t'] = 1e6*2*R/(2*M)
# ------------------------------------------------ does it stay straight?  rigid pair, and a ring of n ships
def inertia(n):                                         # about hub: x across, y spin axis, z along a cable (n = 2)
    a = 2*math.pi*np.arange(n)/n; I_ = np.zeros(3)
    for t in a:
        cs, sn = math.cos(t)**2, math.sin(t)**2; I_ += (M*R*R*cs+Jx*cs+Jz*sn, M*R*R+Jy, M*R*R*sn+Jz*cs+Jx*sn)
    return I_
def euler(I_, e0, ctl=0., T_=600, h=0.):                 # free turning of a rigid body, e0 = tilt of the spin (rad); h = wheel along y
    f = lambda t, y: [((I_[1]-I_[2])*y[1]*y[2]-0*h+h*y[2])/I_[0], (I_[2]-I_[0])*y[2]*y[0]/I_[1], ((I_[0]-I_[1])*y[0]*y[1]-h*y[0])/I_[2]]
    r = solve_ivp(f, (0, T_), [w*e0, w, w*e0], rtol=1e-9, atol=1e-13, dense_output=True); return r
for n in (2, 3, 4):
    I_ = inertia(n); r = euler(I_, math.radians(.1)); tilt = np.degrees(np.arctan2(np.hypot(r.y[0], r.y[2]), r.y[1])); big = np.where(tilt > 10)[0]
    o[f'n{n}'] = dict(I=[float(x) for x in I_], stable=bool(I_[1] > max(I_[0], I_[2]) or I_[1] < min(I_[0], I_[2])), max_tilt=float(tilt.max()), s_to_10deg=float(r.t[big[0]]) if len(big) else None)
I_ = inertia(2); o['efold_s'] = 1/(w*math.sqrt((I_[0]-I_[1])*(I_[1]-I_[2])/(I_[0]*I_[2])))
o['torque_per_0.1deg_GNm'] = w*w*(Jx-Jy)*math.radians(.1)/1e9; o['force_pair_per_0.1deg_kN'] = o['torque_per_0.1deg_GNm']*1e6/900
# how much weight on outriggers sideways of the hub makes it stable by itself (+10 %)
o['outrigger_t_each_at_R'] = 1.1*(I_[0]-I_[1])/(2*R*R)/1e3
o['wheel_Nms_needed'] = (I_[0]-I_[1])/1*w; o['wheel_Nms_16_jump_wheels'] = 2*2.32e12/ (983/6.)     # 983 m/s at the rim from 145 GJ in 300 t, radius of about 6 m guessed
# side weights at the hub, out along the orbit, make y the axis of largest inertia
for a in (R, 2*R):
    mw = 1.1*(I_[0]-I_[1])/(2*a*a); Is = np.array([I_[0], I_[1]+2*mw*a*a, I_[2]+2*mw*a*a]); r = euler(Is, math.radians(.1)); tilt = np.degrees(np.arctan2(np.hypot(r.y[0], r.y[2]), r.y[1]))
    o[f'side_weights_at_{a:.0f}m'] = dict(each_t=mw/1e3, g=w*w*a/G, max_tilt=float(tilt.max()))
json.dump(o, open(H+('/twin_low.json' if LOW else '/twin.json'), 'w'), indent=1, default=float); print(json.dumps(o, indent=1, default=float))
