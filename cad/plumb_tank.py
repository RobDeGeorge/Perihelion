"""Shield tank in two halves (S-151): fill, drain, overflow, level, treatment and refill for each half, steam to space. Sheet P-231.   run: python plumb_tank.py prints the numbers"""
import functools, math, types
import plumb_types
import plumb_cryo as CR
from plumb_kit import check
import struct_wall as SW
N = types.SimpleNamespace; SH = CR.SH
YW = SW.YW                     # bow face of the wall; the uprights stand on the stern side
YU = YW-(SW.T+SW.UP['h']+SW.UP['tf'])/1000          # stern face of the uprights
WL, ZO, ZR = SH['z1']-1.2, 55.55, 55.71          # normal water level; overflow: lower edge of the pipe; middle of pipes under the roof, over the water
YA, YF, YR = -372., -333., -338.          # risers to 06RC19; suction of the bow half; overflow and riser of the bow half
STEAM, DESIGN, DN_ = 348., 5.0, 100          # t a day from one half that takes all the heat (set M, day 14.6); kg/s of the refill; refill line
RP = N(y=-268., kpa=300.)
def half(k): return (SH['y0'], YU) if k == 'A' else (YW, SH['y1'])
@functools.lru_cache(None)
def runs():
    """[(system, tag, outside m, points)], in place of the pipes of the undivided tank"""
    hx = SH['hx']; w = SH['wall']; s = 'shield water'; f = 'shield water refill'; xi, xr = 3.315, 1.715
    o = [(s, 'SW-06 suction A', .168, [(xi, YA, 38.), (xi, YA, 70.6)]), (s, 'SW-06 return A', .168, [(xr, YA, 70.6), (xr, YA, 54.1), (xr, -382., 54.1)]),
         (s, 'SW-06 suction F', .168, [(xi, YF, 38.), (xi, YF, ZR), (xi, YA+2, ZR), (2.5, YA+2, ZR), (2.5, YA, ZR), (2.5, YA, 70.6)]), (s, 'SW-06 return F', .168, [(.9, YA, 70.6), (.9, YA, ZR), (.9, -311., ZR), (.9, -311., 54.1)])]
    for k, y in (('A', -380.), ('F', -330.)):
        xh = 84.7 if k == 'A' else 86.2
        o += [(s, f'SW-15 fill and drain {k}', .406, [(hx-1., y, 36.8), (xh, y, 36.8)]), (s, f'SW-15 fill riser {k}', .406, [(hx+1.5, y, 36.8), (hx+1.5, y, 55.4), (hx-3., y, 55.4)])]
    o += [(s, 'SW-15 overflow A', .324, [(CR.XSO, SH['y0']+.4, ZR), (CR.XSO, SH['y0']-2., ZR), (CR.XSO, SH['y0']-2., 40.), (CR.XSO, w-.8, 40.), (CR.XSO, w-.8, 32.6)]), (s, 'SW-15 overflow F', .324, [(hx-.4, YR, ZR), (60., YR, ZR), (60., YR, 38.), (60., -386.8, 38.), (43.4, -386.8, 38.), (43.4, w-.8, 38.), (43.4, w-.8, 32.6)]),
          (s, 'SU-15-3 tunnel drain', .114, [(SH['x']+1.6, SH['y0']+1., 38.7), (SH['x']+1.6, w-.6, 38.6), (SH['x']+1.6, w-.6, 32.6)])]
    o += [(f, 'RF-23 refill, spine to the tank', .114, [(19.5, -169., 10.), (19.5, -169.6, 10.), (19.5, -169.6, 13.5), (19.5, RP.y, 13.5), (19.5, RP.y, 39.4), (20., RP.y, 39.4), (20., -303., 39.4), (20., -303., ZR)]), (f, 'RF-15 into the bow half', .114, [(20., -303., ZR), (20., -307., ZR)]), (f, 'RF-15 into the stern half', .114, [(20., -303., 45.), (60., -303., 45.), (60., -360., 45.), (60., -360., ZR), (55.8, -360., ZR)])]
    for k, y in (('A', -376.), ('F', -324.)): xs = 60.2 if k == 'A' else 60.6; o.append(('air of the shield tank', f'AV-15-{k} air pipe', .168, [(55., y, ZR), (xs+.4, y, ZR)]))
    return o
