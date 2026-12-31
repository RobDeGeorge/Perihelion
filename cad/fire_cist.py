"""Relief of the coolant cistern to space, set F: four pipes with two bursting discs each under a hood (place and size: S-162), and the valves that close every way through its wall. Sheet F-235: fire_cist_draw.py"""
import functools, math
import plumb_types
import plumb_cryo as CR, mech_lead as ML
from plumb_kit import check
from types import SimpleNamespace as N
RP = [(s*47., y) for y in (-376., -312.) for s in (1, -1)]          # S-162
BORE, WALL, MOUTH, HULL, HT, SK = 1.10, .020, -44.0, {-376.: -57.2, -312.: -56.65}, .60, .35          # m clear, wall, mouth z, hull plate (3D model), hood over the mouth, its skirt under the mouth
HOOD, COVER = 2.20, 1.30          # m across the hood and the flush cover in the hull
PB, PS, PMAX = 130., 115., 152.          # kPa absolute: discs burst, wall valves shut, FL7 is made for this with factor (S-156)
KS = (('mouth under the hood', 1.0), ('two burst discs, 0.4 each', .8), ('wall, 13 m', .15))
@functools.lru_cache(None)
def calc():
    o = N(); q = CR.calc().cist; V = q.V_net; Q = ML.hq; K = o.K = sum(k for _, k in KS); R_, cv = 287., 718.; A = math.pi/4*BORE**2; o.V, o.Q, o.A = V, Q/1e6, A
    def run(n):
        p, T = 101325., 293.; m = p*V/R_/T; t = 0.; dt = .05; tb = ts = None; pk = p; wm = 0.; H = []
        while t < 3000.:
            if ts is None and p >= PS*1e3: ts = t
            if tb is None and p >= PB*1e3: tb = t
            w = n*A*CR.flux(K, p/1e3, T, 1.4, R_) if tb is not None else 0.; m2 = m-w*dt; U = m*cv*T+(Q-w*(cv+R_)*T)*dt; m = m2; T = U/m/cv; p = m*R_*T/V; pk = max(pk, p); wm = max(wm, w); t += dt
            if len(H) < 3000 and round(t/dt) % 20 == 0: H.append((t, p/1e3, T))
            if tb is not None and p < 60e3: break
        return N(ts=ts, tb=tb, peak=pk/1e3, w=wm, t60=t, T=T, H=H)
    o.r = {n: run(n) for n in (4, 3, 2)}; o.annul = math.pi/4*(HOOD**2-(BORE+2*WALL)**2)/A; o.gap = math.pi*BORE*HT/A; check(o.r[3].peak <= PMAX/1.1, 'Relief of the cistern, one of four pipes blocked: highest pressure, kPa absolute, at most 138', f'{o.r[3].peak:.0f}'); check(min(o.annul, o.gap) >= 1.5, 'Relief of the cistern: free area under the hood over that of the pipe, at least 1.5', f'{min(o.annul, o.gap):.1f}'); check(101.3/PB <= .8, 'Bursting discs of the cistern: load in service over burst pressure, at most 0.8', f'{101.3/PB:.2f}')
    o.burst = 3.8; o.fill = o.burst*1000/q.pump/60; o.push = 4*A*PB*1.27/1000; return o
def runs():
    """[(tag, points, outside m)] for routes/F.json"""
    return [(f'RF-35-{i+1} relief of the cistern', [(x, y, MOUTH), (x, y, HULL[y])], BORE+2*WALL) for i, (x, y) in enumerate(RP)]
CLOSE = [('XV-35-4', 'SU-35-2, drain and washing water', 'P', 80, '(38.0, -388.0, -46.4)'), ('XV-35-5, 6', 'blind flange DN 150, way out of the coolant', 'P', 150, 'wall of the lower plant'), ('on the ducts', 'CVS, supply air of the cistern', 'M', 0, 'set M gives tag and place'), ('on the ducts', 'CVE, exhaust air of the cistern', 'M', 0, 'set M gives tag and place')]
def valves(): return [(f'BD-35-{i+1}{k}', f'Bursting disc of the cistern, pipe {i+1}, {n}', 'relief of the cistern', 1100, 'pressure', f'bursts at {PB:.0f} kPa over vacuum') for i in range(4) for k, n in (('A', 'under the hood'), ('B', 'at the hull'))]+[('XV-35-4', 'SU-35-2, at the wall of the cistern, spring and own pilot', 'cistern drain', 80, 'pilot', f'shuts at {PS:.0f} kPa')]
def points_c(): return [(f'PT-35-{i+1}', 'pressure between the discs', 'AI', 'kPa', 'over 10: a disc leaks, or air got in') for i in range(4)]+[(f'PT-35-{5+i}', 'pressure in the cistern', 'AI', 'kPa', f'two of three over {PS:.0f}: all ways shut, alarm') for i in range(3)]+[('XV-35-4', 'shut', 'DI', '', ''), ('RF-35', 'cover at the hull gone, wire broken, 1 to 4', 'DI', '', '')]
def open_points(): return [('Relief of the cistern: ducts of set M', f'CVS and CVE need a damper at the wall that shuts by itself at {PS:.0f} kPa, holds {PMAX:.0f} kPa and stands air of 400 K. Without it hot air blows into the lower plant', 'Mechanical'), ('Cistern after a relief', 'It is empty of air afterwards. Doors and hatches hold cabin air from outside then: 101 kPa on the wall and roof the other way round', 'Structure, Architect')]
