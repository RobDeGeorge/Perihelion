"""Water chillers CH as solids: six of 1,550 kW in the forward plant rooms (five run), four of 1,000 kW aft (three run).
Heat, flow, temperatures, places, outline: set M (places_mech.json). Two screw compressors, flooded evaporator and condenser side by side, R-1234ze(E). The inside is an own first design with assumed heat transfer.
usage: python places_mech.py, then python chillers.py   (NOSTEP=1: check only)
Axes of one machine: x along the shells, tubes are drawn out to +x, water pipes at -x; y to the front with the panel; z = 0 on the floor."""
from generators import *
from ship import *
D = json.load(open(f'{HERE}/places_mech.json')); TO, TI, PITCH = .01905, .0165, .0238; UE, UC = 3800., 3300.      # tubes 19 mm; W/m2K on the outside, enhanced tubes, water and glycol: assumed
MAT.update({'compressor, mean': (4200., (.30, .42, .50)), 'steel, shell': (7850., (.35, .50, .60)), 'electronics': (750., (.80, .82, .80))}); OD = {150: (.1683, .0045), 200: (.2191, .0063)}
def lmtd(a, b): return (a-b)/math.log(a/b)
def size(q, LT, W):
    s = {}; te, tc = q['te']-273.15, q['tc']-273.15; dT = q['ch_kw']/q['ch_chw']/4.19; th, tl = 6.+dT, 6.
    for k, kw, U, lm, fl in (('evap', q['ch_kw'], UE, lmtd(th-te, tl-te), q['ch_chw']), ('cond', q['ch_kw']+q['comp'], UC, lmtd(tc-q['cw_t'][1], tc-q['cw_t'][0]), q['cw'])):
        A = kw*1e3/U/lm; n = 2*math.ceil(A/(pi*TO*LT)/2); v = fl/1e3/(n/2*pi*TI**2/4); a = n*.866*PITCH**2; Ds = math.ceil(math.sqrt(a/(.56 if k == 'evap' else .66)*4/pi)/.02)*.02; s[k] = dict(A=A, n=n, v=v, D=Ds, a=a, copper=n*LT*pi/4*(TO**2-TI**2)*8.96, water=n*LT*pi/4*TI**2)
    s['T'] = (th, tl); return s
