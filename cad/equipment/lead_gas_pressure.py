"""Does one emergency blower push the gas through everything? Loss of pressure from the wheel through the set, the mains, each branch, the headers and channels on the shell and back; and the throttle each branch needs so that all 12 parts of a bay get their share.
First order, loss numbers from memory (Idelchik kind); an engineer has to check it.   usage: python lead_gas_pressure.py   writes lead_gas_pressure.csv"""
import csv, math
import lead_gas as G, lead_gas_route as RT, lead_gas_flex as FX, lead_exchangers as X, lead_channels as CH, lead_insulation as LI
from kit import HERE
pi = math.pi; RHO = RT.RHOG; F = .016; BAD = []; HEAD = 48e3; LEFT = .10                 # kg/m3 at 4 MPa and 688 K; friction in the pipes; head of the wheel (lead_gas.py); share of it that has to stay free
COOLER = dict(fore=6.3e3, aft=4.6e3); FULL = dict(fore=5.3e6, aft=4.8e6)      # Pa and W of the cooler with all gas through its tubes, as lead_gas.py prints them
def check(n, v, ok): print(f"   {'ok  ' if ok else 'FAIL'} {n} {v}"); ok or BAD.append(n)
def dia(sz): ro, t = RT.SIZES[sz]; return 2*(ro-t)
def dyn(d, m): return RHO*(m/RHO/(pi*d*d/4))**2/2
def line(bay, name):
    P = next(P for k, P in FX.lines(bay).items() if k[0] == name); k = next(k for k in FX.lines(bay) if k[0] == name); return k[2], sum(math.dist(a, b) for a, b in zip(P, P[1:])), len(P)-2
def shell(bay, part, m):
    """Pa through the steel of a part: tee into the header, header with the flow running out of it, channel, and the same back. The channels get orifices graded along the header, so that the far one has none"""
    Ls, La, r = RT.served(bay, part); ma = m*La/Ls; dh = 2*(CH.HR-CH.HT); qa = dyn(dh, ma); n = max(1, round(Ls/CH.PITCH)); mc = m/n/2; ac = 2*CH.WI*CH.HI; dc = 4*ac/(2*(2*CH.WI+CH.HI)); vc = mc/RHO/ac; qc = RHO*vc*vc/2; hd = 2*F*La/dh/3*qa
    return dict(tees=2*1.0*qa, header=hd, channel=(.03*pi*r/dc+1.5)*qc, v_header=math.sqrt(2*qa/RHO), v_channel=vc, n=n, orifice=hd)
