"""Mechanical drawing set, sheets M-xxx: heating, ventilation, air conditioning, air revitalisation.   python mech.py [sheet numbers]
mech_model = rooms, loads and duct routing; mech_plant = sizes, fans, coils, plant, balances; mech_rooms = plant and units inside rooms; mech_plan, mech_sheets, mech_sched, mech_diag = the drawings"""
import mech_decay, mech_rcl, mech_stack, mech_cond as MC, mech_safe as SF, mech_narel as NR, mech_joint as JO, mech_channel as CNL, mech_rad as RA, mech_argon as ARL, mech_quench as QU, mech_refuge as RFG, mech_guard as GU, mech_loops as LO, mech_cist as CI, mech_n2 as N2, mech_freeze as FZ, mech_lead
import os, sys, collections; import mech_types, mech_sodium as SO, mech_pb1 as PB, mech_prop as PP, mech_props as PS, mech_jump as MJ, mech_jumps as JS, mech_lines as LI, mech_cryo as CY; import sheet as K; from sheet import *; import mech_halls as CS_, basis as B, route as R, mech_model as MM, mech_plant as MP, mech_rooms as MR, mech_plan as PL, mech_sheets as SH, mech_sched as SC, mech_diag as DG, mech_lanes as LN, mech_fuel as FU, mech_ext as XT, mech_feeds as FE, mech_big as BG, mech_bigs as BS, mech_dips as DP, mech_heights as HT; from mech_draw import *; from mech_plan import fmt, lay_of
def _lay1(r): return r, lay_of(_D, _D.byid[r])
def _pack1(r): return r, PL.equip_places(_D, r)
def lay_key(D):
    """all numbers of the design that the places of the units hang on"""
    import hashlib; q = [(k, q.rooms, q.hp_rooms, q.ch_kw, q.cw_sz, [sorted((a, repr(b)) for a, b in c.items()) for c in (*q.chs, *q.hps, *q.pumps_)]) for k, q in D.plant.items()]; return hashlib.sha1(repr((D.rooms, D.units, q, sorted(MM.OWN), [(r.id, r.fp.wkt, str(r.door)) for d in DK.values() for r in d.rooms])).encode()).hexdigest()
def units_layout(D):
    """places every room unit and all plant once, so all sheets and checks see the same; kept in .mechl.pkl"""
    import hashlib, pickle; h = lambda *f: hashlib.sha1(b''.join(open(q, 'rb').read() for q in f)).hexdigest(); f = f'{HERE}/.mechl.pkl'; key = h(MR.__file__, f'{HERE}/framing.py')+lay_key(D)
    if hasattr(D, 'laid'): return
    if os.path.exists(f):
        k, lay, packs = pickle.load(open(f, 'rb'))
        if k == key: D.lay, D.packs, D.laid = lay, packs, 1; fill(D); return
    import multiprocessing as mp; global _D; _D = D; D.lay = {}; D.packs = {}
    with mp.get_context('fork').Pool(2) as pool:
        D.lay.update(pool.map(_lay1, sorted(D.rooms), chunksize=8)); rm = [u.room for u in D.units if u.room in D.byid]+[r for q in D.plant.values() for r in dict.fromkeys((*q.rooms, *q.hp_rooms))]; D.packs.update(pool.map(_pack1, rm, chunksize=1))
    print('room units placed', flush=True)
    fill(D); print('plant packed', flush=True); D.laid = 1; pickle.dump((key, D.lay, D.packs), open(f, 'wb'))