def build(q, L, W, h, tag):
    """h = -1: the machine for the other hand, pipes at the other end"""
    LT = L-1.45; S = size(q, LT, W); P_ = []; add = lambda n, s, m, **k: P_.append(Part(n, s, m, **k)); Bx = lambda a, b: box([min(h*a[0], h*b[0]), a[1], a[2]], [max(h*a[0], h*b[0]), b[1], b[2]]); Cx = lambda x0, x1, y, z, r: cyl((min(h*x0, h*x1), y, z), (max(h*x0, h*x1), y, z), r); TX = lambda x0, x1, y, z, r, t: tube((min(h*x0, h*x1), y, z), (max(h*x0, h*x1), y, z), r, t)
    De, Dc = S['evap']['D'], S['cond']['D']; y0 = -W/2+.06; yc, ye = y0+Dc/2, y0+Dc+.12+De/2; zb = .22; x0 = -L/2+.32; x1 = x0+LT; dn = 200 if q['ch_kw'] > 1200 else 150; ro, t = OD[dn]; N = {}
    for k, y, Ds, nm in (('cond', yc, Dc, 'Condenser'), ('evap', ye, De, 'Evaporator')):
        z = zb+Ds/2; r = Ds/2; add(nm+', shell', TX(x0+.035, x1-.035, y, z, r, .010), 'steel, shell'); add(nm+', tube sheet', Cx(x0, x0+.035, y, z, r+.03), 'steel S355', at=[gp_Trsf(), move((h*(LT-.035), 0, 0))])
        rb = math.sqrt(S[k]['a']/pi)*.93; vb = pi*rb**2*(LT-.07); m = f'tubes of {tag}, {nm.lower()}, with water'; MAT[m] = ((S[k]['copper']+S[k]['water'])*1e3/vb, (.75, .45, .25)); add(nm+', tubes with water', Cx(x0+.035, x1-.035, y, z-(r-.012-rb), rb), m)
        wb = cut(Bx((x0-.30, y-r, zb), (x0, y+r, zb+Ds)), Bx((x0-.285, y-r+.015, zb+.015), (x0+.1, y-.006, zb+Ds-.015)), Bx((x0-.285, y+.006, zb+.015), (x0+.1, y+r-.015, zb+Ds-.015))); g = .5*r
        g = max(ro/2+.02, r/2); holes = [cyl((h*(x0-.15), y+s*g, zb+Ds-.1), (h*(x0-.15), y+s*g, zb+Ds+.1), ro/2) for s in (-1, 1)]; add(nm+', water box', cut(wb, *holes), 'steel S355')
        add(nm+', water pipe', tube((h*(x0-.15), y-g, zb+Ds-.015), (h*(x0-.15), y-g, zb+Ds+.20), ro/2, t), 'steel S355', at=[gp_Trsf(), move((0, 2*g, 0))]); add(nm+', flange', cut(cyl((h*(x0-.15), y-g, zb+Ds+.20), (h*(x0-.15), y-g, zb+Ds+.224), ro/2+(.06 if g > ro/2+.07 else g-ro/2-.004)), cyl((h*(x0-.15), y-g, 0), (h*(x0-.15), y-g, 3), ro/2-t)), 'steel S355', at=[gp_Trsf(), move((0, 2*g, 0))]); N[k] = [(h*(x0-.15), y+s*g, zb+Ds+.224) for s in (-1, 1)]
        add(nm+', cover at the free end', cut(Bx((x1, y-r, zb), (x1+.16, y+r, zb+Ds)), Bx((x1-.1, y-r+.015, zb+.015), (x1+.145, y+r-.015, zb+Ds-.015))), 'steel S355')
    ys, yn = y0, y0+Dc+.12+De
    ft = cut(Bx((x0+.35, ys, .04), (x0+.39, yn, zb+.30)), Cx(x0-1, x1+1, yc, zb+Dc/2, Dc/2+.0005), Cx(x0-1, x1+1, ye, zb+De/2, De/2+.0005)); fx = (x0+.35, x1-.39); add('Foot plate', ft, 'steel S355', at=[gp_Trsf(), move((h*(fx[1]-fx[0]), 0, 0))]); FP = [(h*(x+.02), y) for x in fx for y in (yc, ye)]
    add('Foot, rubber and steel', box((-.10, -.10, 0), (.10, .10, .04)), 'steel S355', at=[move((x, y, 0)) for x, y in FP])
    # compressors over the evaporator, oil separators over the condenser
    Lk = LT*.40; rk = .25 if dn == 200 else .22; zk = zb+max(De, Dc)+.22+rk; xk = (x0+LT*.05, x0+LT*.53); K_ = []
    for i, xa in enumerate(xk):
        add(f'Compressor {"AB"[i]} with motor {q["comp"]/2:.0f} kW', Cx(xa, xa+Lk, ye, zk, rk), 'compressor, mean'); add(f'Compressor {"AB"[i]}, suction', cut(Bx((xa+.10, ye-.09, zb+De/2), (xa+.28, ye+.09, zk)), Cx(x0, x1, ye, zb+De/2, De/2+.0005), Cx(x0, x1, ye, zk, rk+.0005)), 'steel, shell')
        ra = .17; add(f'Oil separator {"AB"[i]}', TX(xa, xa+Lk, yc, zk, ra, .008), 'steel, shell'); [add(f'Oil separator {"AB"[i]}, end {j}', Cx(xa+j*(Lk-.012)+.0005, xa+j*(Lk-.012)+.0115, yc, zk, ra-.0085), 'steel, shell') for j in (0, 1)]
        add(f'Discharge {"AB"[i]}, to the separator', cut(Bx((xa+Lk-.22, yc, zk-.05), (xa+Lk-.12, ye, zk+.05)), Cx(x0, x1, ye, zk, rk+.0005), Cx(x0, x1, yc, zk, ra+.0005)), 'steel, shell'); add(f'Discharge {"AB"[i]}, to the condenser', cut(Bx((xa+.15, yc-.05, zb+Dc/2), (xa+.25, yc+.05, zk)), Cx(x0, x1, yc, zb+Dc/2, Dc/2+.0005), Cx(x0, x1, yc, zk, ra+.0005)), 'steel, shell')
        add(f'Carrier of compressor {"AB"[i]}', cut(Bx((xa+Lk*.72, ye-.20, zb+De/2), (xa+Lk*.72+.02, ye+.20, zk)), Cx(x0, x1, ye, zb+De/2, De/2+.0005), Cx(x0, x1, ye, zk, rk+.0005)), 'steel S355'); add(f'Carrier of separator {"AB"[i]}', cut(Bx((xa+Lk*.60, yc-.12, zb+Dc/2), (xa+Lk*.60+.02, yc+.12, zk)), Cx(x0, x1, yc, zb+Dc/2, Dc/2+.0005), Cx(x0, x1, yc, zk, ra+.0005)), 'steel S355')
    xm = (x0+x1)/2; add('Panel with drives of the compressors', Bx((xm-.80, W/2-.31, .95), (xm+.80, W/2-.01, 2.15)), 'electronics'); add('Panel, carrier', cut(Bx((xm-.75, ye+.21, .60), (xm+.75, W/2-.011, .95)), Cx(x0, x1, ye, zb+De/2, De/2+.0005), Bx((xm-.74, ye-1, .5), (xm+.74, W/2-.021, .94))), 'steel S355')
    return P_, dict(S=S, N=N, FP=FP, LT=LT, dn=dn, x1=x1, y=(ys, yn), top=zk+rk, L=L)
