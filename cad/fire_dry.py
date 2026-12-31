"""Deck 38: what opens to space with the hangar doors must not hold water. Bays A and B: empty pipe behind a preaction valve; drive-through: dry pipe. fire.py calls lay()"""
import math
import fire_calc as FC
X = {}; BAR = .0979
def lay(x):
    """second calculation of the bay as if it were a plain dry pipe (30 % more area), size and filling time of the pipes, kind of every zone, corridor heads without a pipe"""
    import json, collections
    from plumb_kit import HERE
    S = x['sup']; w = __import__('fire_late').hangar(x, FC.MORE); v = S['prv2']; f = S['fwd']; w['Qt'] = w['Q']+w['hose']; w['vol'] = w['Qt']*w['mins']/1000; zz = w['z']+3.; w['riser'] = FC.hazen(w['Qt'], FC.pid(200))*(abs(zz-S['z0'])+30)*1.3+.35; w['elev'] = (zz-S['z0'])*BAR; w['pump'] = w['P']+w['riser']+w['elev']; w['have'] = f['p']*(FC.CURVE[0]-FC.CURVE[1]*(w['Qt']/f['rated'])**2); w['ok'] = w['have']-w['pump']; w['behind'] = v['out']+(v['z']-w['z']-3.2)*BAR-FC.hazen(w['Qt'], FC.pid(200))*abs(v['z']-w['z']-3.2)*1.3-.1; w['want'] = FC.HZ[w['haz']].area*FC.MORE
    FC.check(w['ok'] >= 0 and w['Qt'] <= 1.5*f['rated'], 'Hangar bay as a dry pipe, 30 % more area: pump, bar and L/min', f"{w['have']:.1f} bar, {w['Qt']:.0f} <= {1.5*f['rated']:.0f}"); FC.check(w['behind'] >= w['P'], f"The same: pressure behind PRV-F-35, bar, at least {w['P']:.1f}", f"{w['behind']:.1f}")
    x['bay'] = w0 = next(q for q in x['hyd'] if q['deck'] == 38); lit = lambda P, h: sum(math.dist(a, b)*math.pi*(FC.pid(FC.pipe_dn(h, n))/2)**2/1000 for a, b, n in P); pipe = lambda dn, L: L*math.pi*(FC.pid(dn)/2)**2/1000; R = x['dk'][38]['rooms']; hc = x['hc']['38HC02']
    FT = __import__('fire_late'); VB = {b: lit(R[i]['pipes'], 'EH1')+pipe(150, FT.plen(FT.grid_ways()[b])) for b, i in FT.GR.items()}; V = max(VB.values()); V2 = lit(R['38HC02']['pipes'], hc['haz'])+pipe(hc['dn'], hc['run'])
    x['dry'] = dict(w=w, V=V, t=V/w0['Q']*60, tw=V/w['Q']*60, V2=V2, t2=V2/hc['Q']*60, last=S['V']/w['Qt']*1000, short=w['vol']-S['V']); FC.check(V2 <= 1900, 'Drive-through: water in its dry pipe, L, at most 1,900', round(V2)); FC.check(hc['act'] == hc['N'] or hc['act']*hc['area']/hc['N'] >= FC.HZ[hc['haz']].area*FC.MORE, 'Drive-through: design area of a dry pipe, 181 m2 or the whole room', f"{hc['act']} of {hc['N']} heads, {hc['act']*hc['area']/hc['N']:.0f} m2")
    D = collections.defaultdict(list); [D[int(r['tag'][3:5])].append((a, b)) for r in json.load(open(f'{HERE}/routes/F.json')) if r['sys'] == 'sprinkler' and r['tag'][3:5].isdigit() for a, b in zip(r['pts'], r['pts'][1:])]
    from shapely.geometry import LineString, Point; from shapely.strtree import STRtree
    x['dk'][38]['zones']['fwd'] = len(x['dk'][38]['Z']); x['bare'] = {}
    for n, q in x['dk'].items():
        T = STRtree([LineString([a[:2], b[:2]]) for a, b in D[n]]) if D[n] else None; m = [p for p in q['hall'] if T is None or T.geometries[T.nearest(Point(p[:2]))].distance(Point(p[:2])) > 2.1]
        if m: x['bare'][n] = m