@functools.lru_cache(None)
def calc():
    a0 = 2*SH['hx']; s = CR.calc().shield; o = N(h={}); tun = lambda y0, y1: math.pi*SW.RT**2*(y1-y0)
    dome = N(y=SH['dome'][0], r=SH['dome'][1])
    for k in 'AF':
        y0, y1 = half(k); a = a0*(y1-y0); dry = tun(y0, y1) if k == 'A' else 2/3*math.pi*dome.r**3+tun(YW, dome.y-dome.r)+tun(dome.y+dome.r, -314.)+9.2*8*3.9; V = a*(WL-SH['z0'])-dry; q = N(y=(y0, y1), a=a, V=V, mm=a/1000, spare=a*(ZO-WL)); q.fill = V/s.q_fill/86400; q.drain = V/s.q_dr/86400; q.fall = STEAM/a*1000*1/.998; q.turn = V/(s.q/2)/24; q.late = s.q_fill*30/a*1000; o.h[k] = q
    o.q = s.q/2; import arch_tanks; W = 2*(24256+11854); o.water = N(all=W, side=W/2, keep=.3); o.days = o.water.all/(DESIGN*86.4); o.days1 = o.water.side*(1-o.water.keep)/(DESIGN*86.4); o.need = STEAM*1000/86400; check(DESIGN >= o.need*1.2, 'Refill of the shield tank, kg/s, at least 1.2 times the steam', f'{DESIGN:.1f} for {o.need:.1f}')
    d = .1023; L = CR.plen(runs()[[r[1] for r in runs()].index('RF-23 refill, spine to the tank')][3])+80.; dp = CR.water_loss(DESIGN, d, L*1.3)*9.81; o.ref = N(L=L, dp=dp, v=DESIGN/1000/(math.pi/4*d*d), lift=(ZR-10.)*9.81); FF = __import__('fire_feed'); p0 = next(r for r in FF.calc().rows if r.k == 'spine').worst.p; o.ref.p0 = p0*100; o.ref.left = p0*100+RP.kpa-o.ref.lift-dp; check(o.ref.left > 50, 'Refill: pressure left at the top of the shield tank with the fire main at its lowest and one pump RP-23, kPa', f'{o.ref.left:.0f}'); o.ref.kw = DESIGN/1000*RP.kpa/.5
    # air pipe DN 150 of a half: the air that the filling water pushes out, 101 kPa in the ship, 1.15 kg/m3, 10 kPa over the ship at most
    A = math.pi/4*.1541**2; o.air = N(A=A, v=s.q_fill/A, set=10.); o.air.dp = 1.15*o.air.v**2/2*3./1000; check(o.air.dp < o.air.set, 'Shield tank: pressure over the water while it fills at 3 m/s, kPa, under 10', f'{o.air.dp:.1f} at {o.air.v:.0f} m/s'); A2 = 2*math.pi/4*.2027**2; o.steam = N(cap=161.*A2*.5, need=STEAM*1000/86400); check(o.steam.cap > o.steam.need, 'Steam outlets of set M, two of DN 200 on a half, at 110 kPa, kg/s', f'{o.steam.cap:.1f} of {o.steam.need:.1f}')
    check(ZR-.084 > ZO+.05 and ZR+.162 < SH['z1']-.03, 'Shield tank: every pipe through the wall lies over the overflow and under the roof', f'{ZR-.084:.2f} over {ZO:.2f}')
    for s_, t, d_, p in runs():
        for u, v in zip(p, p[1:]):
            if min(u[1], v[1]) < YU and max(u[1], v[1]) > YW and abs(u[0]) < SH['hx']: check(u[2]-d_/2 > ZO, f'{t}: goes through the wall over the overflow, m', f'{u[2]-d_/2:.2f}')
    return o