def spot(c, it):
    """(placement, hand, unit vectors of x and y in the ship)"""
    s = -1 if it['flip'] & 1 else 1; e = -1 if it['flip'] & 2 else 1; a = math.radians(it['an'])+(pi if s < 0 else 0); return move((*it['c'], c['z'])).Multiplied(rot((0, 0, 0), (0, 0, 1), a)), s*e, (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
if __name__ == '__main__':
    from shapely.geometry import Polygon; from shapely.ops import unary_union
    FEET, CONN, ENV, MASS, HIT = [], [], [], [], []; jobs = {}; KEEP = {}
    for tag, c in D['chillers'].items():
        q = D['plant'][c['part']]; it = next(i for i in c['items'] if i['tag'] == tag); T, h, u, v = spot(c, it); key = (c['part'], h)
        if key not in KEEP:
            L, I = build(q, it['L'], it['W'], h, f"{q['ch_kw']} kW"); S = I['S']; m, cg = total(L); KEEP[key] = (L, I, m, cg); print(f"{q['ch_kw']:,} kW, hand {h:+d}: water {S['T'][0]:.1f} to {S['T'][1]:.1f} degC; " + '; '.join(f"{k} {S[k]['A']:.0f} m2, {S[k]['n']} tubes of {I['LT']:.1f} m, shell {S[k]['D']:.2f} m, {S[k]['v']:.2f} m/s" for k in ('evap', 'cond'))); [check(f'speed in the tubes, {k}', f"{S[k]['v']:.2f} m/s", .8 < S[k]['v'] < 2.6) for k in ('evap', 'cond')]
            o = overlaps(L); [print('     ', *x) for x in o]; check('no two parts in the same place', len(o), not o); e = extent(L); check(f"inside {it['L']} x {it['W']} x {it['H']} m of set M", f'{e[3]-e[0]:.2f} x {e[4]-e[1]:.2f} x {e[5]:.2f}', e[3]-e[0] <= it['L']+.001 and e[4] <= it['W']/2+.001 and e[1] >= -it['W']/2-.001 and e[5] <= it['H']+.001); print(f"   {m:.2f} t with water in the tubes; set M: {it['kg']/1e3:.1f} t")
        L, I, m, cg = KEEP[key]; g = lambda p: (it['c'][0]+u[0]*p[0]+v[0]*p[1], it['c'][1]+u[1]*p[0]+v[1]*p[1], c['z']+p[2]); fp = Polygon(c['fp']); others = unary_union([Polygon(i['body']) for i in c['items'] if i['tag'] != tag]); ref = .25*q['ch_kw']/1e3; wat = sum((I['S'][k]['D']**2*.46*.9) for k in ('evap', 'cond')); wm = m+ref+wat
        def free(end):
            """m free from the tube sheet at this end, cover off, over the width of both shells"""
            for k in range(1, 121):
                e0 = I['x1'] if end > 0 else it['L']/2-.32; a, b = h*end*(e0+.17), h*end*(e0+k*.05+.17); R = Polygon([g((x, y, 0))[:2] for x, y in ((a, I['y'][0]), (b, I['y'][0]), (b, I['y'][1]), (a, I['y'][1]))])
                if not fp.buffer(.01).contains(R) or R.intersects(others): return (k-1)*.05+.17
            return 6.
        need = I['LT']+.10; f1, f2 = free(1), free(-1); ENV.append([tag, c['room'], *(f'{x:.3f}' for x in g((0, 0, 0))), f"{math.degrees(math.atan2(u[1], u[0])):.1f}", 'as drawn' if h > 0 else 'other hand', it['L'], it['W'], it['H'], f"{it['front']}", f'{need:.2f}', f'{f1:.2f}', f'{f2:.2f}', 'yes' if f1 >= need else 'no: '+('from the other end' if f2 >= need else 'not at either end')])
        sh = moved(compound([p.all() for p in L]), T); RT = routes(fp.buffer(.2), c['z']+.02, c['z']+3.7); A = [(bb(sh), sh)]; w = {}; near = .6
        for y, r in RT: d = close(A, r, .60); near = min(near, d); d < .099 and w.__setitem__(y, min(d, w.get(y, 9)))
        HIT += [[tag, *k, f'{d:.3f}'] for k, d in w.items()]
        W4 = share(I['FP'], wm, cg); print(f"   {tag} {c['room']}: tubes need {need:.1f} m, free {f1:.1f} m at the pull end, {f2:.1f} m at the other; {len(w)} of {len(RT)} pieces nearer than 0.1 m, nearest {near:.2f}; feet {min(W4):.0f} to {max(W4):.0f} kN")
        MASS.append([tag, f'{m:.2f}', f'{ref:.2f}', f'{wat:.2f}', f'{wm:.2f}', f"{it['kg']/1e3:.1f}", *(f'{x:.2f}' for x in g(cg)), 'standby' if c['stand'] else ''])
        for i, ((x, y), n) in enumerate(zip(I['FP'], W4)): FEET.append([tag, i+1, *(f'{z:.3f}' for z in g((x, y, 0))), '0.20 x 0.20', f'{n:.1f}', f'{n*.5/G9:.2f}'])
        for k, n4, src in (('evap', ('Chilled water in, %.0f degC' % I['S']['T'][0], 'Chilled water out, 6 degC'), q['ch_chw']), ('cond', ('Condenser water in, %.0f degC' % q['cw_t'][1], 'Condenser water out, %.0f degC' % q['cw_t'][0]), q['cw'])): [CONN.append([tag, n, *(f'{z:.3f}' for z in g(p)), 0, 0, 1, I['dn'], f'{src:.1f} L/s']) for n, p in zip(n4, I['N'][k])]
        CONN.append([tag, f"Power 480 V, {q['comp']:.0f} kW", *(f'{z:.3f}' for z in g((h*(I['x1']-I['LT']/2), it['W']/2-.16, 2.15))), 0, 0, 1, '', '']); jobs.setdefault(key, []).append((tag, T))
    table('chillers_mass', ['tag', 't with water in the tubes', 't refrigerant', 't water in the boxes', 't working', 't set M', 'cog x', 'cog y', 'cog z', 'note'], MASS); table('chillers_feet', ['tag', 'foot', 'x', 'y', 'z', 'size m', 'kN, 1 g', 'kN sideways at 0.5 m/s2'], FEET); table('chillers_connections', ['tag', 'connection', 'x', 'y', 'z', 'dir x', 'dir y', 'dir z', 'DN', 'flow'], CONN); table('chillers_envelope', ['tag', 'room', 'x', 'y', 'z floor', 'x axis, deg', 'hand', 'length', 'width', 'height', 'free in front m', 'tubes need m', 'free at the pull end m', 'free at the other end m', 'tubes can be drawn'], ENV); table('chillers_routes', ['chiller', 'set', 'run', 'system', 'gap m'], HIT)
    if not os.environ.get('NOSTEP') and not BAD:
        import multiprocessing as mp; ctx = mp.get_context('fork')
        def out(key, pl): part, h = key; q = D['plant'][part]; c = next(c for c in D['chillers'].values() if c['part'] == part); i = next(i for i in c['items'] if i['tag'].startswith('CH-')); print(write(f"chiller_{q['ch_kw']}kW_{'right' if h > 0 else 'left'}", build(q, i['L'], i['W'], h, f"{q['ch_kw']} kW")[0], pl), flush=True)
        run = [ctx.Process(target=out, args=(k, p)) for k, p in jobs.items()]; [p.start() for p in run]; [p.join() for p in run]; [BAD.append('a STEP file') for p in run if p.exitcode]
    print('failed:', BAD or 'none'); sys.exit(bool(BAD))