def bay(b, big=RT.BIG):
    f = RT.flows(b); sc = G.FLOW[b]/sum(f.values()); f = {n: v*sc for n, v in f.items()}; mt = G.FLOW[b]; R = []
    for n, m in f.items():
        row = dict(bay=b, part=n, kg_s=m); br = 0.
        for net in ('supply', 'ret'):
            sz, L, nb = line(b, f'{n}, {net}'); d = dia(sz); q = dyn(d, m); s0 = RT.stub(n); row[net] = sz; br += (F*L/d+.25*nb+.3+1.0)*q+(.5*dyn(dia(s0), m) if s0 != sz else 0.)      # friction, bends, open valve, tee at the main; step at the connection
        sh = shell(b, n, m); row |= dict(branches=br, **sh, total=br+sh['tees']+sh['header']+sh['channel']); R.append(row)
    top = max(r['total'] for r in R)
    for r in R: r['throttle'] = top-r['total']; d = dia(r['supply']); a = pi*d*d/4; r['hole_mm'] = 1e3*d*(1+math.sqrt(max(r['throttle'], 1.)/dyn(d, r['kg_s'])/2.7))**-.5      # hole of an orifice plate in the supply branch: loss about 2.7 x (A/a - 1)^2 x dyn
    d350, dm = dia('DN350'), dia(RT.MAIN); q350, qm = dyn(d350, mt), dyn(dm, mt); mains = 0.; worst = {}
    for net, end in (('supply', 'gas out'), ('ret', 'gas in')):
        w = 0.
        for k, P in FX.lines(b).items():
            if not k[0].startswith('blower') or k[1] != net: continue
            v = 0.
            for k2, P2 in FX.lines(b).items():                                                # the line from the set and, where it goes on wider, the main after it
                if k2[0] not in (k[0], 'main from the '+k[0]): continue
                L = sum(math.dist(p, q) for p, q in zip(P2, P2[1:])); d = dia(k2[2]); last = k2[0].startswith('main') or ('main from the '+k[0]) not in [x[0] for x in FX.lines(b)]; v += (F*L/d+.25*(len(P2)-2)+(1.0 if last else 0.))*dyn(d, mt)+((1-(d350/d)**2)**2*q350 if d > d350+.01 else 0.)      # friction, bends, tee into the riser; the step from the flange DN350 to the wider pipe
            w = max(w, v)
        mains += w+F*16.5/dm*qm+.5*qm                                                       # half the riser with all the gas; tees passed
    inside = (2*.3+1.0+2*.25+.6)*q350                                                      # in the set: two stop valves, flap, two bends, in and out of cooler and wheel
    # cooler and bypass: the share x of the gas that has to go through the tubes so that the mix comes out 640 K, and what the bypass DN200 then costs
    C = mt*520.; e1 = FULL[b]/(C*(722.-310.)); n1 = -math.log(1-e1); lo, hi = .02, 1.
    for _ in range(50): x = (lo+hi)/2; lo, hi = (x, hi) if x*(1-math.exp(-n1*x**-.2))*C*412. < G.HEAT[b] else (lo, x)
    byp = (1.0+1.0+.3+3*.25)*dyn(G.OB-2*G.WB, (1-x)*mt); cool = max(COOLER[b]*x*x, byp); total = inside+cool+mains+top      # the two ways stand side by side; the valve of the easier one is shut until both lose the same
    return R, dict(bay=b, flow=mt, x=x, inside=inside, cooler=cool, mains=mains, parts=top, total=total, worst=max(R, key=lambda r: r['total'])['part'])
if __name__ == '__main__':
    rows = []
    for b in ('fore', 'aft'):
        R, t = bay(b); rows += R
        for r in R: print(f"   {b} {r['part']:28s} {r['kg_s']:4.1f} kg/s  {r['supply']}/{r['ret']}  branches {r['branches']/1e3:4.1f}  tees {r['tees']/1e3:4.1f}  headers {r['header']/1e3:4.1f} ({r['v_header']:.0f} m/s)  channels {r['channel']/1e3:4.2f} ({r['n']} x 2, {r['v_channel']:.1f} m/s)  sum {r['total']/1e3:5.1f} kPa  throttle {r['throttle']/1e3:4.1f} kPa, hole {r['hole_mm']:.0f} mm")
        check(f'{b}: one blower, {t["flow"]:.0f} kg/s', f"{t['total']/1e3:.1f} kPa of {HEAD/1e3:.0f}: in the set {t['inside']/1e3:.1f}, cooler and bypass {t['cooler']/1e3:.1f} ({100*t['x']:.0f} % of the gas through the tubes), mains {t['mains']/1e3:.1f}, worst part with its branches {t['parts']/1e3:.1f} ({t['worst']}); {100*(1-t['total']/HEAD):.0f} % of the head left, {100*LEFT:.0f} % wanted", t['total'] <= (1-LEFT)*HEAD)
    with open(f'{HERE}/lead_gas_pressure.csv', 'w', newline='') as fh:
        c = csv.writer(fh); c.writerow(['bay', 'part', 'kg/s', 'supply branch', 'return branch', 'kPa in the two branches', 'kPa at the two tees into the headers', 'kPa along the two headers', 'kPa in a channel', 'kPa in all', 'kPa the throttle in the supply branch takes', 'hole of its orifice plate, mm', 'largest orifice in a channel, kPa (at the connection; none at the far end)'])
        for r in rows: c.writerow([r['bay'], r['part'], f"{r['kg_s']:.2f}", r['supply'], r['ret'], *(f"{r[k]/1e3:.2f}" for k in ('branches', 'tees', 'header', 'channel', 'total', 'throttle')), f"{r['hole_mm']:.0f}", f"{r['orifice']/1e3:.2f}"])
    print('failed:', BAD or 'none')