def holes(): return [(t, d+.1, u[0], u[2]) for s, t, d, p in runs() for u, v in zip(p, p[1:]) if min(u[1], v[1]) < YU and max(u[1], v[1]) > YW and abs(u[0]) < SH['hx']]
def valves():
    """as plumb_cryo_draw.valves()"""
    s = 'shield water'; return [('XV-15-33', 'Fill and drain of the bow half, tank side', s, 400, 'motor', 'stays'), ('XV-15-34', 'Fill and drain of the bow half, at the hull', s, 400, 'motor', 'stays'), ('XV-15-35', 'Riser to the top of the bow half', s, 400, 'motor', 'stays'), ('XV-15-36', 'Refill into the bow half', 'shield water refill', 100, 'motor, battery', 'stays'), ('XV-15-37', 'Refill into the stern half', 'shield water refill', 100, 'motor, battery', 'stays'), ('XV-22-1', 'Refill, at the fire main of the spine', 'shield water refill', 100, 'motor, battery', 'shuts'), ('HV-15-23', 'Hose connection on the fill of the stern half, x 82', s, 80, 'hand', 'stays'), ('HV-15-38', 'Hose connection on the fill of the bow half, x 82', s, 80, 'hand', 'stays'), ('PV-15-A', 'Air pipe, stern half, opens at 10 kPa', 'air', 150, 'pressure', 'works'), ('PV-15-F', 'Air pipe, bow half, opens at 10 kPa', 'air', 150, 'pressure', 'works')]
def equip(): return [(f'RP-23-{i}', 'Refill pump of the shield tank'+(', standby' if i == 2 else ''), 'Beside the upper oxygen room', '0.6 x 0.4 x 0.8') for i in (1, 2)]
def loads(): return [(f'RP-23-{i}', 'Refill pump, shield tank'+(' (standby)' if i == 2 else ''), '', 23, 4., 480, 3, 'life safety', 'AB'[i-1], 'yes') for i in (1, 2)]+[(t, 'Motor valve, '+n.lower(), '', 15, .75, 480, 3, 'life safety' if 'efill' in n else 'normal', 'A+B' if 'efill' in n else 'A', 'yes') for t, n, l, d, m, w in valves() if t[:2] == 'XV']
def points():
    o = []
    for k, n, l, h in (('A', 'stern half', (1, 2, 3), 1), ('F', 'bow half', (4, 5, 6), 5)): o += [(f'LT-15-{i}', f'shield tank level, {n}', 'AI', 'mm', 'two of three; 20 mm under normal: alarm; no reactor start unless both halves are full') for i in l]+[(f'LS-15-{h}', f'shield tank level high, own switch, {n}', 'DI', '', 'shuts the fill valves of this half by hard wire'), (f'TT-15-{k}', f'water temperature, {n}', 'AI', 'degC', '60: notice; 90: refill ready'), (f'PT-15-{k}', f'pressure over the water, {n}', 'AI', 'kPa', ''), (f'PV-15-{k}', 'open', 'DI', '', '')]
    return o+[('FQ-23', 'refill flow', 'AI', 'kg/s', ''), ('RP-23-1', 'run', 'DO', '', 'level 0.10 m under normal and temperature over 90, or by hand; not while a fire pump runs'), ('RP-23-2', 'run', 'DO', '', 'standby')]
def open_points(): o = calc(); return [('Shield tank: steam outlets and level in the audit', 'Steam to space: the two outlets DN 200 on each half are pipes of set M (P-231); this set draws none, so the audit finds no line. Level: LT-15-1 to 6 and LS-15-1 and 5 of both halves are in points_P.csv; C_points.csv of set C still knows one tank SHT-15.', 'Lead, Mechanical, Controls'), ('Fill of the shield tank by hose', 'Hose connections HV-15-23 and 38 at x 82, y -380 and -330, z 36.8: the space over the starboard heat exchanger hall needs a floor, a ladder and light there, and a way in that does not pass the reactor hall.', 'Architect'), ('Shield tank: water for the refill', f'It is the drinking and fire water of the ship. At {DESIGN:.0f} kg/s all of it lasts {o.days:.0f} days, one side less 30 % for people and fire {o.days1:.0f} days.', 'Owner'), ('Shield tank: gas space of each half', 'Air pipes open at 10 kPa. Roof and wall have to stand that, S-151.', 'Structure'), ('Refill pipe in the hall of the jump drive', 'A water pipe DN 100, normally empty, passes at x 19.5, z +13.5, through the front wall FW1 (y -193.5 to -190, S-150) in a sleeve of 3.5 m, bore 0.20 m, midway between webs.', 'Architect')]
if __name__ == '__main__':
    o = calc(); [print(k, {a: (b if isinstance(b, tuple) else round(b, 2)) for a, b in vars(q).items()}) for k, q in o.h.items()]; print({k: v for k, v in vars(o).items() if k != 'h'}); print(holes())
