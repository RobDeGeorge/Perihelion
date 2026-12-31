"""The drawn pipes (pipes.py) against machines, tanks and steel. Machines from their STEP files, steel from cad/routes/S.json and S_halls.json as full rectangles (an I-beam counts as a box, so a hit may still be free between its flanges).
Writes flange_pipes_hits.csv: common volume (hit), or gap under 50 mm (near). usage: python pipes_check.py"""
from kit import *
import pipes as PI, ship, helium_machines as HM, pumps as PU, json
def solids(name):
    from OCP.TopExp import TopExp_Explorer; from OCP.TopAbs import TopAbs_SOLID; r = STEPControl_Reader(); r.ReadFile(f'{HERE}/step/{name}.step'); r.TransferRoots(); e = TopExp_Explorer(r.OneShape(), TopAbs_SOLID); o = []
    while e.More(): o.append(moved(e.Current(), gp_Trsf())); e.Next()
    return o
def machines():
    o, S_ = [], {}; F = dict(HHC='helium_compressor_HHC', OHC='helium_compressor_OHC', HCB='cold_box_HCB', OCBU='cold_box_OCB-U', OCBL='cold_box_OCB-L')
    J = [(tag, F[k], move(c).Multiplied(rot((0, 0, 0), (0, 0, 1), math.radians(a)))) for tag, k, m, c, a in HM.items()]+[(tag, 'pump_'+k, move(c).Multiplied(rot((0, 0, 0), (0, 0, 1), a))) for k, tag, bd, c, a, O_ in PU.jobs() if tag[0] != 'F']
    for f in {q[1] for q in J}:                                                             # the files hold the machines at their places in the ship; a solid belongs to the nearest one
        at = [(tag, (p.X()/K, p.Y()/K, p.Z()/K)) for tag, g, T in J if g == f for p in [T.TranslationPart()]]
        for x in solids(f): b = ship.bb(x); c = [(b[k]+b[k+3])/2 for k in range(3)]; tag, p = min(at, key=lambda q: math.dist(q[1], c)); assert math.dist(p, c) < 12, (f, c); o.append((tag, b, x))
    for t in ['HT-32-%d' % i for i in range(1, 7)]+['OT-21', 'OT-32_lower', 'OT-32_upper']: o += [(t, ship.bb(x), x) for x in solids('tank_'+t)]
    return o
def steel(boxes):
    o = []
    D_ = os.environ.get('ROUTES') or f'{HERE}/../routes'; H_ = os.environ.get('HALLS') or f'{D_}/S_halls.json'                       # steel of the halls, from the drawings session
    for q in json.load(open(f'{D_}/S.json'))+(json.load(open(H_)) if os.path.exists(H_) else []):
        for a, b in zip(q['pts'], q['pts'][1:]):
            m = q.get('d') or max(q['w'], q['h']); lo = [min(u, v)-m for u, v in zip(a, b)]; hi = [max(u, v)+m for u, v in zip(a, b)]
            if math.dist(a, b) < .01 or not any(all(lo[i] < c[i+3] and c[i] < hi[i] for i in range(3)) for c in boxes): continue
            if 'd' in q: x = cyl(a, b, q['d']/2); o.append((f"{q['sys']} {q['tag']}".strip(), ship.bb(x), x)); continue
            d = [v-u for u, v in zip(a, b)]; l = math.hypot(d[0], d[1])
            if l < .01: n = q.get('n') or [1., 0.]; k = math.hypot(*n); u = (n[0]/k, n[1]/k); w = (-u[1], u[0]); P = [(a[0]+s*u[0]*q['h']/2+t*w[0]*q['w']/2, a[1]+s*u[1]*q['h']/2+t*w[1]*q['w']/2, a[2]) for s, t in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            else: w = (-d[1]/l*q['w']/2, d[0]/l*q['w']/2); h = q['h']/2; P = [(a[0]+s*w[0], a[1]+s*w[1], a[2]+t*h) for s, t in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
            x = prism(P, d); o.append((f"{q['sys']} {q['tag']}".strip(), ship.bb(x), x))
    return o
if __name__ == '__main__':
    L = [(n, ship.bb(s), s, t) for n, s, _, t in PI.make()[0] if not n.endswith('inner pipe')]; M = machines(); B = steel([q[1] for q in L]); print(len(L), 'pipes,', len(M), 'solids of machines and tanks,', len(B), 'pieces of steel near', flush=True); W = []
    for n, p, s, tag in L:
        r = {}
        for kind, G in (('machine', M), ('steel', B)):
            for m, q, y in G:
                if not all(p[i]-.05 < q[i+3] and q[i]-.05 < p[i+3] for i in range(3)): continue
                own = kind == 'machine' and (m == tag or tag.startswith(m) or (m.startswith('OT-32') and tag.startswith('OT-32')))
                g = gap(s, y); v = vol(common(s, y)) if g < 1e-6 else 0.
                if v > 1e-6 or (g < .05 and not own): k = (kind, m, own); a = r.get(k, (0., 9.)); r[k] = (a[0]+v, min(a[1], g))
        for (kind, m, own), (v, g) in r.items(): W.append([n, kind, m, 'own machine' if own else '', 'hit' if v > 1e-6 else 'near', f'{v*1e3:.2f}', f'{g*1e3:.0f}'])
    with open(f'{HERE}/flange_pipes_hits.csv', 'w', newline='') as f: w = csv.writer(f); w.writerow(['pipe', 'against', 'what', 'own', 'state', 'common litres of metal', 'gap mm']); w.writerows(W)
    for q in W: print(*q, sep=' | ')
    miss = [n for n, p, s, tag in L if not any(gap(s, y) < .06 for m, q, y in M if (m == tag or tag.startswith(m) or (m.startswith('OT-32') and tag.startswith('OT-32'))) and all(p[i]-.06 < q[i+3] and q[i]-.06 < p[i+3] for i in range(3)))]; print('not at their own machine:', [n for n in miss if not (n.endswith(', pipe') and n.replace(', pipe', ', reducer') in {q[0] for q in L})] or 'none')
    print(sum(q[4] == 'hit' for q in W), 'hits,', sum(q[4] == 'near' for q in W), 'nearer than 50 mm')