def loads(D):
    """one row per motor; standby units say so in their name"""
    o = []; dk = lambda rm: D.byid[rm].deck.no if rm in D.byid else {'38PLAT': 38, 'OUTSIDE': 23}[rm]; rid = lambda rm: rm if rm in D.byid else {'38PLAT': '38HC01', 'OUTSIDE': ''}[rm]
    def row(tag, name, room, kw, ess, side, motor='yes'): v = (277, 1) if kw < .75 else (480, 3); o.append((tag, name, rid(room), dk(room), round(float(kw), 3), *v, ess, side, motor))
    for i, u in enumerate(D.units):
        p = u.tag[5:]; s = lambda k: 'AB'[k % 2]
        for k, l in enumerate('ABCD'): row(f'SF-{p}{l}', 'Supply fan'+(', standby' if l == 'D' else ''), u.room, u.kw_s/3, 'essential', s(k))
        for k, l in enumerate('AB'): row(f'RF-{p}{l}', 'Return fan'+(', standby' if k else ''), u.room, u.kw_r, 'essential', s(k))
        if u.exh:
            for k, l in enumerate('AB'): row(f'EF-{p}{l}', 'Exhaust and smoke fan'+(', standby' if k else ''), u.room, u.kw_e, 'life safety', s(k))
        row(f'CF-{p}', 'Scrubber blower', u.room, u.kw_c, 'critical', 'A+B'); row(f'UV-{p}', 'UV-C lamps', u.room, .12+u.q/1000*.08, 'normal', 'A', 'no')
    for q in sorted(D.rooms.values(), key=lambda q: q.id):
        r = D.byid[q.id]
        for i, t in enumerate(q.tags): row(t, {'FCU': 'Fan coil unit', 'CRAH': 'Precision cooler', 'HRU': 'Hangar unit', 'CAU': 'Crop air unit'}[q.unit]+(', standby' if i >= q.duty else ''), q.id, max(.01, q.fan_kw), 'critical' if q.unit == 'CRAH' or B.TYPES[r.type]['power'] == 1 else 'normal', 'AB'[i % 2] if q.unit == 'CRAH' else 'A' if r.side in ('S', 'starboard') or r.c.x >= 0 else 'B')
    for x in D.h2: [row(x.tag+k_, 'Hydrogen extract fan, spark-proof'+(', standby' if j else ''), x.room, x.kw, 'life safety', 'AB'[j]) for j, k_ in enumerate('AB')]
    for q in D.rooms.values():
        if q.clean: row(q.clean_tag, 'Local air cleaner', q.id, q.clean_kw, 'normal', 'A' if D.byid[q.id].c.x >= 0 else 'B')
    row(D.kxu.tag, 'Kitchen unit fan', D.kxu.room, D.kxu.kw, 'normal', 'A')
    for q in D.plant.values():
        for c in q.chs: row(c.tag, 'Chiller'+(', standby' if c.stand else ''), c.room, c.comp, 'essential', c.side)
        for c in q.hps: row(c.tag, 'Heat pump', c.room, c.comp, 'essential', c.side)
        for p in q.pumps_: row(p.tag, p.name+(', standby' if p.tag in q.stand else ''), p.room, p.kw, 'essential', p.side)
    for p in D.fuel.pumps: row(p.tag, ('Fuel cell cooling pump' if p.tag[:3] == 'FCP' else 'Ammonia pump of the fuel cell loop, outside the pressure hull')+(', standby' if p.stand else ''), p.room, p.kw, 'critical', p.side)
    g = D.garden; [row(f'GHU-23-{i+1}', 'Garden unit fan'+(', standby' if i == g.units-1 else ''), next(u.room for u in D.units if u.tag == g.unit), g.kw_fan, 'normal', 'AB'[i % 2]) for i in range(g.units)]
    hr = lambda h: next(u.room for u in D.units if u.tag == h.unit); Lb = D.lobby
    if Lb: row(Lb.tag, 'Fan coil unit, lift lobby of deck 29', next(u.room for u in D.units if u.tag == Lb.unit), Lb.fan_kw, 'normal', 'A'); [row(Lb.sm_tag+k_, 'Smoke fan of the lobby of deck 29'+(', standby' if k_ == 'B' else ''), next(u.room for u in D.units if u.tag == Lb.unit), Lb.sm_kw, 'life safety', k_) for k_ in 'AB']
    c = D.cold; j = 0
    for i in range(c.racks): row(f'REF-29-{i+1}', 'Refrigeration rack, CO2'+(', standby' if i == c.racks-1 else ''), hr(c), c.r_kw, 'normal', 'ABA'[i])
    for z in c.Z.values(): [row(f'{z.pre}-29-{i+1}', f'Air cooler fan, {z.name.lower()}'+(', standby' if i == z.units-1 else ''), hr(c), z.kwf, 'normal', 'AB'[i % 2]) for i in range(z.units)]
    row('DHT-29-1', 'Frame heaters of the cold doors', hr(c), c.heaters, 'normal', 'A', 'no'); [row(f'CXF-29-1{k_}', 'Carbon dioxide extract fan of the cold store'+(', standby' if k_ == 'B' else ''), hr(c), c.gx_kw, 'life safety', k_) for k_ in 'AB']; [row(f'SXF-29-CST{k_}', 'Cold store smoke fan, standby (runs only in a fire)', hr(c), c.sm_kw/2, 'life safety', 'AB'['ABCD'.index(k_) % 2]) for k_ in 'ABCD']; t = D.fin; [row(f'BCWP-23-{i+1}', 'Condenser water pump to the heat exchanger hall, standby (runs when the aft radiators are off)', hr(next(h for h in D.halls if h.k == 'HEH')), t.kwp, 'essential', 'AB'[i]) for i in range(2)]; [row(f'BSWP-23-{i+1}', 'Shield water pump of the second way out, standby (runs when the aft radiators are off, instead of the ammonia pumps)', hr(next(h for h in D.halls if h.k == 'HEH')), t.kws, 'normal', 'B') for i in range(2)]
    for h in D.halls:
        n = 0
        for k in range(h.n):
            for i in range(h.units): n += 1; row(f'{h.k}-{h.no}-{n}', h.name+' unit fan'+(', standby' if i == h.units-1 else ''), hr(h), h.kw_fan, 'normal', 'AB'[i % 2])
            for i in range(2): row(f'SXF-{h.no}-{h.k}{k+1}{"AB"[i]}', h.name+' smoke fan, standby (runs only in a fire)', hr(h), h.sm_kw/2, 'life safety', 'AB'[i])
    na_ = next(h for h in D.halls if h.k == 'NAC'); c = D.nac
    import mech_cond as MC_; [row(f'HCWP-29-{i+1}', f'Condenser water pump of the cold bay, {("starboard", "port")[i//2]}'+(', standby' if i % 2 else ''), next(u.room for u in D.units if u.tag == next(h for h in D.halls if h.k == 'HEH').unit), MC_.size().pb if i > 1 else MC_.size().pk, 'normal', 'AB'[i//2]) for i in range(4)]; import mech_rad as RA_; [row(t_, w_, hr(next(h for h in D.halls if h.k == 'HEH')), k_, 'normal', b_) for t_, w_, k_, b_ in RA_.loads() if t_[:3] in ('SHP', 'JHW')]; import mech_argon as AG_; [row(t_, w_, hr(next(h for h in D.halls if h.k == 'HEH')), k_, 'essential' if t_[:3] == 'LXF' else 'normal', b_) for t_, w_, k_, b_ in AG_.loads()]; import mech_loops as LO_; [row(t_, w_, hr(next(h for h in D.halls if h.k == 'HEH')), k_, 'essential', b_) for t_, w_, k_, b_ in LO_.loads()]; import mech_n2 as N2_; [row(t_, w_, next((h.room for h in D.halls if h.k == 'PLT' and getattr(h, 'room', None)), hr(next(h for h in D.halls if h.k == 'PLT'))), k_, 'life safety' if t_[:3] == 'NCF' else 'normal', b_) for t_, w_, k_, b_ in N2_.loads()]
    for i in range(4): sb = ', standby' if i % 2 else ''; row(f'NCH-32-{i+1}', 'Chiller of the nacelle units'+sb, hr(na_), c.comp, 'normal', 'AB'[i % 2]); row(f'NCHP-32-{i+1}', 'Chilled water pump of the nacelle units'+sb, hr(na_), c.kwp, 'normal', 'AB'[i % 2]); row(f'NCWP-32-{i+1}', 'Condenser water pump of the nacelle chillers'+sb, hr(na_), c.cwp, 'normal', 'AB'[i % 2])
    for c in D.corr: [row(t, f'Fan coil unit, corridor of deck {c.no}', hr(c), max(.01, c.fan_kw/c.n), 'normal', 'AB'[i % 2]) for i, t in enumerate(c.tags)]
    A = D.arev
    for rm, k in D.ap.items():
        if k == 'RES': continue
        T = {i['name']: i['tag'] for i in SH.ap_items(D, rm)}; L_ = {'OGA': [('Rectifier', A.oga_kw), ('Hydrogen compressor, gastight cabinet', 1.5)], 'SAB': [('CO2 vacuum pump', A.co2*.12/24/3*2), ('CO2 vacuum pump, standby', A.co2*.12/24/3*2), ('CO2 compressor to store', A.co2_left*.2/24/2)], 'GAS': [], 'TCC': [('Catalytic oxidiser 400 degC', 6.), ('Catalytic oxidiser, standby', 6.), ('Blower', 1.1), ('Gas analyser, mass spectrometer', .8)], 'CPR': [('Hot water set 90 degC', A.regen_kw/2*1.2/2.2), ('Hot water set, standby', A.regen_kw/2*1.2/2.2), ('CO2 vacuum pump', A.co2*.12/24/2), ('CO2 vacuum pump, standby', A.co2*.12/24/2)]}[k]; n3 = [r for r, v in D.ap.items() if v == 'OGA']
        for n, kw in L_: row(T[n], n+(', standby' if k == 'OGA' and rm == n3[-1] else ''), rm, kw, 'critical', ('AB'[n3.index(rm)%2] if k == 'OGA' else 'A') if 'standby' not in n and not (k == 'OGA' and rm == n3[-1]) else 'B', 'no' if n in ('Rectifier', 'Gas analyser, mass spectrometer') or 'oxidiser' in n else 'yes')
    for x in MP.stair_fans(D): row(x.tag, f'Pressure fan of stair {x.stair}', x.room, x.kw, 'life safety', 'A+B')
    for q in D.plant.values():
        for c in q.chs: row('PGF-'+c.tag[3:], 'Refrigerant purge fan', c.room, MP.purge(c.kw)[2], 'life safety', c.side)
    return o+PP.loads()+MJ.load_rows()+SO.loads()
SHAFT29 = (-6.7, 197.52, -4.5, 199.8)                 # mechanical part of the wet riser shaft beside the vehicle hold, clear: narrower than the riser rooms (sheets P-210, F-401)
def riser_check(o):
    """the forward risers stay inside their part of the narrow shaft and 50 mm clear of every pipe of plumbing and fire"""
    import json; V = [q for q in o if q.tag == 'riser fwd'] if hasattr(o[0], 'tag') else [q for q in o if q['tag'] == 'riser fwd']; g = lambda q, k: q[k] if isinstance(q, dict) else getattr(q, k); D_ = [(g(q, 'pts')[0], g(q, 'pts')[1], g(q, 'd')) for q in V]; x0, y0, x1, y1 = SHAFT29; w = min(min(p[0]-d/2-x0, x1-p[0]-d/2, p[1]-d/2-y0, y1-p[1]-d/2) for p, _, d in D_); m = 9.
    for t in 'PF':
        f = f'{HERE}/routes/{t}.json'
        for q in json.load(open(f)) if os.path.exists(f) else []:
            for a, b in zip(q['pts'], q['pts'][1:]):
                if math.dist(a[:2], b[:2]) < .01 and abs(a[2]-b[2]) > 1.:       # risers, not the drops of single heads
                    for p, r, d in D_:
                        if max(min(a[2], b[2]), min(p[2], r[2])) < min(max(a[2], b[2]), max(p[2], r[2])): m = min(m, math.dist(a[:2], p[:2])-d/2-(q.get('d') or 0)/2)
    m2 = min((math.dist(a[0][:2], b[0][:2])-a[2]/2-b[2]/2 for a in D_ for b in D_ if a is not b and a[0][2] == b[0][2]), default=9.)
    if min(w, m, m2) < .05: raise AssertionError(('forward risers and the shaft beside the vehicle hold', w, m, m2))
    print(f'ok  Forward risers in the shaft beside the vehicle hold | {w*1000:.0f} mm to the wall, {m*1000:.0f} mm to plumbing and fire pipes, {m2*1000:.0f} mm between them')
def risers(D):
    o = []; run = R.run; zw = sum(MM.WET_M)/2
    for part, q in D.plant.items():
        r = next((r for r in D.byid.values() if r.type == ('Wet riser' if part == 'fwd' else 'Aft riser') and r.deck.z == (40 if part == 'fwd' else 72)), None); x0, y0, x1, y1 = r.fp.bounds; yb = y1-.45; x0 = SHAFT29[0] if part == 'fwd' else x0
        for s in q.risers:
            for i, (sz, nm) in enumerate(((s.sc, 'chilled water flow'), (s.sc, 'chilled water return'), (s.sh, 'heating water flow'), (s.sh, 'heating water return'))): d = MM.PIPE_OD[sz[0]]+.05; o.append(run(nm, f'riser {part}', [(x0+.35+i*.42, yb, s.lo+zw), (x0+.35+i*.42, yb, s.hi+zw)], dia=d))
    return o
def route_check(D, o):
    """the corridor lines, the walls and the holes in the beams, on the finished routes"""
    d, n, k = LN.node_check(D); w = D.wall; h = LN.web_check(o); bad = [q for q in h if q[3] < .295 or q[4] < .5 or q[5] > LN.WEB+1e-6 or q[6] and not q[7]]
    T = [('Corridor lines go through every node, at most 20 mm off', d <= .02, f'{n:,} nodes, {d*1000:.0f} mm; {k} corridors have corners'), ('Ducts and pipes along a corridor stay between its walls', w[0] <= .01, f'{w[5]:,} pieces, {w[0]*1000:.0f} mm'+(f' into the wall: {w[1]} on deck {w[2]} at ({w[3]}, {w[4]})' if w[0] > .01 else '')),
      ('Pipe holes in deep beams: up to 110 mm, 0.50 m from the end, 0.30 m apart', not bad, f'{sum(q[2] for q in h)} holes in {len(h)} beams, {min(q[4] for q in h):.2f} m from the end, {min(q[3] for q in h):.2f} m apart, {sum(q[6] for q in h)} beams under tanks'+(f' {bad[:4]}' if bad else ''))]
    [print('ok ' if c else 'NO ', m, '|', r) for m, c, r in T]; D.route_rows = [(m, r) for m, c, r in T]
    if not all(c for _, c, _ in T): raise AssertionError([m+': '+r for m, c, r in T if not c])
def wall_ok():
    for nm, ok_, tx in PB.check(): assert ok_, (nm, tx); print('ok ', nm, '|', tx)
def same_order(o):
    """runs that are in routes/M.json already keep their order there, so a comparison shows only what moved"""
    import json; f = f'{HERE}/routes/M.json'; k = lambda r: json.dumps(r, sort_keys=True); w = collections.defaultdict(list); [w[k(r)].append(i) for i, r in enumerate(json.load(open(f)) if os.path.exists(f) else [])]
    if not w: return o
    at = []; last = -1
    for r in o: q = w.get(k(r)); last = q.pop(0) if q else last; at.append(last)
    return [o[i] for i in sorted(range(len(o)), key=lambda i: at[i])]
def hall_doors(o):
    r = PP.door_hits(o); assert not r, ('run in the opening or pocket of a hall door', r[:5]); print('ok  every run stays out of the hall doors and their pockets |', f'{len(o):,} runs, {len(PP.keepouts())} doors')
def routes(D):
    """3D: mains, branches, water mains and run-outs after the layers of COORDINATION.md (mech_lanes), and the risers"""
    if not hasattr(D, 'route_n'): o = LN.runs(D)+XT.runs(D, R.run)+risers(D)+BG.runs(D, R.run); o, D.dips = DP.apply(o); print('ok  mains step round busways and closet feeds |', len(D.dips), 'places'); q_ = HT.tune(o, list(DK)); print('ok  pipes set to a free height at crossings |', q_[0], 'pipes,', q_[1], 'overlaps closed', q_[2], '; branches kept', getattr(D, 'kept', 0)); print('ok  deck 24, chilled water under ladder CL-24-Aa 15 mm higher |', HT.lift_24(o), 'points'); riser_check(o); route_check(D, o); o = same_order(o); o += PP.runs(R.run)+MJ.runs(R.run)+LI.runs(R.run)+mech_decay.runs(R.run)+MC.runs(R.run)+SF.runs(R.run)+NR.runs(R.run)+RA.runs(R.run)+ARL.runs(R.run)+QU.runs(R.run)+LO.runs(R.run)+N2.runs(R.run); j_, b_ = JO.joints(o, R.run); o += j_; print('ok  mains joined to the risers of their decks |', len(j_), 'pieces,', len(b_), 'overlap another run', list(b_)[:4]); D.joint_bad = b_; hall_doors(o); D.route_n = R.write('M', o); wall_ok()
    return D.route_n
def open_list(D):
    N_, X_, SP_, CR_ = PP.size(), PP.radiators(D.plant), PP.spills(), PP.cryo()
    hk = {h_.k: h_ for h_ in D.halls}
    b = [r for r in D.lay if D.lay[r]['clash']]; few = [r for r in D.lay if len(D.lay[r]['units']) < D.rooms[r].n and D.rooms[r].unit != 'HRU']; P = []; ex = [u for u in D.units if u.extra]; ahr5 = [u.room for u in D.units if u.room in D.byid and MR.beams(u.room)]; bad = [(rm, f['tag']) for rm, (pl, fl) in D.packs.items() for f in fl]; h = D.halls
    P += [(f'{len(ex)} more rooms for air units: '+', '.join(f'{u.room} ({D.byid[u.room].type.lower()})' for u in ex), f'A corridor main of 1250 x 270 carries {fmt(MM.Q_CAP)} L/s at 0.8 Pa/m, not the 2,500 L/s of the basis', 'Architecture'),
      (f'Heat pump room in {MP.HP_ROOM} (deep store)', 'It shares a wall with the wet riser. Heating mains from the chiller rooms of deck 24 do not fit beside the chilled water mains', 'Architecture'),
      ('Two short pipe shafts from deck 24 to deck 23, 1.0 x 0.6 m each', 'Chilled water of deck 23, garden and hold comes up from the chiller rooms by 24EN110 and 24EN120. The wet riser alone cannot carry so much water', 'Architecture, structure'),
      ('Crop halls: carbon dioxide', f'The plants of {sum(q.type == MM.CROP for q in D.rooms.values())} halls take up CO2 while the lamps are on. This is not counted in the CO2 plant', 'Owner: crop plan'),
      ('Heat of the crop halls', f'{MM.CROP_EVAP*100:.0f} % of the lamp heat is assumed to leave the plants as water vapour. The basis has only the lamp heat', 'Owner: crop plan, lead'),
      ('Bridge, bow rooms of deck 36 and hangar deck need slab openings for ducts', 'They have no air handling room, and the riser room ends at deck 3. Shaft 0.8 x 0.8 m to the bridge, 0.77 x 0.97 m from deck 35 to 36, x 1.42 to 2.19, y 252.22 to 253.19, in the room 35HF04 beside the air unit and between two deck beams. It clears the ladders of E and T, and the sprinkler line at y 252.15', 'Architecture, structure'),
      ('Bridge: supply ducts 400 high above the ceiling', f'{D.rooms["01BF01"].n} units give {D.rooms["01BF01"].unit_q*D.rooms["01BF01"].duty:,.0f} L/s to two rows of diffusers. 0.45 m clear under the roof is needed', 'Architecture'),
      ('Second mains through '+', '.join(v[0] for u in D.units for v in u.get('via', ())), 'One corridor cannot take the flow of these air units. The duct crosses the room at 3.28 to 3.50, which is deeper than the duct layer of 3.43 to 3.58 inside rooms. It gets a boxed-in soffit at 3.25 and a rated enclosure', 'Architecture, fire'),
      ('Six garden units (1.25 x 2.4 m each) have no room', 'They stand under the garden terraces in the air space of the hall', 'Architecture'),
      (f'Cargo hold: {h[0].units} units, an allowance; smoke fans M-266', f'{h[0].cool:.0f} kW from {h[0].light:.0f} W/m2 of light and {h[0].heat:.0f} kW of cranes, assumed. No plant room is drawn', 'Architecture, owner'),
      (f'Vehicle hold, deck 29: {h[2].units} units in each hall, an allowance; smoke fans M-266', f'{h[2].cool:.0f} kW for both halls, {h[2].heat:.0f} kW of vehicles per hall is assumed. Pipes and treated air come down from the chiller room 24EN131 and deck 24', 'Architecture, owner'),
      (f'Fabrication hall, deck 23: {h[3].units} units, an allowance; smoke fans M-266', f'{h[3].cool:.0f} kW, of which {h[3].heat:.0f} kW of machines is assumed; a furnace needs its own hood and cooling water. Fume of welding goes through the filters of the units, MERV 14 and carbon', 'Owner: list of machines'),
      *([('Muster halls '+', '.join(q.id for q in D.rooms.values() if q.absorb)+' need CO2 cartridges', f'190 people need {190*MM.Q_CO2:,.0f} L/s; one branch and main give 1,400. Cartridges in the hall take the other {[q.absorb/(q.people*MM.CO2_LS*1e6) for q in D.rooms.values() if q.absorb][0]*100:.0f} %', 'Architecture, fire')] if any(q.absorb for q in D.rooms.values()) else []),
      ('Local air cleaners in '+f'{sum(q.clean > 0 for q in D.rooms.values())} workshops and plants of decks 23 and 24', 'They clean 70 % of the exhaust of the basis at the source and give it back. The exhaust mains could not carry all of it', 'Fire, owner'),
      (f'Engine halls: {h[1].units} units in each, an allowance; smoke fans M-266', f'{h[1].heat:.0f} kW of machine heat per hall is assumed. Water and treated air come by the pipe way beside stairs L, M-232; the places of the units are not drawn', 'Thruster maker, architecture'),
      (f'Cold store and seed vault, deck 29: racks, {sum(z.units for z in D.cold.Z.values())} air coolers have no place', f'{D.cold.load:.0f} kW of cold is worked out from the walls, doors, lights and cranes. Store {D.cold.Z["store"].t:.0f} degC, vault {D.cold.Z["vault"].t:.0f} degC, dock {D.cold.Z["dock"].t:+.0f} degC and {MP.CO.GOODS:,.0f} t of goods are assumed', 'Owner, architecture'),
      (f'Heat exchanger halls: {hk["HEH"].units} units in each; fore stores: {hk["FST"].units} units; smoke fans M-266', f'An allowance: {hk["HEH"].heat:.0f} kW of warm pipes and vessels per hall and {hk["FST"].heat:.0f} kW in the fore stores are assumed', 'Owner: reactor and stores'),
      (f'Second way out for the aft heat: {D.fin.kw:,.0f} kW in the cold bay of each heat exchanger hall', f'It goes into the water of the shield tank, {D.fin.day:.2f} K a day, for {D.fin.days:.0f} days. The loop of the generator radiator is too hot, {D.fin.g.hot:.0f}/{D.fin.g.cold:.0f} degC. The way of the pipes is on M-254, places on the tank on M-255. The nacelle chillers use the same pipes all the time, {2*D.nac.cw:.0f} L/s, and the helium machines another {sum(m.cw for m in N_.M):.0f} L/s', 'Plumbing, architecture'),
      (f'Cooling water of the fabrication hall: {MP.FAB_A:,.0f} kW at 41/51 degC', 'Taken from the list of the plumbing sheets and added to the forward radiators. The machines are assumed', 'Owner: list of machines'),
      ('Air of a hangar bay: tanks and pumps', f'{D.bay.tank:,.0f} m3 at 3 MPa and {D.bay.W_kw:,.0f} kW of pumps for {D.bay.t/60:.1f} hours have no room', 'Architecture, electrical'),
      ('Cabin leakage of 0.01 % a day', 'Assumed. It sets the nitrogen store', 'Structure: pressure decay test'),
      (f'Six air changes for smoke are reached on {sum(r[3] >= 6 for r in SH.smoke_rows(D))} of {len(SH.smoke_rows(D))} zones only', 'The return and exhaust fans together take less in the other zones. M-707 gives what is reached and what would be needed for each', 'Fire'),
      ('Outside of the ship: radiators on the spine', f'Panels {D.plant["fwd"].bank_w:.0f} m wide on the top and underside cover the inner edges of the cargo blocks, {SH.BANK_GAP} m clear of them. They need brackets, a clear view of space, and cargo cranes that can work beside them', 'Structure, cargo'),
      (f'Return and exhaust mains over {B.DUCT_DP} Pa/m on {D.over_l:,.0f} m', f'Their layer is 200 high. The friction goes up to {D.over_dp:.1f} Pa/m, the speed stays under 7 m/s. The fans and the noise on M-502 are worked out with it', 'Lead: accept'),
      ('Fuel cells and full cooling together', f'In an emergency {D.fuel.n} of {D.plant["fwd"].pan_n} forward panel pairs cool the fuel cells. The rest carries {D.fuel.cool:,.0f} kW of cooling, so normal loads must be shed first, sheets M-228 and C-717', 'Electrical, owner'),
      ('Way of the fuel cell loop through the hull', 'Two sealed sleeves DN200 in the floor of deck 24, one unit on each side, and an exchanger of 1.2 x 0.8 x 2.0 m outside below each', 'Structure, electrical'),
      ('Hot water, CO2 vacuum, oxygen, nitrogen and hydrogen pipes, cell water and ammonia of the fuel cells', 'Sized on M-228 and M-229. Their way is not in the 3D model yet', 'Lead: next run'),
      ('Extract units of battery and fuel cell rooms give the cleaned air to the corridor', f'{len(D.h2)} units, sheet M-503. Leak assumed for the fuel cells: a hole of {FU.LEAK_A:.0f} mm2 at {FU.LEAK_P:.0f} kPa, {D.leak*1000:.1f} L/s of hydrogen. At the alarm level the air leaves at {XT.heat(D)[1]:.0f} degC', 'Fire engineer; makers of batteries and fuel cells: gases and pressure'),
      ('A battery cabinet must not burn from cell to cell', f'One cell gives {FU.CELL_KWH*FU.GAS_WH/min(x.vol for x in D.h2 if x.use == "battery")*100:.1f} % of gas in the smallest battery room. A whole cabinet of 110 kWh would give {110*FU.GAS_WH/min(x.vol for x in D.h2 if x.use == "battery")*100:.0f} %, which no extract can hold down', 'Electrical: cabinets with a passed fire spread test'),
      (f'Heat of the nacelle drives: {BG.RING_KW:.0f} kW for each ring coil, assumed', f'{hk["NAC"].cool1:.0f} kW in each hall, chillers of {D.nac.kw} kW. At {BG.sens(D)[-1][0]:.0f} kW a ring the aft radiators need {100*BG.sens(D)[-1][-1]:.0f} % more, M-231. Coolant, stray field and stay of people are not known', 'Thruster maker'),
      (f'Drinking water tanks need a closed air space over the water', f'Open tanks would give {2*BG.evap().kg:,.0f} kg of vapour an hour. {100*BG.WET_OPEN:.0f} % of the surface is assumed to act on the gallery, M-233', 'Plumbing, architecture'),
      ('Pipe way beside stairs L, decks 6 to 35, and pipes under the ceiling of the ways to the nacelles', 'Both are free in the ship model. The first must become a shaft of 2 h, the second passes the hull of the pylon in a sleeve with valves, M-231 and M-232', 'Architecture, structure'),
      ('Holes for the dampers TRA beside the hall doors', 'Spine bays, nacelles and tank galleries get treated air through dampers TRA in the wall. The doors themselves are in the model now. The dampers shut on smoke and loss of pressure', 'Fire engineer, structure'),
      ('Second inlets of the stair fans', f'{len(D.inlets)} openings in slabs, at most {max(x.w for x in D.inlets):.2f} x {max(x.l for x in D.inlets):.2f} m; {sum(x.room2[:1].isdigit() for x in D.inlets)} of them need a boxed duct through a room of the next deck, M-708', 'Architecture, structure'),
      ('Chases for the corridors of decks 7, 14, 22 and 25', 'Each 1.1 x 0.4 m through one slab, 2 h, M-234. Nothing may be stored in these corridors; otherwise they need smoke extract', 'Architecture, structure'),
      ('Refuges in the halls', f'{len(PP.refuges())} refuges have their own air for 24 h (A sheets). They need no duct from this set and keep no fan running', 'Architecture: air bottles and CO2 cartridges'),
      (f'Aft radiators: {X_.short:,.0f} kW of the helium machines and the generator cells are not covered', f'The helium machines give {X_.mach:,.0f} kW, the generator cells {X_.cells:,.0f} kW more than laid out, and halls V10 to V13 {X_.halls:.0f} kW, {X_.spare:.0f} kW are spare. The second screen at 90 K in the hydrogen tanks is chosen, {X_.save:.0f} kW less power. Still {X_.area2:,.0f} m2 of panels are missing: banks {X_.wid2:.0f} m wide instead of 90 and a field on the belly. Choices on M-238 and M-256', 'Owner; structure'),
      (f'Helium compressors: {N_.kw:,.0f} kW connected, {N_.run:,.0f} kW mean', 'Set E feeds them by two transformers, TX-HC-A and B; interlock IL-23-1 lets them run only while arc furnace and hangar pumps are off (C-721). Normal power, may be shed for days. Maker values for machines and insulation are missing', 'Electrical; maker'),
      ('Hydrogen in the feed lines', f'{N_.H2.kg(.01):.0f} kg bring a propellant hall to 1 %. Lines empty and warm when the engines do not run, and not more than this between two shut valves. M-236', 'Plumbing, thruster maker'),
      ('Locks between hydrogen and oxygen need a second door', f'The four ways through the 3 m wall have one door each, at the propellant hall. Set A proposes a way out without a hydrogen hall: a door at x {PP.WAY_P[0]} in the bow wall of the upper oxygen room to stairs P (A-297). Not in the ship model yet; the lower room has none', 'Architecture'),
      ('Oxygen rooms: one relief valve stuck shut', f'A tank that runs out gives {SP_.up.fast.peak:.0f} kg/s of gas at first. Two pipes DN {CR_.rr["up"].dn} take it. With one stuck the room goes to {CR_.stuck["up"]:.0f} kPa over the ship in the upper and {CR_.stuck["lo"]:.0f} kPa in the lower room. Set P recommends a third pipe. M-237, P-607', 'Owner, plumbing, structure'),
      ('Heat of three rooms with electrical gear is a few per cent under the newest list of set E', 'Used and now given, kW: '+', '.join(f'{k} {u:,.1f} and {n:,.1f}' for k, u, n in FU.closer())+'. The ducts stay as laid out; the difference is under 8 % and inside the 10 % reserve of the units', 'Mechanical, at the next layout'), ('Deck 24, x 68.9 to 69.3, y 313 to 314.4: chilled water return 11 mm in three busways and a cable ladder', 'The free height between them and ladder CL-24-Aa is 114 mm, the pipe is 126 mm. The next free place is 0.42 m lower, 2.79 m over the corridor floor. Lifting that ladder by 15 mm closes all four', 'Electrical'),
      ('Letting a hall go empty to space', 'Last step against hydrogen or fire in halls V10 and V11: two valves each, and walls that stand 101 kPa from one side', 'Structure, plumbing'),
      (f'Chillers of the nacelle halls: {D.nac.kw-D.nac.load-N_.H2.cool:.1f} kW left a side', f'They now cool the propellant halls too, {N_.H2.cool:.1f} kW a side. More light or pumps there need a larger chiller', 'Electrical, plumbing: real loads'),
      ('Helium cycle of the tank cooling', f'Two cold turbines in series, helium enters at {N_.M[0].cyc.T2:.1f} K (hydrogen freezes at 13.8) and {N_.M[2].cyc.T2:.1f} K (oxygen at 54.4). First order: ideal gas, no loss of pressure, {CY.NTU_MAX:.0f} transfer units. The real power is higher. The coils inside the tanks are not drawn', 'Maker of the machines'),
      ('Holes in decks 17 and 23 of the propellant halls and between corridor 23 and the oxygen rooms', 'Exhaust, supply and helium pipes, M-235 and M-237', 'Architecture, structure'),
      (f'Tunnel in the shield tank: glass and rescue', f'At most {PP.refuge_n("shield")} people inside at once, air for {N_.tun.people} as a reserve. Water must stay over {N_.tun.dew+2:.0f} degC, else the glass sweats. Rescue has to start in the first hour after a leak. M-239', 'Architecture, plumbing'),
      ('Cistern: way of the air that the coolant pushes out', f'{N_.cis.fill[1][1]:.0f} m3/s when it fills in 60 minutes. It must go back to the reactor hall. What the coolant is, how much and how hot is not known; nothing here can cool it', 'Owner: reactor; structure')]
    nl = [r for r in D.lay if D.rooms[r].clean and D.lay[r]['lac'] is None]
    if nl: P.append(('No floor space found for the air cleaner in '+', '.join(nl), 'It has to hang from the ceiling', 'Architecture'))
    nf = sorted(r for r in D.lay if D.lay[r]['ducts'] and D.lay[r].get('off', 0) >= 3.); nf and P.append((f'{len(nf)} rooms where the flat branches do not all fit in the corridor wall: '+', '.join(nf[:12])+(f' and {len(nf)-12} more' if len(nf) > 12 else ''), 'Ducts inside a room are at most 150 high, 3.43 to 3.58, so these rooms need more branches than the wall has room for', 'Architecture: a second wall opening or a larger duct that ends at the wall as a grille'))
    if b: P.append((f'{len(b)} rooms where the fan coils hang under deep beams, at {MR.HANG[1]:.2f} to 3.52: '+', '.join(b[:12])+(f' and {len(b)-12} more, column "Under" of the unit schedule' if len(b) > 12 else ''), 'The beams stand 0.80 m apart there and the unit is 0.65 m deep. The ceiling is 3.25 instead of 3.40 round the units', 'Architecture: accept the lower ceiling'))
    if ahr5: P.append((f'{len(ahr5)} air handling rooms with deep beams: '+', '.join(ahr5), 'The mains of the unit drop to 3.28 to 3.50 inside the room and pass under the beams. The room keeps 3.2 m of clear height', 'Lead: accept'))
    if few: P.append((f'Rooms too small for all their units: '+', '.join(few), 'The unit does not fit inside the outline of the room', 'Architecture'))
    if mech_types.HOLD: P.append(('Decks '+', '.join(map(str, mech_types.HOLD))+' are being planned anew', 'Their sheets are left out; schedules and plant sizes still show the old plan of these decks', 'Architecture: new plan, then all M and C sheets again'))
    P += HT.open_points()+MJ.open_points(D)+LI.open_points()+SO.open_points()+mech_decay.open_points()+MC.open_points()+SF.open_points()+NR.open_points()+CNL.open_points()+RA.open_points()+ARL.open_points()+QU.open_points()+RFG.open_points()+GU.open_points()+LO.open_points()+CI.open_points()+N2.open_points()+FZ.open_points()
    if bad: P.append(('Plant that does not fit its room: '+', '.join(f'{t} in {r}' for r, t in bad), 'Service space after the schedules', 'Architecture'))
    return P
def open_sheet(no, part, pdf):
    """open points in three parts of about the same height, M-003, M-005 and M-006"""
    D = MP.design(); units_layout(D); P = open_list(D); s = Sheet(no, f'Open points, part {part+1} of 3', 'No scale', 'Mechanical'); w = lambda t, n: textwrap.fill(t, n); y = 556; s.t(24, 566, 'Open points', 12, w='bold')
    s.t(24, y, 'Point', 8, w='bold', va='top'); s.t(320, y, 'Why', 8, w='bold', va='top'); s.t(585, y, 'Decision from', 8, w='bold', va='top'); y -= 6
    R = []
    for i, (a, b, c) in enumerate(P): q = w(f'{i+1}  {a}', 118), w(b, 108), w(c, 38); R.append((q, max(v.count('\n')+1 for v in q)*3.35+2.6))
    acc = np.cumsum([h for _, h in R]); cut = [0, *(int(np.searchsorted(acc, acc[-1]*k/3))+1 for k in (1, 2)), len(R)]; R = R[cut[part]:cut[part+1]]
    for q, h in R: s.p.plot([24, 680], [y+1, y+1], c='#c3cad0', lw=.4); [s.t(x, y-.6, v, 6.6, va='top') for x, v in zip((24, 320, 585), q)]; y -= h
    assert y > 20, ('open points run off the sheet', y); s.notes(['#Open points', f'The other parts are on {("M-005 and M-006", "M-003 and M-006", "M-003 and M-005")[part]}. All are also in cad/schedules/open_M.csv and on sheet G-003.', '#Checks', 'What the program checks is on M-004.']); s.save(pdf)
def check_sheet(no, pdf):
    D = MP.design(); units_layout(D); s = Sheet(no, 'What was checked', 'No scale', 'Mechanical'); y = 566
    C = check(D, quiet=True); s.t(24, y, 'Checked by the program each time the set is drawn', 12, w='bold', va='top'); h_ = math.ceil(len(C)/2); [s.table(24+i*334, y-9, [('Check', 196, 'l'), ('Result', 128, 'l')], C[i*h_:(i+1)*h_], size=6.6) for i in (0, 1)]; s.notes(['#Checks', 'If one of them fails the program stops and no set is made.', '#Open points', 'Sheets M-003, M-005 and M-006.']); s.save(pdf)
def fill(D):
    """bay cycle and plants of all rooms, needed by lists and checks"""
    if not hasattr(D, 'bay'):
        D.bay = DG.bay_cycle(D)
    for x in D.h2: XT.place(D, x)
    for u in D.units: u.room in D.byid and PL.equip_places(D, u.room)
    print('air unit rooms packed', flush=True)
    for q in D.plant.values(): [PL.equip_places(D, rm) for rm in dict.fromkeys((*q.rooms, *(q.hp_rooms)))]
    for rm, k in D.ap.items(): k != 'RES' and SH.ap_place(D, rm)
    if hasattr(D, 'lay'): LN.network(D)                                         # sides of return and exhaust mains, for the plans
def fc_check(D, rows):
    """the larger fuel cell unit of the electrical list against the figures of M-228, C-717 and the texts"""
    e = max(float(r['kW with both sides lost']) for r in rows); h = max(float(r['heat kW']) for r in rows); f = D.fuel; return abs(f.out-e) < .01*e and abs(f.fc-h) < .01*h, f'{f.out:,.0f} kW and {f.fc:,.0f} kW of heat here, {e:,.0f} and {h:,.0f} in E_fuel_cells.csv'
def check(D, quiet=False):
    """raises if the design does not agree with itself or the basis"""
    o = []; bad = []; ok = lambda m, c, r: (o.append((m, r)), None if c else bad.append(m+': '+r))
    allr = [r.id for d in DK.values() for r in d.rooms]; served = [i for u in D.units for i in u.served]; ok('Every room has a room unit and an air unit', sorted(allr) == sorted(D.rooms) == sorted(served), f'{len(served)} of {len(allr)} rooms, each once')
    tags = [t for q in D.rooms.values() for t in q.tags]+[u.tag for u in D.units]+[t.tag for t in D.ties]+[t.tag+k for t in D.h2 for k in 'AB']+[r[0] for r in SC.damper_rows(D) if r[0][:3] != 'TD-']+[f'{z.pre}-29-{i+1}' for z in D.cold.Z.values() for i in range(z.units)]+[r[0] for r in PP.loads()]+[c.tag for q in D.plant.values() for c in (*q.chs, *q.hps, *q.ifhx, *q.pumps_)]; du = [t for t, n in collections.Counter(tags).items() if n > 1]; ok('No tag twice', not du, f'{len(tags):,} tags'+(' '+str(du[:5]) if du else ''))
    L = loads(D); lt = [r[0] for r in L]; du = [t for t, n in collections.Counter(lt).items() if n > 1]; ok('No motor twice on the loads list', not du, f'{len(lt):,} rows'+(' '+str(du[:5]) if du else ''))
    m = max(abs(u.norm-u.ret-u.exh) for u in D.units); ok('Supply = return + exhaust in every duct zone', m < 1., f'largest difference {m:.2f} L/s'); m = max(abs(q.s+q.tin-q.ret-q.exh-q.tout) for q in D.rooms.values()); ok('Air balance of every room, with transfer air', m < .1, f'largest difference {m:.2f} L/s')
    v = max(e.s[2] for e in D.edges); f = max(x[3] for e in D.edges for x in (e.s, e.r, e.e) if x); v2 = max(x[2] for e in D.edges for x in (e.s, e.r, e.e) if x); fs = max(e.s[3] for e in D.edges); ov = [e for e in D.edges if any(x and x[3] > B.DUCT_DP+1e-6 for x in (e.r, e.e))]; D.over_l = sum(e.L for e in ov); D.over_dp = f; ok(f'Mains: at most {B.DUCT_V["main"]:.0f} m/s; supply at most {B.DUCT_DP} Pa/m', v2 <= B.DUCT_V['main']+1e-6 and fs <= B.DUCT_DP+1e-6 and f <= 1.6, f'{v2:.2f} m/s, {fs:.2f} Pa/m; {D.over_l:.0f} m of return and exhaust up to {f:.2f} Pa/m')
    w = max((e.r[0] if e.r else 0)+(e.e[0] if e.e else 0)+(.05 if e.r and e.e else 0) for e in D.edges); h = max(e.s[1] for e in D.edges)+2*MM.INS_S; ok('Mains inside their layers: 1300 wide, supply 300 high, return and exhaust 200', w <= 1.3 and max(e.s[0] for e in D.edges) <= 1.2501 and h <= .3001 and max(x[1] for e in D.edges for x in (e.r, e.e) if x) <= .2, f'supply {max(e.s[0] for e in D.edges)*1000+26:.0f} x {h*1000:.0f}, return with exhaust {w*1000:.0f} mm')
    b = [x for L_ in D.lay.values() for k, x in L_['br'].items() if x]; ok(f'Branches: at most {B.DUCT_V["branch"]} m/s and {B.DUCT_DP} Pa/m', max(x[3] for x in b) <= B.DUCT_V['branch'] and max(x[4] for x in b) <= B.DUCT_DP+1e-6, f'{max(x[3] for x in b):.2f} m/s, {max(x[4] for x in b):.2f} Pa/m')
    x = [e for e in D.edges if MM.bulk_cross(e.z, e.a, e.b)]; h_ = {(b_.e.a, b_.e.b, b_.z) for b_ in D.bhd}; ok('Every duct through a pressure bulkhead has bulkhead dampers', all((e.a, e.b, e.z) in h_ for e in x), f'{len(x)} crossings, {len(D.bhd)} dampers')
    import geom as G_; r_ = MM.box(*MM.POND); hit = [e for e in D.edges if e.z == -4 and MM.pond(-4, MM.LineString([e.a, e.b]))]+[e for (z, _), H in D.hyd.items() if z == -4 for e in H.edges if MM.pond(-4, MM.LineString(e))]+[k for k, L_ in D.lay.items() if D.byid[k].deck.z == -4 for w_ in L_['lines'].values() for v in w_ if MM.pond(-4, MM.LineString([v[0], v[1]]), v[2]/2)]; ok('No main, pipe or branch under the garden pond, deck 24', not hit, f'{len(hit)} found {hit[:4] if hit else ""}')
    P = [x for H in D.hyd.values() for e in H.edges.values() for x in (e.sc, e.sh) if x]+[x for q in D.plant.values() for r in q.risers for x in (r.sc, r.sh)]; ok(f'Pipes: at most {B.PIPE_V[1]:.0f} m/s', max(x[1] for x in P) <= B.PIPE_V[1]+1e-6, f'{max(x[1] for x in P):.2f} m/s, {max(x[2] for x in P):.0f} Pa/m'); lo = min(x[1] for x in P if x[0][:2] == 'DN'); ok('Pipes DN50 and more: at least 0.55 m/s', lo >= .55, f'least {lo:.2f} m/s; tubes up to 22 mm go down to {min(x[1] for x in P):.2f}')
    LN.network(D); cp = [LN.cols(e) for S_ in D.lanes.values() for L_ in S_ for *_, e in L_.pipe]; w = max(v[0]+v[2]/2 for c_ in cp for v in c_.values() if v[0] < -.7); hu = max((v[2] for c_ in cp for v in c_.values() if v[0] > -.7), default=0.); ok('Pipes inside their lane, u -1.28 to -0.88, or under the return main, 240 high', w <= -.775 and all(v[0]+v[2]/2-(e.dx or 0) <= -.878 for S_ in D.lanes.values() for L_ in S_ for *_, e in L_.pipe for v in LN.cols(e).values() if v[0] < -.7) and hu <= .2401, f'innermost edge at u {w:.3f} m, thickest pipe under the return main {hu*1000:.0f} mm')
    bm = [r for r in D.lay if D.lay[r].get('flat')]; du = [(r, d) for r in D.lay for d in D.lay[r]['ducts']]; ok('Ducts inside rooms: at most 150 high outside, 3.43 to 3.58', all(d[4] <= .1501 for _, d in du), f'{len(du)} branches, highest {max(d[4] for _, d in du)*1000:.0f} mm')
    fv = [(D.lay[r]['br'][k][3]*D.lay[r]['br'][k][2]/min(D.lay[r]['br'][k][2], MR.FLAT_H[k]), r, k) for r in bm for k, _ in D.lay[r]['flat']]; ok('Ducts under deep beams DB5 and DB6: flat pieces, 3.43 to 3.52 under steel at 3.53', max(fv)[0] <= 6.5, f'{len(fv)} branches in {len(bm)} rooms, at most {max(fv)[0]:.1f} m/s in the flat piece, room {max(fv)[1]}')
    vh, cs = PL.hall_cols('Vehicle hold'), PL.hall_cols('Cold store'); AT_ = MP.CO.AT; X_ = [(f'vehicle hold unit {sx} {i}', PL.veh_unit(sx, i), vh) for sx in (1, -1) for i in range(3)]+[(f'vehicle hold smoke fan {sx} {j}', PL.veh_fan(sx, j), vh) for sx in (1, -1) for j in (0, 1)]+[('run in the vehicle hold', MM.LineString(p_).buffer(.25), vh) for p_ in PL.VEH_RUN]+[(f'cooler at {p_}', MM.box(p_[0]-3.3, p_[1]-.75, p_[0]+3.3, p_[1]+.75), cs) for k_ in ('store', 'dock') for p_ in AT_[k_]]+[(f'smoke grille {p_}', g_, cs) for p_, g_ in CS_.grilles()]
    near = min((g.distance(c), n_) for n_, g, cc in X_ for c in cc); ok('Units, fans and runs clear the columns of the vehicle hold and the cold store', near[0] >= .30, f'{len(X_)} items, nearest {near[0]:.2f} m: {near[1]}')
    c_ = D.cold; ok('Cold store: two of three racks carry the load in 18 h a day', 2*c_.r_lt >= c_.lt and 2*c_.r_mt >= c_.mt, f'{2*c_.r_lt+2*c_.r_mt} kW for {c_.lt+c_.mt:.0f} kW'); ok('Cold store: any cooler can stop', all(z.duty*(z.unit-z.kwf)*MP.CO.RUN_H >= (z.load-z.fans)*24-.1 for z in c_.Z.values()), 'store, vault, dock'); ok('Second way out carries all heat of the aft chillers', 2*D.fin.kw >= D.plant['aft'].rej-.1, f'2 x {D.fin.kw:,.0f} kW')
    for q in D.plant.values():
        mn = sum(x.chw-x.cool/MM.KW_CHW for x in D.rooms.values() if R.AREA_OF(D.byid[x.id]) == q.part)          # least flow of small coils
        ok(f'Chillers {q.part}: {q.n_ch} of {q.n_ch+1} carry the block load', q.n_ch*q.ch_kw >= q.block, f'{q.n_ch*q.ch_kw:,} kW for {q.block:,.0f} kW'); ok(f'Radiators {q.part} reject the heat with one bank in full sun', q.a_bank*(q.dark+q.sun)/1000 >= q.rej, f'{q.a_bank*(q.dark+q.sun)/1000:,.0f} kW for {q.rej:,.0f} kW'); ok(f'Radiators {q.part}: margin of the chillers', q.n_ch*q.ch_kw >= (1.10 if q.part == 'aft' else 1.)*q.block and q.a_bank*(q.dark+q.sun)/1000 >= (1.10 if q.part == 'aft' else 1.05)*q.rej, f'heat rejection {q.a_bank*(q.dark+q.sun)/1000/q.rej*100-100:.0f} % over the need, one bank in full sun'); ok(f'Heat balance {q.part}', abs(sum(v for _, v in q.rows)-q.block) < .1 and abs(q.block+q.block/q.cop+q.ext+q.own-q.rej) < .1, 'load + compressors = radiators'); ok(f'Coils {q.part}: sum of the decks is the sum of the units', abs(sum(H.chw for H in D.riser[q.part].values())*MM.KW_CHW-q.conn-mn*MM.KW_CHW) < .005*q.conn, f'{sum(H.chw for H in D.riser[q.part].values()):.1f} L/s = {q.conn/MM.KW_CHW:.1f} L/s for the cooling + {mn:.1f} L/s least flow of small coils')
    f = D.fuel; el = sum(FU.emergency_load(D).values()); ok('Emergency: the panels taken over reject the heat of both fuel cell units, 10 % spare', f.cap >= 1.10*f.need, f'{f.n} of {D.plant["fwd"].pan_n} pairs, {f.cap:,.0f} kW for {f.need:,.0f} kW'); ok('Emergency: the other panels carry the cooling that goes on', f.chill*D.plant['fwd'].ch_kw >= el, f'{f.chill} chillers, {f.chill*D.plant["fwd"].ch_kw:,.0f} kW for {el:,.0f} kW')
    a_, f_ = D.plant['aft'].span, D.plant['fwd'].span; ok('Radiator banks lie beside each other on the spine', a_[1] <= f_[0], f'aft {a_[0]:.0f} to {a_[1]:.0f} m, forward {f_[0]:.0f} to {f_[1]:.0f} m')
    [ok(*q) for q in XT.check(D)+BG.check(D)+PP.check(D)+MJ.check(D)+LI.check(D)+SO.check(D, [])+mech_decay.checks()+MC.checks()+SF.checks()+NR.checks()+CNL.checks()+RA.checks()+ARL.checks()+QU.checks()+RFG.checks()+GU.checks()+LO.checks()+CI.checks()+N2.checks()+FZ.checks()]; f_ = f'{K.HERE}/schedules/E_fuel_cells.csv'
    import csv as _c; t_ = {r.id for r in D.byid.values() if MM.tight_room(r)}; ok('Rooms with branches through the pressure wall at x 66.65 have airtight dampers, no FSD', {r for r, *_ in SC.tight_rows(D)} == t_ and not t_ & set(MM.OWN), f'{len(t_)} rooms, {len(SC.tight_rows(D))} dampers; {len(MM.OWN)} rooms take air from their own side')
    if os.path.exists(f_): e_ = fc_check(D, list(_c.DictReader(open(f_)))); ok('Fuel cells: electrical list and this set agree within 1 %', e_[0], e_[1])
    fx = [x for x in D.h2 if x.use == 'fuel cell']; ok('Fuel cell rooms: hydrogen under 1 % at the assumed leak', len(fx) == len(FU.FC_ROOMS) and all(D.leak*1000*FU.H2_MIX/x.q <= .25*FU.H2_LIM+1e-9 for x in fx), f'{D.leak*1000*FU.H2_MIX/fx[0].q*100:.2f} % with {fx[0].q:.0f} L/s for {D.leak*1000:.1f} L/s of hydrogen'); hi = max(D.rooms.values(), key=lambda q: q.co2_full); ok(f'CO2 with full rooms: at most {B.CO2_MAX} ppm', hi.co2_full <= B.CO2_MAX+1, f'{hi.co2_full:.0f} ppm in {hi.id}'); A = D.arev; ok('Oxygen, hydrogen, carbon balance of the air plant', abs(A.co2-A.co2_red-A.co2_left) < 1e-6 and abs(A.h2o_in-A.o2_make-A.h2) < .01*A.h2o_in, f'{A.o2_make:.0f} kg O2 a day')
    if bad: raise AssertionError('checks failed:\n'+'\n'.join(bad))
    return o+getattr(D, 'route_rows', [])
def jobs(D):
    P, W = (PL.with_parts([j for j in deck_sheets('M', b) if DK[j[1]].no not in mech_types.HOLD and mech_types.drawn(j[1], j[3])]) for b in (100, 150)); na = len(SH.ahr_sheets(D)); pg = lambda C, rows, f: pages('', C, rows, f)[0]; J = [('M-001', SH.legend, ()), ('M-002', SH.basis_sheet, ()), ('M-003', open_sheet, ('M-003', 0)), ('M-004', check_sheet, ('M-004',)), ('M-005', open_sheet, ('M-005', 1)), ('M-006', open_sheet, ('M-006', 2))]
    J += [(n, plan, (0, n, z, nm, c)) for n, z, nm, c in P]+[(n, plan, (1, n, z, nm, c)) for n, z, nm, c in W]
    J += [(f'M-{201+i}', SH.ahr_sheet, (f'M-{201+i}', i)) for i in range(na)]+[('M-221', SH.plant_sheet, ('M-221', 'fwd')), ('M-222', SH.plant_sheet, ('M-222', 'aft')), ('M-223', SH.airplant_sheet, ('M-223',)), ('M-224', SH.radiator_sheet, ('M-224',)), ('M-225', SH.special_sheet, ('M-225',))]
    J += CNL.JOBS+RA.JOBS+ARL.JOBS+QU.JOBS+RFG.JOBS+GU.JOBS+LO.JOBS+CI.JOBS+N2.JOBS+FZ.JOBS+[('M-260', mech_lead.sheet, ('M-260',))]+[('M-249', mech_decay.sheet, ('M-249',)), ('M-226', CS_.cold_sheet, ('M-226',)), ('M-227', CS_.fin_sheet, ('M-227',)), ('M-228', FE.fuel_sheet, ('M-228',)), ('M-229', FE.feed_sheet, ('M-229',)), ('M-230', BS.spine_sheet, ('M-230',)), ('M-231', BS.nacelle_sheet, ('M-231',)), ('M-232', BS.plants_sheet, ('M-232',)), ('M-233', BS.tanks_sheet, ('M-233',)), ('M-234', BS.corr_sheet, ('M-234',)), *[(n_, f_, (n_,)) for n_, f_ in PS.JOBS+JS.JOBS+[('M-245', LI.lines_sheet), *SO.JOBS, ('M-250', LI.vent_sheet), ('M-251', mech_rcl.sheet), ('M-253', mech_stack.sheet), ('M-254', MC.sheet), *SF.JOBS, *NR.JOBS]], ('M-301', DG.section_sheet, ('M-301',)), ('M-302', DG.branch_section, ('M-302',)), ('M-401', DG.riser_sheet, ('M-401', 'fwd')), ('M-402', DG.riser_sheet, ('M-402', 'aft')), ('M-403', DG.air_riser, ('M-403',)), ('M-501', DG.detail_fcu, ('M-501',)), ('M-502', DG.detail_misc, ('M-502',)), ('M-503', XT.sheet_, ('M-503',)), ('M-504', PB.sheet_, ('M-504',))]
    J += [('M-601', SC.doas_sheet, ('M-601',))]; k = 602
    for C, rows, f, fn in ((SC.FAN_C, SC.fan_rows(D), 6.0, SC.fan_sheet), (SC.UNIT_C, SC.unit_rows(D), 5.6, SC.unit_sheet), (SC.AIR_C, SC.air_rows(D), 5.6, SC.air_sheet)):
        for i in range(pg(C, rows, f)): J.append((f'M-{k}', fn, (f'M-{k}', i))); k += 1
    for fn, n_ in ((SC.duct_sheet_, 0), (SC.damper_sheet, pg(SC.DAMP_C, SC.damper_rows(D), 5.4)), (SC.plant_sched, 0), (SC.psy_sheet, 0)):
        for i in range(max(n_, 1)): J.append((f'M-{k}', fn, (f'M-{k}', i) if n_ else (f'M-{k}',))); k += 1
    J += [('M-701', DG.airflow_sheet, ('M-701',)), ('M-702', DG.arev_sheet, ('M-702',)), ('M-703', DG.chw_sheet, ('M-703', 'fwd')), ('M-704', DG.chw_sheet, ('M-704', 'aft')), ('M-705', DG.hhw_sheet, ('M-705',)), ('M-706', DG.energy_sheet, ('M-706',)), ('M-707', DG.smoke_sheet, ('M-707',)), ('M-708', BS.inlet_sheet, ('M-708',))]; return J
def plan(water, no, z, nm, c, pdf):
    got = (PL.pipe_sheet if water else PL.duct_sheet)(no, z, nm, c, pdf); D = MP.design(); need = {t for r in DK[z].rooms if c.contains(r.fp.centroid) for t in D.rooms[r.id].tags}
    if not water: need |= {u.tag for u in D.units if u.z == z and (u.room == '38PLAT' or c.contains(D.byid[u.room].c))} | {D.rooms[r.id].clean_tag for r in DK[z].rooms if c.contains(r.fp.centroid) and D.rooms[r.id].clean and lay_of(D, r).get('lac') is not None} | {t.tag for t in D.bhd if t.z == z and c.contains(Point(np.add(t.e.a, t.e.b)/2))} | {t.tag+k_ for t in D.h2 for k_ in 'AB' if D.byid[t.room].deck.z == z and c.contains(D.byid[t.room].c)} | {t.tag for t in D.ties if t.z == z and c.contains(Point(np.add(t.a, t.b)/2))}
    if PL.over(no): return
    assert need <= set(got), (no, 'tags of the schedule that are not on the plan', sorted(need-set(got))[:8]); dup = [t for t, n in collections.Counter(got).items() if n > 1]; assert not dup, (no, dup)
def dbg_jobs(D, tr):
    """used to try single sheets while working on the set"""
    units_layout(D); tr('check', lambda: check(D)); tr('loads', lambda: loads(D)); tr('open', lambda: open_list(D)); tr('routes', lambda: print(routes(D))); return tr('jobs', lambda: jobs(D))
if __name__ == '__main__':
    K.load(); D = MP.design(); units_layout(D); C = check(D); n_ = routes(D); J = jobs(D)
    write_csv('loads_M', ['tag', 'name', 'room', 'deck', 'kw', 'volts', 'phases', 'essential', 'side', 'motor'], loads(D)); CY.write(); LI.write_sleeves(); MC.write_sleeves(); NR.write(); CNL.write(); RA.write(); ARL.write(); QU.write(); RFG.write(); GU.write(); LO.write(); N2.write(); mech_rcl.write(); write_csv('mech_newhalls', ['hall', 'item', 'value'], PP.hall_rows()+MJ.hall_rows()); write_csv('open_M', ['item', 'why', 'decision needed from'], open_list(D)); print('routes', n_); [print('ok ', a, '|', b) for a, b in C]
    K.run('M', 'Mechanical', J, procs=2)