KIND = {('38', 'bay 1'): 'preaction', ('38', 'bay 2'): 'preaction', ('38', 'drive-through'): 'dry'}
def kind(deck, zone): return KIND.get((str(deck), zone), 'wet')
def bare_text(): return ', '.join(f'{len(v)} on deck {n}' for n, v in X['bare'].items())
def notes():
    """text of the plan of deck 38"""
    D = X['dry']; w = D['w']; b = X['bay']; hc = X['hc']; h2 = hc['38HC02']; S = X['sup']
    return ['#Bays A and B: dry pipes', f"From the riser in 36HV01 a header DN 200 feeds two mains DN 150: {b['wayL'][1]:.0f} m to bay A over the ceiling of deck 35, {b['wayL'][2]:.0f} m to bay B along its wall.", f"The bays open to space, so their grids hold air, no water. ZV-38-1 and 2 in 36HV01 are preaction valves: two flame detectors or a manual station open them. The heads are closed and open one by one by heat.", f"Each grid takes {D['V']:,.0f} L. At {b['Q']:,.0f} L/min water is at the heads in about {D['t']:.0f} s; the time for the air to leave is not counted.", f"NFPA 13 asks for 30 % more area for a dry pipe, but not for this kind of preaction valve. So the area stays {FC.HZ['EH1'].area:.0f} m². A test must show that water comes before the heads open. F-305 shows the bay as a plain dry pipe with 30 % more area.", 'Not proven: the grid hangs 18 m up, the usual design tables stop at far lower ceilings. Fast heads after a fire test, or a deluge: open point, F-610.',
        '#Open to space', 'ZV-38-1, 2, 5, 8 and 9 are held shut while the bays are open to space. A broken head then loses air only, and the pressure switch reports it.',
        '#Rooms between the bays', 'They hang on the main of deck 36, with valves ZV-38-3 to 5 in its corridor.', f"The drive-through opens to space too. Its pipe is dry and of stainless steel, because rusty steel (C 100) would lose too much at DN {h2['dn']}: all {h2['N']} heads are counted, because 30 % more area is more than the room. {D['V2']:,.0f} L fill in about {D['t2']:.0f} s. At the last head {h2['left']:.1f} bar are left, needed {h2['need']:.1f}.",
        '#Corridors and hoses', f"The two corridors are wet, ZV-38-6 and 7, DN 65 from the main of deck 36. FH-38-1 hangs on the aft one. FH-38-2 to 5 stand in the bays, so their pipes DN 100 are dry behind ZV-38-8 and 9, which open like those of the grids. {X['late']['bay A']['V']:,.0f} L fill in about {X['late']['bay A']['t']:.0f} s with one hose open."]
def points():
    D = X['dry']; w = D['w']
    a = FC.HZ['EH1']; q2 = 2*a.area*a.density; f = X['sup']['fwd']
    return [('Hangar: heads 18 m over the floor', f"Not proven that these sprinklers put out a fire. The flow of {a.density} L/min m² comes from tables made for much lower ceilings. Over 18 m the smoke cools and spreads, so heads open late, and the drops may dry up before they reach the fire. Way out: fast heads with large drops, proven by a fire test at this height; or a deluge in zones, opened by the flame detectors. Two zones of {a.area:.0f} m² need {q2:,.0f} L/min; a pump may give up to {1.5*f['rated']:,.0f} at lower pressure: pipes and tank not calculated for it", 'Fire engineer, owner'), ('Hangar: dry pipe case', f"If the bays became plain dry pipes, {w['Qt']:,.0f} L/min for 90 min = {w['vol']:,.0f} m³ would be needed. The tanks hold {X['sup']['V']:,.0f} m³ and last {D['last']:.0f} min.", 'Fire engineer'), ('Hangar: preaction valves', 'Room for them in 36HV01, compressor, pressure switch, drains and a slope of 2 to 4 mm/m are not drawn; the 3D pipes are level. The filling time needs a test.', 'Fire')]+([('Heads without a pipe', f"Corridor heads: {bare_text()}.", 'Fire')] if X['bare'] else [])
